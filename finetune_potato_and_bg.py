"""Fast class-balanced fine-tuning to boost Potato___healthy & white/varied backgrounds."""

from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.metrics import accuracy_score, classification_report, f1_score

PROJECT_DIR = Path(__file__).resolve().parent
SPLITS_PATH = PROJECT_DIR / "data" / "splits.json"
CLASS_NAMES_PATH = PROJECT_DIR / "data" / "class_names.json"
BASE_MODEL_PATH = PROJECT_DIR / "models" / "plant_disease_mobilenetv2.keras"
OUT_MODEL_PATH = PROJECT_DIR / "models" / "plant_disease_mobilenetv2.keras"
SEGMENTED_DIR = Path(r"D:\Downloads\archive\plantvillage dataset\segmented")

IMG_SIZE = (160, 160)
BATCH_SIZE = 32
SAMPLES_PER_CLASS = 150  # 150 * 38 = 5,700 images/epoch (~1.5-2 min/epoch on CPU)
EPOCHS = 4
SEED = 42


def to_segmented_path(color_path: str) -> str:
    p = Path(color_path)
    seg_p = SEGMENTED_DIR / p.parent.name / f"{p.stem}_final_masked.jpg"
    return str(seg_p) if seg_p.exists() else ""


def random_background() -> tf.Tensor:
    """Mix of pure white cutouts, neutral gray, and soft outdoor green/soil tones."""
    choice = tf.random.uniform([], 0, 3, dtype=tf.int32)
    # 0: pure white/off-white (like stock cutouts), 1: neutral gray, 2: soft foliage/soil
    colors = tf.constant(
        [
            [252.0, 252.0, 252.0],
            [185.0, 185.0, 185.0],
            [70.0, 105.0, 52.0],
        ],
        dtype=tf.float32,
    )
    base = colors[choice]
    noise_strength = tf.cond(
        tf.equal(choice, 0),
        lambda: 4.0,
        lambda: 28.0,
    )
    low = tf.random.uniform([8, 8, 3], -noise_strength, noise_strength, dtype=tf.float32)
    bg = tf.image.resize(low, IMG_SIZE) + base
    return tf.clip_by_value(bg, 0.0, 255.0)


