"""Fine-tune MobileNetV2 on segmented leaves with synthetic natural/farm backgrounds."""

from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.metrics import accuracy_score, f1_score

PROJECT_DIR = Path(__file__).resolve().parent
SPLITS_PATH = PROJECT_DIR / "data" / "splits.json"
CLASS_NAMES_PATH = PROJECT_DIR / "data" / "class_names.json"
BASE_MODEL_PATH = PROJECT_DIR / "models" / "plant_disease_mobilenetv2.keras"
ROBUST_MODEL_PATH = PROJECT_DIR / "models" / "plant_disease_mobilenetv2_robust.keras"
SEGMENTED_DIR = Path(r"D:\Downloads\archive\plantvillage dataset\segmented")

IMG_SIZE = (160, 160)
BATCH_SIZE = 32
SAMPLES_PER_CLASS_PER_EPOCH = 300  # 300 * 38 = 11,400 images/epoch (~4-5 min on CPU)
EPOCHS = 4
SEED = 42


def to_segmented_path(color_path: str) -> str | None:
    p = Path(color_path)
    cls_name = p.parent.name
    seg_p = SEGMENTED_DIR / cls_name / f"{p.stem}_final_masked.jpg"
    return str(seg_p) if seg_p.exists() else None


def make_natural_background(seed_tensor: tf.Tensor) -> tf.Tensor:
    """Generate a synthetic out-of-focus outdoor/farm background (foliage, soil, wood, sky)."""
    # Pick a base palette: 0=foliage green, 1=soil brown, 2=wood/bark, 3=overcast sky/gray
    palette_idx = tf.random.uniform([], 0, 4, dtype=tf.int32)
    palettes = tf.constant(
        [
            [55.0, 95.0, 40.0],   # foliage green
            [95.0, 72.0, 52.0],   # soil brown
            [115.0, 95.0, 75.0],  # wood / dry stem
            [140.0, 150.0, 145.0], # overcast / light gray
        ],
        dtype=tf.float32,
    )
    base_color = palettes[palette_idx]

    # Low-res noise upsampled with bilinear interpolation = realistic bokeh/out-of-focus blobs
    low_res = tf.random.uniform([10, 10, 3], minval=-45.0, maxval=45.0, dtype=tf.float32)
    blobs = tf.image.resize(low_res, IMG_SIZE, method=tf.image.ResizeMethod.BILINEAR)

    # Medium-res foliage/texture blobs
    med_res = tf.random.uniform([24, 24, 3], minval=-22.0, maxval=22.0, dtype=tf.float32)
    med_blobs = tf.image.resize(med_res, IMG_SIZE, method=tf.image.ResizeMethod.BILINEAR)

    bg = tf.clip_by_value(base_color + blobs + med_blobs, 0.0, 255.0)
    return bg


def augment_and_composite(
    color_p: tf.Tensor, seg_p: tf.Tensor, label: tf.Tensor, force_bg: bool = False
) -> tuple[tf.Tensor, tf.Tensor]:
    has_seg = tf.strings.length(seg_p) > 0
    want_seg = tf.constant(True) if force_bg else (tf.random.uniform([]) < 0.70)
    use_seg = tf.logical_and(has_seg, want_seg)

    def load_seg() -> tf.Tensor:
        raw = tf.io.read_file(seg_p)
        img = tf.image.decode_image(raw, channels=3, expand_animations=False)
        img.set_shape([None, None, 3])
        img = tf.image.resize(img, IMG_SIZE)
        # Black background mask in segmented PlantVillage images
        fg_mask = tf.reduce_max(img, axis=-1, keepdims=True) > 15.0
        bg = make_natural_background(label)
        return tf.where(fg_mask, img, bg)

    def load_col() -> tf.Tensor:
        raw = tf.io.read_file(color_p)
        img = tf.image.decode_image(raw, channels=3, expand_animations=False)
        img.set_shape([None, None, 3])
        return tf.image.resize(img, IMG_SIZE)

    img = tf.cond(use_seg, load_seg, load_col)

    # Geometric & photometric augmentations (real-world camera variation)
    img = tf.image.random_flip_left_right(img)
    img = tf.image.random_flip_up_down(img)
    k = tf.random.uniform([], 0, 4, dtype=tf.int32)
    img = tf.image.rot90(img, k=k)

    # Random crop & resize (zoom 78% - 100%)
    crop_scale = tf.random.uniform([], 0.78, 1.0)
    crop_h = tf.cast(crop_scale * IMG_SIZE[0], tf.int32)
    crop_w = tf.cast(crop_scale * IMG_SIZE[1], tf.int32)
    img = tf.image.random_crop(img, size=[crop_h, crop_w, 3])
    img = tf.image.resize(img, IMG_SIZE)

    img = tf.image.random_brightness(img, max_delta=18.0)
    img = tf.image.random_contrast(img, lower=0.85, upper=1.15)
    img = tf.clip_by_value(img, 0.0, 255.0)
    img = tf.keras.applications.mobilenet_v2.preprocess_input(img)
    return img, label


