"""Heuristic hand gestures; no camera access or external side effects."""
from dataclasses import dataclass
from enum import Enum
from math import isfinite

from .geometry import Point


class Gesture(str, Enum):
    UNKNOWN = "Unknown"
    PINCH = "Pinch"
    FIST = "Fist"
    OPEN_PALM = "Open palm"
    POINT = "Point"
    VICTORY = "Victory"
    OTHER = "Other"


@dataclass(frozen=True)
class GestureConfig:
    pinch_enter: float = 0.28
    pinch_exit: float = 0.40
    debounce_ms: int = 90
    max_gap_ms: int = 200

    def __post_init__(self):
        if not (isfinite(self.pinch_enter) and isfinite(self.pinch_exit)
                and 0 < self.pinch_enter < self.pinch_exit):
            raise ValueError("Invalid pinch thresholds")
        if not isinstance(self.debounce_ms, int) or self.debounce_ms < 0:
            raise ValueError("Invalid debounce time")
        if not isinstance(self.max_gap_ms, int) or self.max_gap_ms <= 0:
            raise ValueError("Invalid maximum frame gap")


def classify(states, ratio, *, pinching=False, config=GestureConfig()):
    """Classify a straight-digit pattern, with pinch taking precedence."""
    if ratio is None or not isfinite(ratio) or ratio < 0:
        return Gesture.UNKNOWN
    threshold = config.pinch_exit if pinching else config.pinch_enter
    if ratio <= threshold:
        return Gesture.PINCH
    keys = ("thumb", "index", "middle", "ring", "little")
    values = tuple(states.get(key) for key in keys)
    if any(v is not True and v is not False for v in values):
        return Gesture.UNKNOWN
    if values == (True, True, True, True, True):
        return Gesture.OPEN_PALM
    fingers = values[1:]
    if fingers == (False, False, False, False):
        return Gesture.FIST
    if fingers == (True, False, False, False):
        return Gesture.POINT
    if fingers == (True, True, False, False):
        return Gesture.VICTORY
    return Gesture.OTHER


@dataclass(frozen=True)
class GestureState:
    track_id: int
    raw: Gesture
    stable: Gesture
    changed: bool
    drawing: bool
    cursor: Point


@dataclass
class _State:
    raw: Gesture
    stable: Gesture
    since_ms: int
    seen_ms: int


class GestureEngine:
    def __init__(self, config=GestureConfig()):
        self.config = config
        self.states = {}
        self.last_ms = -1

    def reset(self):
        self.states.clear()
        self.last_ms = -1

    def update(self, hands, timestamp_ms, *, aspect=1.0):
        hands = tuple(hands)
        if not isinstance(timestamp_ms, int) or timestamp_ms <= self.last_ms:
            raise ValueError("Timestamps must strictly increase")
        if not isfinite(aspect) or aspect <= 0:
            raise ValueError("Invalid aspect")
        ids = [h.track_id for h in hands]
        if len(ids) > 2 or len(ids) != len(set(ids)):
            raise ValueError("Expected up to two distinct hand tracks")
        if any(len(h.observation.landmarks) != 21 for h in hands):
            raise ValueError("Expected 21 landmarks")
        self.last_ms = timestamp_ms
        # Never retain drawing authorization across a missed frame.
        self.states = {i: s for i, s in self.states.items()
                       if i in ids and timestamp_ms - s.seen_ms <= self.config.max_gap_ms}
        result = []
        for hand in hands:
            i, observation = hand.track_id, hand.observation
            old = self.states.get(i)
            raw = classify(observation.states(aspect), observation.pinch(aspect),
                           pinching=old is not None and old.raw == Gesture.PINCH,
                           config=self.config)
            previous = old.stable if old else Gesture.UNKNOWN
            since = old.since_ms if old and old.raw == raw else timestamp_ms
            stable = previous
            if raw == Gesture.UNKNOWN or (previous == Gesture.PINCH and raw != Gesture.PINCH):
                stable = Gesture.UNKNOWN
            if timestamp_ms - since >= self.config.debounce_ms:
                stable = raw
            self.states[i] = _State(raw, stable, since, timestamp_ms)
            # Immediate disarm on raw release, debounce only activation.
            drawing = raw == stable == Gesture.PINCH
            result.append(GestureState(i, raw, stable, stable != previous,
                                       drawing, observation.landmarks[8]))
        return tuple(result)
