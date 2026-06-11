import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

import yaml


MODULE_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = MODULE_ROOT.parents[1]
YOLO_ROOT = MODULE_ROOT / "vendor" / "yolov5"


def repo_path(value: str | Path) -> Path:
    path = Path(value).expanduser()
    return path.resolve() if path.is_absolute() else (REPO_ROOT / path).resolve()


def load_config(path: str | Path) -> dict[str, Any]:
    resolved = Path(path)
    if not resolved.is_absolute():
        working_path = (Path.cwd() / resolved).resolve()
        resolved = (
            working_path
            if working_path.exists()
            else (MODULE_ROOT / resolved).resolve()
        )
    with resolved.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}
    if not isinstance(config, dict):
        raise ValueError(f"Training config must contain a mapping: {resolved}")
    return config


def create_runtime_dataset(dataset_file: Path) -> Path:
    with dataset_file.open("r", encoding="utf-8") as file:
        dataset = yaml.safe_load(file) or {}

    dataset["path"] = repo_path(dataset["path"]).as_posix()
    runtime_dir = REPO_ROOT / "outputs" / "vehicle" / "runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    runtime_file = runtime_dir / "dataset.yaml"
    with runtime_file.open("w", encoding="utf-8") as file:
        yaml.safe_dump(dataset, file, allow_unicode=True, sort_keys=False)
    return runtime_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Train the vehicle detector.")
    parser.add_argument(
        "--config",
        default=str(MODULE_ROOT / "configs" / "train.yaml"),
    )
    parser.add_argument("--epochs", type=int)
    parser.add_argument("--batch-size", type=int)
    parser.add_argument("--device")
    args = parser.parse_args()

    if not (YOLO_ROOT / "train.py").is_file():
        raise FileNotFoundError(
            "YOLOv5 source is missing. Run: "
            "git submodule update --init --recursive"
        )

    config = load_config(args.config)
    runtime_dataset = create_runtime_dataset(repo_path(config["dataset"]))
    weights_value = str(config.get("weights", "")).strip()
    weights = str(repo_path(weights_value)) if weights_value else ""
    project = repo_path(config.get("project", "outputs/vehicle/training"))
    project.mkdir(parents=True, exist_ok=True)
    yolo_config_dir = REPO_ROOT / "outputs" / "vehicle" / "yolov5-config"
    yolo_config_dir.mkdir(parents=True, exist_ok=True)
    _ensure_yolo_font(yolo_config_dir)

    command = [
        sys.executable,
        str(MODULE_ROOT / "scripts" / "yolov5_train_compat.py"),
        "--data",
        str(runtime_dataset),
        "--weights",
        weights,
        "--epochs",
        str(args.epochs or config.get("epochs", 100)),
        "--batch-size",
        str(args.batch_size or config.get("batch_size", 8)),
        "--imgsz",
        str(config.get("image_size", 640)),
        "--workers",
        str(config.get("workers", 4)),
        "--project",
        str(project),
        "--name",
        str(config.get("name", "vehicle_yolov5")),
        "--exist-ok",
    ]

    device = args.device or str(config.get("device", "auto"))
    if device != "auto":
        command.extend(["--device", device])
    if bool(config.get("cache_images", False)):
        command.append("--cache")

    print("Training command:")
    print(subprocess.list2cmdline(command))
    environment = os.environ.copy()
    environment["YOLOV5_CONFIG_DIR"] = str(yolo_config_dir)
    subprocess.run(
        command,
        cwd=YOLO_ROOT,
        env=environment,
        check=True,
    )


def _ensure_yolo_font(config_dir: Path) -> None:
    target = config_dir / "Arial.ttf"
    if target.is_file():
        return

    candidates = (
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    )
    for candidate in candidates:
        if candidate.is_file():
            shutil.copy2(candidate, target)
            return


if __name__ == "__main__":
    main()