def load_and_augment(color_p: tf.Tensor, seg_p: tf.Tensor, label: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
    has_seg = tf.strings.length(seg_p) > 0
    # 55% original color image, 45% segmented leaf on white/gray/natural background
    use_seg = tf.logical_and(has_seg, tf.random.uniform([]) < 0.45)

    def load_seg() -> tf.Tensor:
        raw = tf.io.read_file(seg_p)
        img = tf.image.decode_image(raw, channels=3, expand_animations=False)
        img.set_shape([None, None, 3])
        img = tf.image.resize(img, IMG_SIZE)
        fg_mask = tf.reduce_max(img, axis=-1, keepdims=True) > 15.0
        return tf.where(fg_mask, img, random_background())

    def load_col() -> tf.Tensor:
        raw = tf.io.read_file(color_p)
        img = tf.image.decode_image(raw, channels=3, expand_animations=False)
        img.set_shape([None, None, 3])
        return tf.image.resize(img, IMG_SIZE)

    img = tf.cond(use_seg, load_seg, load_col)
    img = tf.image.random_flip_left_right(img)
    img = tf.image.random_flip_up_down(img)
    img = tf.image.rot90(img, k=tf.random.uniform([], 0, 4, dtype=tf.int32))
    img = tf.image.random_brightness(img, max_delta=12.0)
    img = tf.image.random_contrast(img, lower=0.9, upper=1.1)
    img = tf.clip_by_value(img, 0.0, 255.0)
    img = tf.keras.applications.mobilenet_v2.preprocess_input(img)
    return img, label


def build_epoch_pairs(
    train_items: list[dict], class_names: list[str], rng: random.Random
) -> tuple[list[str], list[str], list[int]]:
    num_classes = len(class_names)
    potato_ids = {i for i, n in enumerate(class_names) if n.startswith("Potato___")}
    by_class: dict[int, list[tuple[str, str]]] = {c: [] for c in range(num_classes)}
    for item in train_items:
        by_class[item["label"]].append((item["path"], to_segmented_path(item["path"])))

    c_paths, s_paths, labels = [], [], []
    for c in range(num_classes):
        # Give Potato classes 2x sampling weight so Potato___healthy gets strong representation
        k = SAMPLES_PER_CLASS * 2 if c in potato_ids else SAMPLES_PER_CLASS
        for cp, sp in rng.choices(by_class[c], k=k):
            c_paths.append(cp)
            s_paths.append(sp)
            labels.append(c)

    combined = list(zip(c_paths, s_paths, labels))
    rng.shuffle(combined)
    c_out, s_out, y_out = zip(*combined)
    return list(c_out), list(s_out), list(y_out)


def make_eval_ds(items: list[dict]) -> tf.data.Dataset:
    paths = [x["path"] for x in items]
    labels = [x["label"] for x in items]

    def load_clean(p: tf.Tensor, y: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
        raw = tf.io.read_file(p)
        img = tf.image.decode_image(raw, channels=3, expand_animations=False)
        img.set_shape([None, None, 3])
        img = tf.image.resize(img, IMG_SIZE)
        img = tf.keras.applications.mobilenet_v2.preprocess_input(img)
        return img, y

    return (
        tf.data.Dataset.from_tensor_slices((paths, labels))
        .map(load_clean, num_parallel_calls=4)
        .batch(BATCH_SIZE)
        .prefetch(2)
    )


def main() -> None:
    tf.keras.utils.set_random_seed(SEED)
    rng = random.Random(SEED)

    splits = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))
    class_names: list[str] = json.loads(CLASS_NAMES_PATH.read_text(encoding="utf-8"))

    print(f"Loading model from {BASE_MODEL_PATH} ...")
    model = tf.keras.models.load_model(BASE_MODEL_PATH)

    backbone = model.get_layer("mobilenetv2_1.00_160")
    backbone.trainable = True
    for layer in backbone.layers[:-20]:
        layer.trainable = False
    for layer in backbone.layers[-20:]:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=3e-5),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    val_ds = make_eval_ds(splits["val"][:2000])
    best_val_acc = 0.0

    for epoch in range(1, EPOCHS + 1):
        print(f"\n--- Potato + Background Fine-Tune Epoch {epoch}/{EPOCHS} ---")
        c_paths, s_paths, labels = build_epoch_pairs(splits["train"], class_names, rng)
        train_ds = (
            tf.data.Dataset.from_tensor_slices((c_paths, s_paths, labels))
            .map(load_and_augment, num_parallel_calls=4)
            .batch(BATCH_SIZE)
            .prefetch(2)
        )
        hist = model.fit(train_ds, validation_data=val_ds, epochs=1, verbose=2)
        val_acc = float(hist.history["val_accuracy"][0])
        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            model.save(OUT_MODEL_PATH)
            print(f"Saved improved model (val_acc={val_acc:.4f}) -> {OUT_MODEL_PATH}")

    best_model = tf.keras.models.load_model(OUT_MODEL_PATH)
    test_ds = make_eval_ds(splits["test"])
    y_true = np.array([x["label"] for x in splits["test"]])
    y_pred = np.argmax(best_model.predict(test_ds, verbose=0), axis=1)

    acc = accuracy_score(y_true, y_pred)
    macro_f1 = f1_score(y_true, y_pred, average="macro")
    report = classification_report(
        y_true, y_pred, target_names=class_names, output_dict=True, zero_division=0
    )

    print("\n=== UPDATED TEST RESULTS ===")
    print(f"Overall Test Accuracy ({len(y_true)} imgs): {acc:.4f} ({acc*100:.2f}%)")
    print(f"Macro F1                               : {macro_f1:.4f}")
    for p_cls in ["Potato___healthy", "Potato___Early_blight", "Potato___Late_blight"]:
        print(f"  {p_cls:25s} F1={report[p_cls]['f1-score']:.4f} (n={int(report[p_cls]['support'])})")


if __name__ == "__main__":
    main()
