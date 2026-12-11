"""Camera-independent drawing state. All stroke coordinates are normalized."""
from dataclasses import dataclass
from .geometry import Point

PALETTE = ((255,255,255), (0,0,0), (45,212,191), (59,130,246),
           (244,63,94), (250,204,21), (168,85,247))


@dataclass(frozen=True)
class Brush:
    rgb: tuple[int, int, int] = PALETTE[2]
    size: int = 8
    erase: bool = False

    def __post_init__(self):
        if len(self.rgb) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in self.rgb):
            raise ValueError("Expected three RGB byte values")
        if type(self.size) is not int or not 1 <= self.size <= 64:
            raise ValueError("Brush size must be 1-64 pixels at 720p")


@dataclass(frozen=True)
class Stroke:
    brush: Brush
    points: tuple[Point, ...]


class Canvas:
    def __init__(self, max_strokes=200, max_points=2048):
        if type(max_strokes) is not int or type(max_points) is not int or min(max_strokes,max_points) < 1:
            raise ValueError("Invalid canvas limits")
        self.max_strokes, self.max_points = max_strokes, max_points
        self.done, self.redo_stack, self.active = [], [], []
        self.brush = Brush()
        self.revision = 0
        self.render_epoch = 0

    def begin(self, point, brush):
        if self.active:
            raise RuntimeError("End active stroke first")
        if len(self.done) >= self.max_strokes:
            return False
        self.brush = brush
        self.active = [point]
        self.redo_stack.clear()
        self.revision += 1
        return True

    def append(self, point):
        if not self.active:
            return False
        if point == self.active[-1]:
            return True
        if len(self.active) >= self.max_points:
            return False
        self.active.append(point)
        self.revision += 1
        return True

    def end(self):
        if self.active:
            self.done.append(Stroke(self.brush, tuple(self.active)))
            self.active.clear()
            self.revision += 1

    def strokes(self):
        return tuple(self.done) + ((Stroke(self.brush, tuple(self.active)),) if self.active else ())

    def undo(self):
        self.end()
        if self.done:
            self.redo_stack.append(self.done.pop())
            self.revision += 1
            self.render_epoch += 1

    def redo(self):
        self.end()
        if self.redo_stack:
            self.done.append(self.redo_stack.pop())
            self.revision += 1
            self.render_epoch += 1

    def clear(self):
        """Explicit permanent reset, including undo/redo history."""
        self.done.clear()
        self.redo_stack.clear()
        self.active.clear()
        self.revision += 1
        self.render_epoch += 1


class DrawingController:
    def __init__(self, canvas):
        self.canvas = canvas
        self.brush = Brush()
        self.enabled = False
        self.owner = None
        self.wait_release = True
        self.status = "Drawing off"

    def interrupt(self):
        self.canvas.end()
        self.owner = None
        self.wait_release = True

    def set_enabled(self, enabled):
        self.interrupt()
        self.enabled = bool(enabled)
        self.status = "Release pinch to draw" if enabled else "Drawing off"

    def set_brush(self, brush):
        self.interrupt()
        self.brush = brush

    def update(self, gestures):
        gestures = tuple(gestures)
        pinches = {g.track_id:g.cursor for g in gestures if g.drawing}
        raw_pinch = any(g.drawing or getattr(g, 'raw', None) == 'Pinch' for g in gestures)
        if not self.enabled:
            return
        if not pinches:
            if self.owner is not None and raw_pinch:
                self.wait_release = True
            self.canvas.end()
            self.owner = None
            if not raw_pinch:
                self.wait_release = False
            self.status = "Release pinch to draw" if self.wait_release else "Ready"
            return
        if self.wait_release:
            return
        if self.owner is not None and self.owner not in pinches:
            self.interrupt()
            self.status = "Release pinch to resume"
            return
        i = self.owner if self.owner is not None else min(pinches)
        p = pinches[i]
        if not (0 <= p.x <= 1 and 0 <= p.y <= 1):
            self.interrupt()
            self.status = "Cursor outside canvas"
            return
        if self.owner is None:
            if not self.canvas.begin(p, self.brush):
                self.interrupt()
                self.status = "Canvas full: undo or clear"
                return
            self.owner = i
        elif not self.canvas.append(p):
            self.interrupt()
            self.status = "Stroke limit: release pinch"
            return
        self.status = "Erasing" if self.brush.erase else "Drawing"
