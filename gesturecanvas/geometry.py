"""Pure geometry for normalized hand landmarks; no camera or model side effects."""
from dataclasses import dataclass
from math import acos, degrees, hypot, isfinite
from typing import Sequence


@dataclass(frozen=True)
class Point:
    x: float
    y: float

    def __post_init__(self):
        if not (isfinite(self.x) and isfinite(self.y)):
            raise ValueError("Coordinates must be finite")


def joint_angle(a: Point, b: Point, c: Point, aspect: float = 1.0) -> float | None:
    """Return the internal 2D joint angle; None for an indeterminate joint."""
    if not isfinite(aspect) or aspect <= 0:
        raise ValueError("Aspect ratio must be positive and finite")
    u = ((a.x - b.x) * aspect, a.y - b.y)
    v = ((c.x - b.x) * aspect, c.y - b.y)
    length = hypot(*u) * hypot(*v)
    if length <= 1e-12:
        return None
    cosine = (u[0] * v[0] + u[1] * v[1]) / length
    return degrees(acos(max(-1.0, min(1.0, cosine))))


DIGITS = ("thumb", "index", "middle", "ring", "little")


def extension_states(points: Sequence[Point], aspect: float = 1.0,
                     threshold: float = 155.0) -> dict[str, bool | None]:
    """Estimate digit straightness, not a semantic gesture or finger elevation."""
    if len(points) != 21:
        raise ValueError("Expected exactly 21 hand landmarks")
    if not isfinite(threshold) or not 0 < threshold < 180:
        raise ValueError("Threshold must lie strictly between 0 and 180")
    states = {}
    for name, start in zip(DIGITS, range(1, 21, 4)):
        first = joint_angle(*points[start:start + 3], aspect=aspect)
        second = joint_angle(*points[start + 1:start + 4], aspect=aspect)
        states[name] = None if first is None or second is None else min(first, second) >= threshold
    return states


def pinch_ratio(points: Sequence[Point], aspect: float = 1.0) -> float | None:
    """Normalize thumb-index tip separation by wrist-to-middle-base distance."""
    if len(points) != 21:
        raise ValueError("Expected exactly 21 hand landmarks")
    if not isfinite(aspect) or aspect <= 0:
        raise ValueError("Aspect ratio must be positive and finite")
    def distance(i, j):
        return hypot((points[i].x - points[j].x) * aspect, points[i].y - points[j].y)
    scale = distance(0, 9)
    return None if scale <= 1e-9 else distance(4, 8) / scale
