"""Translate local MediaPipe results into independent geometry objects."""
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

from .geometry import Point, extension_states, pinch_ratio


@dataclass(frozen=True)
class HandObservation:
    landmarks: tuple[Point, ...]
    handedness: str
    confidence: float | None

    def states(self, aspect=1.0):
        return extension_states(self.landmarks, aspect)

    def pinch(self, aspect=1.0):
        return pinch_ratio(self.landmarks, aspect)


def parse_result(result):
    hands = []
    categories = getattr(result, "handedness", None) or []
    for i, landmarks in enumerate(result.hand_landmarks):
        if len(landmarks) != 21:
            continue
        try:
            points = tuple(Point(float(p.x), float(p.y)) for p in landmarks)
        except (ValueError, TypeError, AttributeError):
            continue
        group = categories[i] if i < len(categories) else []
        category = group[0] if group else None
        label = getattr(category, "category_name", None)
        score = getattr(category, "score", None)
        confidence = float(score) if isinstance(score, (int, float)) and isfinite(score) and 0 <= score <= 1 else None
        hands.append(HandObservation(points, label if label in ("Left", "Right") else "Unknown", confidence))
    return tuple(hands)


@dataclass(frozen=True)
class TrackingConfig:
    model: Path
    max_hands: int = 2
    min_detection: float = 0.5
    min_presence: float = 0.5
    min_tracking: float = 0.5

    def __post_init__(self):
        if self.max_hands not in (1, 2):
            raise ValueError("Supported hand count is one or two")
        if any(not isfinite(v) or not 0 <= v <= 1 for v in (self.min_detection, self.min_presence, self.min_tracking)):
            raise ValueError("Confidence thresholds must be in [0, 1]")


class Tracker:
    def __init__(self, config, *, backend=None):
        self.config = config
        self.backend = backend
        self.detector = None
        self.last_timestamp = -1

    def __enter__(self):
        if self.detector is not None:
            raise RuntimeError("Tracker already open")
        if not Path(self.config.model).is_file():
            raise FileNotFoundError("Local hand landmarker model missing; see docs/MODEL_SETUP.md")
        if self.backend is None:
            import mediapipe as mp
            self.backend = mp
        mp = self.backend
        vision = mp.tasks.vision
        options = vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(self.config.model)),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=self.config.max_hands,
            min_hand_detection_confidence=self.config.min_detection,
            min_hand_presence_confidence=self.config.min_presence,
            min_tracking_confidence=self.config.min_tracking,
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.last_timestamp = -1
        return self

    def detect(self, rgb, timestamp_ms):
        if self.detector is None:
            raise RuntimeError("Tracker is not open")
        if not isinstance(timestamp_ms, int) or timestamp_ms <= self.last_timestamp:
            raise ValueError("Frame timestamp must be a strictly increasing integer")
        image = self.backend.Image(image_format=self.backend.ImageFormat.SRGB, data=rgb)
        self.last_timestamp = timestamp_ms
        return parse_result(self.detector.detect_for_video(image, timestamp_ms))

    def close(self):
        detector, self.detector = self.detector, None
        if detector is not None:
            detector.close()

    def __exit__(self, *_):
        self.close()
