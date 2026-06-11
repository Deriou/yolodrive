from pathlib import Path


MODULE_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = MODULE_ROOT.parents[1]
YOLO_ROOT = MODULE_ROOT / "vendor" / "yolov5"


def repo_path(value: str | Path) -> Path:
    path = Path(value).expanduser()
    if path.is_absolute():
        return path.resolve()
    return (REPO_ROOT / path).resolve()


def config_path(value: str | Path) -> Path:
    path = Path(value).expanduser()
    if path.is_absolute():
        return path.resolve()

    from_working_directory = (Path.cwd() / path).resolve()
    if from_working_directory.exists():
        return from_working_directory
    return (MODULE_ROOT / path).resolve()
