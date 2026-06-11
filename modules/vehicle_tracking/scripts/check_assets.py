from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


MODULE_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = MODULE_ROOT.parents[1]
DATA_ROOT = REPOSITORY_ROOT / "data" / "vehicle"
WEIGHTS_ROOT = REPOSITORY_ROOT / "weights" / "vehicle"
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp"}
CLASS_NAMES = {0: "car", 1: "truck"}


@dataclass(frozen=True)
class SplitSummary:
    name: str
    images: int
    labels: int
    missing_labels: tuple[str, ...]
    orphan_labels: tuple[str, ...]
    objects: int
    class_counts: tuple[tuple[int, int], ...]
    invalid_classes: tuple[str, ...]


def summarize_split(split: str) -> SplitSummary:
    image_dir = DATA_ROOT / "images" / split
    label_dir = DATA_ROOT / "labels" / split

    images = {
        path.stem
        for path in image_dir.glob("*")
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
    }
    labels = {
        path.stem
        for path in label_dir.glob("*.txt")
        if path.stem.lower() != "classes"
    }

    object_count = 0
    class_counts = {class_id: 0 for class_id in CLASS_NAMES}
    invalid_classes: list[str] = []
    for label_path in label_dir.glob("*.txt"):
        if label_path.stem.lower() == "classes":
            continue
        for line_number, line in enumerate(
            label_path.read_text(encoding="utf-8").splitlines(),
            start=1,
        ):
            if not line.strip():
                continue
            object_count += 1
            try:
                class_id = int(line.split()[0])
            except (ValueError, IndexError):
                invalid_classes.append(f"{label_path.name}:{line_number}")
                continue
            if class_id not in CLASS_NAMES:
                invalid_classes.append(
                    f"{label_path.name}:{line_number}={class_id}"
                )
                continue
            class_counts[class_id] += 1

    return SplitSummary(
        name=split,
        images=len(images),
        labels=len(labels),
        missing_labels=tuple(sorted(images - labels)),
        orphan_labels=tuple(sorted(labels - images)),
        objects=object_count,
        class_counts=tuple(sorted(class_counts.items())),
        invalid_classes=tuple(invalid_classes),
    )


def main() -> int:
    failed = False
    print(f"Repository: {REPOSITORY_ROOT}")
    print(f"Data:       {DATA_ROOT}")
    print(f"Weights:    {WEIGHTS_ROOT}\n")

    for split in ("train", "val", "test"):
        summary = summarize_split(split)
        print(
            f"{split:>5}: images={summary.images}, labels={summary.labels}, "
            f"objects={summary.objects}"
        )
        if summary.objects:
            class_text = ", ".join(
                f"{CLASS_NAMES[class_id]}={count}"
                for class_id, count in summary.class_counts
            )
            print(f"       classes: {class_text}")
        if summary.images == 0:
            print(f"  [WARN] No images found for the {split} split.")
        if summary.missing_labels:
            failed = True
            print(f"  [FAIL] Missing labels: {', '.join(summary.missing_labels[:10])}")
        if summary.orphan_labels:
            failed = True
            print(f"  [FAIL] Labels without images: {', '.join(summary.orphan_labels[:10])}")
        if summary.invalid_classes:
            failed = True
            print(
                "  [FAIL] Invalid class labels: "
                f"{', '.join(summary.invalid_classes[:10])}"
            )

    required_assets = (
        DATA_ROOT / "videos" / "highway.mp4",
        WEIGHTS_ROOT / "highway_m_300.pt",
        WEIGHTS_ROOT / "deepsort" / "ckpt.t7",
    )

    print()
    for asset in required_assets:
        if asset.is_file() and asset.stat().st_size > 0:
            print(f"[OK] {asset.relative_to(REPOSITORY_ROOT)}")
        else:
            failed = True
            print(f"[FAIL] Missing asset: {asset.relative_to(REPOSITORY_ROOT)}")

    if failed:
        print("\nAsset check failed.")
        return 1

    print("\nAsset check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
