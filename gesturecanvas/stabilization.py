"""Small, deterministic two-hand association and smoothing; no biometric identity."""
from dataclasses import dataclass
from itertools import product
from math import hypot, isfinite

from .geometry import Point
from .tracking import HandObservation


@dataclass(frozen=True)
class TrackedHand:
    track_id: int
    observation: HandObservation


@dataclass
class _Track:
    observation: HandObservation
    wrist: Point
    seen_ms: int


class HandStabilizer:
    def __init__(self, *, alpha=0.55, max_distance=0.22, ttl_ms=250):
        if not isfinite(alpha) or not 0 < alpha <= 1:
            raise ValueError("alpha must be in (0, 1]")
        if not isfinite(max_distance) or max_distance <= 0 or ttl_ms < 0:
            raise ValueError("Invalid distance or expiration")
        self.alpha = alpha
        self.max_distance = max_distance
        self.ttl_ms = ttl_ms
        self.tracks = {}
        self.next_id = 1
        self.last_ms = -1

    def reset(self):
        self.tracks.clear()
        self.last_ms = -1

    def update(self, observations, timestamp_ms, *, aspect=1.0):
        observations = tuple(observations)
        if len(observations) > 2 or any(len(h.landmarks) != 21 for h in observations):
            raise ValueError("Expected at most two complete hands")
        if not isinstance(timestamp_ms, int) or timestamp_ms <= self.last_ms:
            raise ValueError("Timestamps must strictly increase")
        if not isfinite(aspect) or aspect <= 0:
            raise ValueError("Invalid aspect")
        self.last_ms = timestamp_ms
        self.tracks = {i: t for i, t in self.tracks.items() if timestamp_ms - t.seen_ms <= self.ttl_ms}
        options = []
        costs = []
        for hand in observations:
            row = {}
            for i, track in self.tracks.items():
                wrist = hand.landmarks[0]
                d = hypot((wrist.x - track.wrist.x) * aspect, wrist.y - track.wrist.y)
                if d <= self.max_distance:
                    old, new = track.observation.handedness, hand.handedness
                    penalty = 0.04 if old != new and "Unknown" not in (old, new) else 0
                    row[i] = d + penalty
            options.append([None, *row])
            costs.append(row)

        def rank(ids):
            matched = [i for i in ids if i is not None]
            if len(matched) != len(set(matched)):
                return (1, float("inf"), ())
            return (-len(matched), sum(costs[n][i] for n, i in enumerate(ids) if i is not None),
                    tuple(-1 if i is None else i for i in ids))

        assignment = min(product(*options), key=rank)
        visible = []
        for hand, i in zip(observations, assignment):
            wrist = hand.landmarks[0]
            if i is None:
                i = self.next_id
                self.next_id += 1
                smooth = hand
            else:
                old = self.tracks[i].observation
                points = tuple(Point(a.x + self.alpha * (b.x - a.x), a.y + self.alpha * (b.y - a.y))
                               for a, b in zip(old.landmarks, hand.landmarks))
                smooth = HandObservation(points, hand.handedness, hand.confidence)
            self.tracks[i] = _Track(smooth, wrist, timestamp_ms)
            visible.append(TrackedHand(i, smooth))
        # Retain only two tracks, preferring visible and then recently seen hands.
        active = {h.track_id for h in visible}
        keep = sorted(self.tracks, key=lambda i: (i in active, self.tracks[i].seen_ms, i), reverse=True)[:2]
        self.tracks = {i: self.tracks[i] for i in keep}
        return tuple(visible)