def build_balanced_epoch_pairs(
    train_items: list[dict], num_classes: int, rng: random.Random
) -> tuple[list[str], list[str], list[int]]:
    by_class: dict[int, list[tuple[str, str]]] = {c: [] for c in range(num_classes)}
    for item in train_items:
        seg = to_segmented_path(item["path"])
        by_class[item["label"]].append((item["path"], seg or ""))

    c_paths, s_paths, labels = [], [], []
    for c in range(num_classes):
        pool = by_class[c]
        chosen = rng.choices(pool, k=SAMPLES_PER_CLASS_PER_EPOCH)
        for cp, sp in chosen:
            c_paths.append(cp)
            s_paths.append(sp)
            labels.append(c)

    combined = list(zip(c_paths, s_paths, labels))
    rng.shuffle(combined)
    c_out, s_out, y_out = zip(*combined)
    return list(c_out), list(s_out), list(y_out)


def make_clean_val_ds(items: list[dict]) -> tf.data.Dataset:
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
    class_names = json.loads(CLASS_NAMES_PATH.read_text(encoding="utf-8"))
    num_classes = len(class_names)

    print(f"Loading baseline model from {BASE_MODEL_PATH} ...")
    model = tf.keras.models.load_model(BASE_MODEL_PATH)

    # Unfreeze the last 30 layers of the MobileNetV2 backbone (keep BatchNorm frozen)
    backbone = model.get_layer("mobilenetv2_1.00_160")
    backbone.trainable = True
    for layer in backbone.layers[:-30]:
        layer.trainable = False
    for layer in backbone.layers[-30:]:
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    val_ds = make_clean_val_ds(splits["val"][:2000])
    best_val_acc = 0.0

    for epoch in range(1, EPOCHS + 1):
        print(f"\n--- Background-Robust Epoch {epoch}/{EPOCHS} ---")
        c_paths, s_paths, labels = build_balanced_epoch_pairs(
            splits["train"], num_classes, rng
        )
        train_ds = (
            tf.data.Dataset.from_tensor_slices((c_paths, s_paths, labels))
            .map(lambda c, s, y: augment_and_composite(c, s, y, False), num_parallel_calls=4)
            .batch(BATCH_SIZE)
            .prefetch(2)
        )
        hist = model.fit(train_ds, validation_data=val_ds, epochs=1, verbose=2)
        val_acc = float(hist.history["val_accuracy"][0])
        if val_acc >= best_val_acc:
            best_val_acc = val_acc
            model.save(ROBUST_MODEL_PATH)
            print(f"Saved improved robust model (val_acc={val_acc:.4f}) -> {ROBUST_MODEL_PATH}")

    # Evaluate on held-out test set (clean color)
    best_model = tf.keras.models.load_model(ROBUST_MODEL_PATH)
    test_ds = make_clean_val_ds(splits["test"])
    y_true = np.array([x["label"] for x in splits["test"]])
    y_pred = np.argmax(best_model.predict(test_ds, verbose=0), axis=1)
    clean_acc = accuracy_score(y_true, y_pred)
    clean_f1 = f1_score(y_true, y_pred, average="macro")

    # Evaluate on synthetic natural-background test subset (1,500 images)
    bg_items = [x for x in splits["test"][:1500] if to_segmented_path(x["path"]) is not None]
    bg_c = [x["path"] for x in bg_items]
    bg_s = [to_segmented_path(x["path"]) for x in bg_items]
    bg_y = [x["label"] for x in bg_items]
    bg_ds = (
        tf.data.Dataset.from_tensor_slices((bg_c, bg_s, bg_y))
        .map(lambda c, s, y: augment_and_composite(c, s, y, True), num_parallel_calls=4)
        .batch(BATCH_SIZE)
        .prefetch(2)
    )
    bg_pred = np.argmax(best_model.predict(bg_ds, verbose=0), axis=1)
    bg_acc = accuracy_score(bg_y, bg_pred)

    print("\n=== ROBUST MODEL TEST RESULTS ===")
    print(f"Clean Test Accuracy ({len(y_true)} imgs)        : {clean_acc:.4f} ({clean_acc*100:.2f}%)")
    print(f"Clean Test Macro F1                     : {clean_f1:.4f}")
    print(f"Natural-BG Test Accuracy ({len(bg_y)} imgs)  : {bg_acc:.4f} ({bg_acc*100:.2f}%)")

    (PROJECT_DIR / "models" / "robust_metrics.json").write_text(
        json.dumps(
            {
                "clean_test_accuracy": float(clean_acc),
                "clean_macro_f1": float(clean_f1),
                "natural_bg_test_accuracy": float(bg_acc),
            },
            indent=2,
        ),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
