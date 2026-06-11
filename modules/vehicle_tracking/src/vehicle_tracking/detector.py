from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import sys

import numpy as np
import torch

from .paths import REPO_ROOT, YOLO_ROOT


if not (YOLO_ROOT / "models").is_dir():
    raise RuntimeError(
        "YOLOv5 source is missing. Run: git submodule update --init --recursive"
    )
if str(YOLO_ROOT) not in sys.path:
    sys.path.insert(0, str(YOLO_ROOT))
_yolo_config_dir = REPO_ROOT / "outputs" / "vehicle" / "yolov5-config"
_yolo_config_dir.mkdir(parents=True, exist_ok=True)
_yolo_font = _yolo_config_dir / "Arial.ttf"
if not _yolo_font.is_file():
    for _font_candidate in (
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ):
        if _font_candidate.is_file():
            shutil.copy2(_font_candidate, _yolo_font)
            break
os.environ.setdefault(
    "YOLOV5_CONFIG_DIR",
    str(_yolo_config_dir),
)

from models.common import DetectMultiBackend  # noqa: E402
from utils.augmentations import letterbox  # noqa: E402
from utils.general import check_img_size, non_max_suppression, scale_coords  # noqa: E402
from utils.torch_utils import select_device  # noqa: E402


@dataclass(frozen=True)
class Detection:
    x1: int
    y1: int
    x2: int
    y2: int
    confidence: float
    class_id: int
    class_name: str


class YoloDetector:
    def __init__(
        self,
        weights: str,
        image_size: int = 640,
        confidence_threshold: float = 0.25,
        iou_threshold: float = 0.45,
        device: str = "auto",
    ) -> None:
        selected_device = "" if device == "auto" else device
        self.device = select_device(selected_device)
        self.model = DetectMultiBackend(
            weights,
            device=self.device,
            dnn=False,
            fp16=self.device.type != "cpu",
        )
        self.stride = self.model.stride
        self.names = self.model.names
        self.image_size = check_img_size(image_size, s=self.stride)
        self.confidence_threshold = confidence_threshold
        self.iou_threshold = iou_threshold
        self.model.warmup(imgsz=(1, 3, self.image_size, self.image_size))

    @torch.no_grad()
    def detect(self, frame: np.ndarray) -> list[Detection]:
        image = letterbox(
            frame,
            self.image_size,
            stride=self.stride,
            auto=self.model.pt,
        )[0]
        image = image[:, :, ::-1].transpose(2, 0, 1)
        image = np.ascontiguousarray(image)

        tensor = torch.from_numpy(image).to(self.device)
        tensor = tensor.half() if self.model.fp16 else tensor.float()
        tensor /= 255.0
        if tensor.ndimension() == 3:
            tensor = tensor.unsqueeze(0)

        predictions = self.model(tensor, augment=False, visualize=False)
        predictions = non_max_suppression(
            predictions,
            self.confidence_threshold,
            self.iou_threshold,
            max_det=1000,
        )

        results: list[Detection] = []
        for prediction in predictions:
            if prediction is None or not len(prediction):
                continue

            prediction[:, :4] = scale_coords(
                tensor.shape[2:], prediction[:, :4], frame.shape
            ).round()
            for x1, y1, x2, y2, confidence, class_id in prediction.tolist():
                class_index = int(class_id)
                class_name = self.names[class_index]
                results.append(
                    Detection(
                        x1=int(x1),
                        y1=int(y1),
                        x2=int(x2),
                        y2=int(y2),
                        confidence=float(confidence),
                        class_id=class_index,
                        class_name=str(class_name),
                    )
                )
        return results
