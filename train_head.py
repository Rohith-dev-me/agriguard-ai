"""Train classifier head on cached MobileNetV2 features, assemble full model, and evaluate."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.utils.class_weight import compute_class_weight

PROJECT_DIR = Path(__file__).resolve().parent
CACHE_PATH = PROJECT_DIR / "cache" / "mobilenetv2_160_features.npz"
CLASS_NAMES_PATH = PROJECT_DIR / "data" / "class_names.json"
MODELS_DIR = PROJECT_DIR / "models"
IMG_SIZE = (160, 160)
SEED = 42


def build_head(num_features: int, num_classes: int) -> tf.keras.Model:
    inputs = tf.keras.Input(shape=(num_features,), name="features")
    x = tf.keras.layers.BatchNormalization(name="head_bn")(inputs)
    x = tf.keras.layers.Dropout(0.3, name="head_drop1")(x)
    x = tf.keras.layers.Dense(256, activation="relu", name="head_dense")(x)
    x = tf.keras.layers.Dropout(0.3, name="head_drop2")(x)
    outputs = tf.keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)
    return tf.keras.Model(inputs=inputs, outputs=outputs, name="classifier_head")


def assemble_full_model(head: tf.keras.Model) -> tf.keras.Model:
    """Combine MobileNetV2 backbone + trained classifier head into one end-to-end model."""
    img_input = tf.keras.Input(shape=(*IMG_SIZE, 3), name="image")
    backbone = tf.keras.applications.MobileNetV2(
        input_shape=(*IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
        pooling="avg",
    )
    backbone.trainable = False
    feats = backbone(img_input, training=False)
    preds = head(feats)
    return tf.keras.Model(inputs=img_input, outputs=preds, name="plant_disease_mobilenetv2")


def main() -> None:
    tf.keras.utils.set_random_seed(SEED)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    class_names: list[str] = json.loads(CLASS_NAMES_PATH.read_text(encoding="utf-8"))
    num_classes = len(class_names)

    data = np.load(CACHE_PATH)
    x_train, y_train = data["x_train"], data["y_train"]
    x_val, y_val = data["x_val"], data["y_val"]
    x_test, y_test = data["x_test"], data["y_test"]

    weights_arr = compute_class_weight(
        class_weight="balanced", classes=np.arange(num_classes), y=y_train
    )
    class_weights = {i: float(w) for i, w in enumerate(weights_arr)}

    head = build_head(x_train.shape[1], num_classes)
    head.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )

    callbacks = [
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=3, min_lr=1e-5, verbose=1
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=6, restore_best_weights=True, verbose=1
        ),
    ]

    print("Training classifier head on cached features...")
    history = head.fit(
        x_train,
        y_train,
        validation_data=(x_val, y_val),
        epochs=30,
        batch_size=64,
        class_weight=class_weights,
        callbacks=callbacks,
        verbose=2,
    )

    # Evaluate on held-out test set
    y_probs = head.predict(x_test, batch_size=64, verbose=0)
    y_pred = np.argmax(y_probs, axis=1)

    test_acc = accuracy_score(y_test, y_pred)
    macro_f1 = f1_score(y_test, y_pred, average="macro")
    weighted_f1 = f1_score(y_test, y_pred, average="weighted")

    print("\n=== TEST RESULTS (Baseline Frozen MobileNetV2) ===")
    print(f"Test Accuracy : {test_acc:.4f} ({test_acc * 100:.2f}%)")
    print(f"Macro F1      : {macro_f1:.4f}")
    print(f"Weighted F1   : {weighted_f1:.4f}")

    report = classification_report(
        y_test, y_pred, target_names=class_names, output_dict=True, zero_division=0
    )
    per_class = [
        (cls, report[cls]["f1-score"], int(report[cls]["support"]))
        for cls in class_names
    ]
    per_class.sort(key=lambda x: x[1])
    print("\nLowest 5 F1 classes:")
    for cls, f1, sup in per_class[:5]:
        print(f"  {cls:50s} F1={f1:.4f} (n={sup})")

    # Save full end-to-end model + metrics
    full_model = assemble_full_model(head)
    model_path = MODELS_DIR / "plant_disease_mobilenetv2.keras"
    full_model.save(model_path)
    print(f"\nSaved end-to-end model -> {model_path}")

    metrics_out = {
        "test_accuracy": float(test_acc),
        "macro_f1": float(macro_f1),
        "weighted_f1": float(weighted_f1),
        "epochs_ran": len(history.history["loss"]),
        "best_val_accuracy": float(max(history.history["val_accuracy"])),
        "lowest_5_classes": [
            {"class": cls, "f1": float(f1), "support": sup}
            for cls, f1, sup in per_class[:5]
        ],
    }
    (MODELS_DIR / "baseline_metrics.json").write_text(
        json.dumps(metrics_out, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
