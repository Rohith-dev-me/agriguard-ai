"""Extract and cache frozen MobileNetV2 bottleneck features for fast CPU training."""

from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import tensorflow as tf

PROJECT_DIR = Path(__file__).resolve().parent
SPLITS_PATH = PROJECT_DIR / "data" / "splits.json"
CACHE_DIR = PROJECT_DIR / "cache"
OUT_PATH = CACHE_DIR / "mobilenetv2_160_features.npz"
IMG_SIZE = (160, 160)
BATCH_SIZE = 64


def make_dataset(items: list[dict]) -> tf.data.Dataset:
    paths = [x["path"] for x in items]
    labels = [x["label"] for x in items]

    def load_img(p: tf.Tensor, y: tf.Tensor) -> tuple[tf.Tensor, tf.Tensor]:
        raw = tf.io.read_file(p)
        img = tf.image.decode_image(raw, channels=3, expand_animations=False)
        img.set_shape([None, None, 3])
        img = tf.image.resize(img, IMG_SIZE)
        img = tf.keras.applications.mobilenet_v2.preprocess_input(img)
        return img, y

    return (
        tf.data.Dataset.from_tensor_slices((paths, labels))
        .map(load_img, num_parallel_calls=4)
        .batch(BATCH_SIZE)
        .prefetch(2)
    )


def extract_split(
    name: str, items: list[dict], backbone: tf.keras.Model
) -> tuple[np.ndarray, np.ndarray]:
    t0 = time.time()
    ds = make_dataset(items)
    feats_list: list[np.ndarray] = []
    labels_list: list[np.ndarray] = []
    seen = 0
    total = len(items)

    for batch_imgs, batch_labels in ds:
        feats = backbone(batch_imgs, training=False).numpy().astype(np.float32)
        feats_list.append(feats)
        labels_list.append(batch_labels.numpy().astype(np.int32))
        seen += len(batch_labels)
        if seen % 3200 < BATCH_SIZE or seen == total:
            elapsed = time.time() - t0
            print(f"[{name}] {seen}/{total} images ({elapsed:.1f}s)")

    return np.concatenate(feats_list, axis=0), np.concatenate(labels_list, axis=0)


def main() -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    splits = json.loads(SPLITS_PATH.read_text(encoding="utf-8"))

    backbone = tf.keras.applications.MobileNetV2(
        input_shape=(*IMG_SIZE, 3),
        include_top=False,
        weights="imagenet",
        pooling="avg",
    )
    backbone.trainable = False

    x_train, y_train = extract_split("train", splits["train"], backbone)
    x_val, y_val = extract_split("val", splits["val"], backbone)
    x_test, y_test = extract_split("test", splits["test"], backbone)

    np.savez(
        OUT_PATH,
        x_train=x_train,
        y_train=y_train,
        x_val=x_val,
        y_val=y_val,
        x_test=x_test,
        y_test=y_test,
    )
    size_mb = OUT_PATH.stat().st_size / (1024 * 1024)
    print(f"Saved cached features -> {OUT_PATH} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
