"""Importing this module never opens a camera."""
from dataclasses import dataclass
from time import monotonic_ns


@dataclass(frozen=True)
class CameraConfig:
    index: int = 0
    width: int = 1280
    height: int = 720
    fps: int = 30

    def __post_init__(self):
        if self.index < 0 or min(self.width, self.height, self.fps) <= 0:
            raise ValueError("Invalid camera configuration")


class FrameClock:
    def __init__(self, clock=monotonic_ns):
        self.clock = clock
        self.last = -1

    def next_ms(self):
        self.last = max(self.last + 1, self.clock() // 1_000_000)
        return self.last


class Camera:
    def __init__(self, config=CameraConfig(), *, backend=None):
        self.config = config
        self.backend = backend
        self.capture = None

    def __enter__(self):
        if self.capture is not None:
            raise RuntimeError("Camera already open")
        if self.backend is None:
            import cv2
            self.backend = cv2
        cap = self.backend.VideoCapture(self.config.index)
        try:
            if not cap.isOpened():
                raise RuntimeError("Cannot open camera; check availability and permissions")
            cap.set(self.backend.CAP_PROP_FRAME_WIDTH, self.config.width)
            cap.set(self.backend.CAP_PROP_FRAME_HEIGHT, self.config.height)
            cap.set(self.backend.CAP_PROP_FPS, self.config.fps)
        except BaseException:
            cap.release()
            raise
        self.capture = cap
        return self

    def read(self):
        if self.capture is None:
            raise RuntimeError("Camera is not open")
        ok, frame = self.capture.read()
        if not ok or frame is None or getattr(frame, "size", 0) == 0:
            raise RuntimeError("Camera returned no usable frame")
        return frame

    def close(self):
        cap, self.capture = self.capture, None
        if cap is not None:
            cap.release()

    def __exit__(self, *_):
        self.close()
