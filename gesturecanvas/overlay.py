"""OpenCV rendering, imported lazily and testable using a fake backend."""
from .geometry import Point

CONNECTIONS = ((0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),
               (5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),
               (13,17),(0,17),(17,18),(18,19),(19,20))


def pixel(point: Point, width, height):
    if width <= 0 or height <= 0:
        raise ValueError("Frame dimensions must be positive")
    return (round(max(0.0, min(1.0, point.x)) * (width - 1)),
            round(max(0.0, min(1.0, point.y)) * (height - 1)))


def render_tracking(frame, hands, metrics, *, gestures=(), backend=None):
    if backend is None:
        import cv2 as backend
    height, width = frame.shape[:2]
    gesture_by_id = {g.track_id: g for g in gestures}
    for tracked in hands:
        hand = tracked.observation
        pts = [pixel(p, width, height) for p in hand.landmarks]
        color = (180, 225, 40) if tracked.track_id % 2 else (230, 140, 70)
        for a, b in CONNECTIONS:
            backend.line(frame, pts[a], pts[b], color, 2, backend.LINE_AA)
        for p in pts:
            backend.circle(frame, p, 3, (255, 255, 255), -1, backend.LINE_AA)
        states = hand.states(width / height)
        count = sum(v is True for v in states.values())
        unknown = sum(v is None for v in states.values())
        label = f"#{tracked.track_id} {hand.handedness} | straight {count}/5"
        if unknown:
            label += f" | unknown {unknown}"
        gesture = gesture_by_id.get(tracked.track_id)
        if gesture is not None:
            label += f" | {gesture.stable.value}"
            if gesture.raw != gesture.stable:
                label += f" ({gesture.raw.value})"
            if gesture.drawing:
                backend.circle(frame, pts[8], 10, (0, 255, 255), 2, backend.LINE_AA)
        x, y = pts[0]
        backend.putText(frame, label, (min(x, max(0, width-280)), max(18, y-12)),
                        backend.FONT_HERSHEY_SIMPLEX, .5, color, 1, backend.LINE_AA)
    backend.putText(frame, f"FPS {metrics.fps:.1f} | processing {metrics.mean_processing_ms:.1f} ms",
                    (10, 24), backend.FONT_HERSHEY_SIMPLEX, .6, (255,255,255), 2, backend.LINE_AA)
    return frame
