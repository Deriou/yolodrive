from dataclasses import dataclass

import numpy as np

from vendor.deep_sort import DeepSort

from .detector import Detection


@dataclass(frozen=True)
class TrackedVehicle:
    x1: int
    y1: int
    x2: int
    y2: int
    class_name: str
    track_id: int

    @property
    def center(self) -> tuple[int, int]:
        return ((self.x1 + self.x2) // 2, (self.y1 + self.y2) // 2)


class VehicleTracker:
    def __init__(
        self,
        reid_weights: str,
        use_cuda: bool,
        max_distance: float = 0.2,
        minimum_confidence: float = 0.3,
        nms_max_overlap: float = 0.5,
        max_iou_distance: float = 0.7,
        max_age: int = 70,
        n_init: int = 3,
        nn_budget: int = 100,
    ) -> None:
        self.tracker = DeepSort(
            reid_weights,
            max_dist=max_distance,
            min_confidence=minimum_confidence,
            nms_max_overlap=nms_max_overlap,
            max_iou_distance=max_iou_distance,
            max_age=max_age,
            n_init=n_init,
            nn_budget=nn_budget,
            use_cuda=use_cuda,
        )

    def update(
        self, frame: np.ndarray, detections: list[Detection]
    ) -> list[TrackedVehicle]:
        boxes = np.asarray(
            [
                (
                    (item.x1 + item.x2) / 2,
                    (item.y1 + item.y2) / 2,
                    item.x2 - item.x1,
                    item.y2 - item.y1,
                )
                for item in detections
            ],
            dtype=np.float32,
        ).reshape(-1, 4)
        confidences = np.asarray(
            [item.confidence for item in detections], dtype=np.float32
        )
        classes = [item.class_name for item in detections]

        outputs = self.tracker.update(boxes, confidences, classes, frame)
        return [
            TrackedVehicle(
                x1=int(x1),
                y1=int(y1),
                x2=int(x2),
                y2=int(y2),
                class_name=str(class_name),
                track_id=int(track_id),
            )
            for x1, y1, x2, y2, class_name, track_id in outputs
        ]
