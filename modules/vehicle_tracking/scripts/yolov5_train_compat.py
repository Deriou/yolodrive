from pathlib import Path
import runpy
import sys

import torch


MODULE_ROOT = Path(__file__).resolve().parents[1]
YOLO_ROOT = MODULE_ROOT / "vendor" / "yolov5"
ORIGINAL_CLAMP_IN_PLACE = torch.Tensor.clamp_


def _integer_compatible_clamp(
    tensor: torch.Tensor,
    minimum=None,
    maximum=None,
) -> torch.Tensor:
    if not torch.is_floating_point(tensor):
        if isinstance(minimum, torch.Tensor) and minimum.numel() == 1:
            minimum = int(minimum.item())
        if isinstance(maximum, torch.Tensor) and maximum.numel() == 1:
            maximum = int(maximum.item())
    return ORIGINAL_CLAMP_IN_PLACE(tensor, minimum, maximum)


def main() -> None:
    if not (YOLO_ROOT / "train.py").is_file():
        raise FileNotFoundError(f"YOLOv5 train.py not found: {YOLO_ROOT}")

    torch.Tensor.clamp_ = _integer_compatible_clamp
    sys.path.insert(0, str(YOLO_ROOT))
    sys.argv[0] = str(YOLO_ROOT / "train.py")
    runpy.run_path(str(YOLO_ROOT / "train.py"), run_name="__main__")


if __name__ == "__main__":
    main()
