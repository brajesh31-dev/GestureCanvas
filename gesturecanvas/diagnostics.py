"""Monotonic timing metrics, independent of OpenCV."""
from collections import deque
from math import isfinite


class FrameMetrics:
    def __init__(self, window=30):
        if not isinstance(window, int) or window < 2:
            raise ValueError("window must be an integer >= 2")
        self.timestamps = deque(maxlen=window)
        self.latencies = deque(maxlen=window)

    def record(self, timestamp_ms, processing_ms):
        if not isfinite(timestamp_ms) or not isfinite(processing_ms) or processing_ms < 0:
            raise ValueError("Invalid timing")
        if self.timestamps and timestamp_ms <= self.timestamps[-1]:
            raise ValueError("Frame times must increase")
        self.timestamps.append(timestamp_ms)
        self.latencies.append(processing_ms)

    @property
    def fps(self):
        if len(self.timestamps) < 2:
            return 0.0
        return 1000 * (len(self.timestamps) - 1) / (self.timestamps[-1] - self.timestamps[0])

    @property
    def mean_processing_ms(self):
        return sum(self.latencies) / len(self.latencies) if self.latencies else 0.0
