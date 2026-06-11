import json
from pathlib import Path
import time

import cv2

from .analytics import TrackAnalytics, track_color
from .config import load_yaml
from .detector import YoloDetector
from .paths import repo_path
from .tracker import TrackedVehicle, VehicleTracker


def run_tracking(config_file: str | Path) -> dict[str, object]:
    resolved_config, config = load_yaml(config_file)
    source = repo_path(config["source"])
    output = repo_path(config["output"])

    detector_config = config.get("detector", {})
    tracker_config = config.get("tracker", {})
    counting_config = config.get("counting", {})
    visualization_config = config.get("visualization", {})

    weights = repo_path(detector_config["weights"])
    reid_weights = repo_path(tracker_config["reid_weights"])
    _require_file(source, "Input video")
    _require_file(weights, "YOLO weights")
    _require_file(reid_weights, "DeepSORT ReID weights")

    detector = YoloDetector(
        weights=str(weights),
        image_size=int(detector_config.get("image_size", 640)),
        confidence_threshold=float(
            detector_config.get("confidence_threshold", 0.25)
        ),
        iou_threshold=float(detector_config.get("iou_threshold", 0.45)),
        device=str(detector_config.get("device", "auto")),
    )
    tracker = VehicleTracker(
        reid_weights=str(reid_weights),
        use_cuda=detector.device.type == "cuda",
        max_distance=float(tracker_config.get("max_distance", 0.2)),
        minimum_confidence=float(
            tracker_config.get("minimum_confidence", 0.3)
        ),
        nms_max_overlap=float(tracker_config.get("nms_max_overlap", 0.5)),
        max_iou_distance=float(tracker_config.get("max_iou_distance", 0.7)),
        max_age=int(tracker_config.get("max_age", 70)),
        n_init=int(tracker_config.get("n_init", 3)),
        nn_budget=int(tracker_config.get("nn_budget", 100)),
    )
    analytics = TrackAnalytics(
        enabled=bool(counting_config.get("enabled", True)),
        line_orientation=str(
            counting_config.get("line_orientation", "horizontal")
        ),
        line_position=float(counting_config.get("line_position", 0.6)),
    )

    capture = cv2.VideoCapture(str(source))
    if not capture.isOpened():
        raise RuntimeError(f"Cannot open input video: {source}")

    fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))

    output.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(
        str(output),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height),
    )
    if not writer.isOpened():
        capture.release()
        raise RuntimeError(f"Cannot create output video: {output}")

    show_window = bool(visualization_config.get("show_window", False))
    draw_track_id = bool(visualization_config.get("draw_track_id", True))
    draw_trajectory = bool(
        visualization_config.get("draw_trajectory", True)
    )

    frame_count = 0
    started_at = time.perf_counter()
    try:
        while True:
            success, frame = capture.read()
            if not success:
                break

            detections = detector.detect(frame)
            tracks = tracker.update(frame, detections)
            analytics.update(tracks, frame.shape)
            _draw_tracks(frame, tracks, draw_track_id)
            if draw_trajectory or analytics.enabled:
                analytics.draw(frame)

            writer.write(frame)
            frame_count += 1
            if frame_count % 100 == 0:
                suffix = f"/{total_frames}" if total_frames > 0 else ""
                print(f"Processed {frame_count}{suffix} frames")

            if show_window:
                cv2.imshow("Vehicle tracking", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
    finally:
        capture.release()
        writer.release()
        if show_window:
            cv2.destroyAllWindows()

    elapsed = time.perf_counter() - started_at
    summary: dict[str, object] = {
        "config": str(resolved_config),
        "source": str(source),
        "output": str(output),
        "frames": frame_count,
        "elapsed_seconds": round(elapsed, 3),
        "processing_fps": round(frame_count / elapsed, 3) if elapsed else 0.0,
        "count_total": analytics.total,
        "count_forward": analytics.forward,
        "count_reverse": analytics.reverse,
    }
    output.with_suffix(".json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return summary


def _draw_tracks(
    frame, tracks: list[TrackedVehicle], draw_track_id: bool
) -> None:
    for track in tracks:
        color = track_color(track.track_id)
        cv2.rectangle(
            frame,
            (track.x1, track.y1),
            (track.x2, track.y2),
            color,
            2,
        )
        label = (
            f"{track.class_name} #{track.track_id}"
            if draw_track_id
            else track.class_name
        )
        cv2.putText(
            frame,
            label,
            (track.x1, max(20, track.y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color,
            2,
            cv2.LINE_AA,
        )


def _require_file(path: Path, label: str) -> None:
    if not path.is_file():
        raise FileNotFoundError(f"{label} not found: {path}")
