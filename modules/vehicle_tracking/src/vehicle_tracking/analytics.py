from collections import defaultdict, deque

import cv2
import numpy as np

from .tracker import TrackedVehicle


class TrackAnalytics:
    def __init__(
        self,
        enabled: bool = True,
        line_orientation: str = "horizontal",
        line_position: float = 0.6,
        trajectory_length: int = 30,
    ) -> None:
        if line_orientation not in {"horizontal", "vertical"}:
            raise ValueError("line_orientation must be horizontal or vertical")
        if not 0.0 < line_position < 1.0:
            raise ValueError("line_position must be between 0 and 1")

        self.enabled = enabled
        self.orientation = line_orientation
        self.position = line_position
        self.history: dict[int, deque[tuple[int, int]]] = defaultdict(
            lambda: deque(maxlen=trajectory_length)
        )
        self.previous_centers: dict[int, tuple[int, int]] = {}
        self.counted_ids: set[int] = set()
        self.forward = 0
        self.reverse = 0

    @property
    def total(self) -> int:
        return self.forward + self.reverse

    def update(
        self, tracks: list[TrackedVehicle], frame_shape: tuple[int, ...]
    ) -> None:
        height, width = frame_shape[:2]
        line_value = int(
            height * self.position
            if self.orientation == "horizontal"
            else width * self.position
        )

        for track in tracks:
            center = track.center
            previous = self.previous_centers.get(track.track_id)
            self.history[track.track_id].append(center)

            if self.enabled and previous and track.track_id not in self.counted_ids:
                previous_value = (
                    previous[1] if self.orientation == "horizontal" else previous[0]
                )
                current_value = (
                    center[1] if self.orientation == "horizontal" else center[0]
                )
                if previous_value < line_value <= current_value:
                    self.forward += 1
                    self.counted_ids.add(track.track_id)
                elif previous_value > line_value >= current_value:
                    self.reverse += 1
                    self.counted_ids.add(track.track_id)

            self.previous_centers[track.track_id] = center

    def draw(self, frame: np.ndarray) -> None:
        height, width = frame.shape[:2]
        if self.orientation == "horizontal":
            y = int(height * self.position)
            start, end = (0, y), (width, y)
        else:
            x = int(width * self.position)
            start, end = (x, 0), (x, height)

        if self.enabled:
            cv2.line(frame, start, end, (0, 255, 255), 2)
            text = (
                f"count: {self.total}  forward: {self.forward}  "
                f"reverse: {self.reverse}"
            )
            cv2.putText(
                frame,
                text,
                (20, 35),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 255, 255),
                2,
                cv2.LINE_AA,
            )

        for track_id, points in self.history.items():
            if len(points) < 2:
                continue
            cv2.polylines(
                frame,
                [np.asarray(points, dtype=np.int32)],
                False,
                track_color(track_id),
                2,
                cv2.LINE_AA,
            )


def track_color(track_id: int) -> tuple[int, int, int]:
    return (
        64 + (track_id * 37) % 192,
        64 + (track_id * 17) % 192,
        64 + (track_id * 29) % 192,
    )
