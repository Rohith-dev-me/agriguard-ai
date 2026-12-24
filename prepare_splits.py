"""Prepare stratified train/val/test splits for PlantVillage (color)."""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image
from sklearn.model_selection import train_test_split

DATASET_DIR = Path(r"D:\Downloads\archive\plantvillage dataset\color")
PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"
ALLOWED_EXTS = {".jpg", ".jpeg", ".png"}
SEED = 42


def collect_samples(dataset_dir: Path) -> tuple[list[str], list[int], list[str], list[str]]:
    """Scan class folders, verify readable images, and return paths, labels, class names, and bad files."""
    if not dataset_dir.exists():
        raise FileNotFoundError(f"Dataset directory not found: {dataset_dir}")

    class_names = sorted([d.name for d in dataset_dir.iterdir() if d.is_dir()])
    paths: list[str] = []
    labels: list[int] = []
    bad_files: list[str] = []

    for idx, cls_name in enumerate(class_names):
        cls_dir = dataset_dir / cls_name
        for f in sorted(cls_dir.iterdir()):
            if not f.is_file() or f.suffix.lower() not in ALLOWED_EXTS:
                continue
            try:
                with Image.open(f) as img:
                    img.verify()
                paths.append(str(f))
                labels.append(idx)
            except Exception:
                bad_files.append(str(f))

    return paths, labels, class_names, bad_files


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Scanning {DATASET_DIR} ...")
    paths, labels, class_names, bad_files = collect_samples(DATASET_DIR)
    print(f"Valid images: {len(paths)} across {len(class_names)} classes.")
    if bad_files:
        print(f"Skipped {len(bad_files)} unreadable/corrupt files.")

    # 70% train, 15% val, 15% test (stratified)
    x_train, x_temp, y_train, y_temp = train_test_split(
        paths, labels, test_size=0.30, stratify=labels, random_state=SEED
    )
    x_val, x_test, y_val, y_test = train_test_split(
        x_temp, y_temp, test_size=0.50, stratify=y_temp, random_state=SEED
    )

    splits = {
        "seed": SEED,
        "dataset_dir": str(DATASET_DIR),
        "num_classes": len(class_names),
        "counts": {
            "train": len(x_train),
            "val": len(x_val),
            "test": len(x_test),
            "corrupt_skipped": len(bad_files),
        },
        "train": [{"path": p, "label": y} for p, y in zip(x_train, y_train)],
        "val": [{"path": p, "label": y} for p, y in zip(x_val, y_val)],
        "test": [{"path": p, "label": y} for p, y in zip(x_test, y_test)],
    }

    (DATA_DIR / "class_names.json").write_text(
        json.dumps(class_names, indent=2), encoding="utf-8"
    )
    (DATA_DIR / "splits.json").write_text(
        json.dumps(splits), encoding="utf-8"
    )
    print(f"Saved splits -> {DATA_DIR / 'splits.json'}")
    print(f"Train: {len(x_train)} | Val: {len(x_val)} | Test: {len(x_test)}")


if __name__ == "__main__":
    main()
