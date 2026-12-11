"""Incremental artwork rasterization with history invalidation."""
from pathlib import Path
from .overlay import pixel


class CanvasRenderer:
    def __init__(self):
        self.key = None
        self.layer = None
        self.mask = None
        self.epoch = None
        self.completed = 0
        self.active_points = 0
        self.segments_rendered = 0
        self.rebuilds = 0

    def _draw(self, brush, points, start, width, height, cv2):
        if not points or start >= len(points):
            return
        r, g, b = brush.rgb
        color = (0, 0, 0, 0) if brush.erase else (b, g, r, 255)
        size = max(1, round(brush.size * height / 720))
        if start == 0:
            cv2.circle(self.layer, pixel(points[0], width, height),
                       size // 2, color, -1, cv2.LINE_8)
            start = 1
        previous = pixel(points[start - 1], width, height)
        for index in range(start, len(points)):
            current = pixel(points[index], width, height)
            cv2.line(self.layer, previous, current, color, size, cv2.LINE_8)
            previous = current
            self.segments_rendered += 1

    def render(self, canvas, width, height):
        import cv2
        import numpy as np
        if width <= 0 or height <= 0 or width * height > 16_777_216:
            raise ValueError("Invalid canvas dimensions")
        key = (canvas, canvas.revision, width, height)
        if key == self.key:
            return self.layer

        identity = (canvas, canvas.render_epoch, width, height)
        if identity != self.epoch:
            self.layer = np.zeros((height, width, 4), dtype=np.uint8)
            self.mask = None
            self.completed = self.active_points = 0
            self.epoch = identity
            self.rebuilds += 1

        # A formerly active stroke may have been completed since the last render.
        for index in range(self.completed, len(canvas.done)):
            stroke = canvas.done[index]
            self._draw(stroke.brush, stroke.points, self.active_points,
                       width, height, cv2)
            self.active_points = 0
        self.completed = len(canvas.done)
        self._draw(canvas.brush, canvas.active, self.active_points,
                   width, height, cv2)
        self.active_points = len(canvas.active)
        self.key = key
        self.mask = None
        return self.layer

    def composite(self, frame, canvas):
        import numpy as np
        height, width = frame.shape[:2]
        layer = self.render(canvas, width, height)
        if self.mask is None:
            self.mask = layer[:, :, 3] != 0
        # Avoid temporary arrays of all selected RGB pixels.
        np.copyto(frame, layer[:, :, :3], where=self.mask[:, :, None])
        return frame

    def export_png(self, canvas, width, height, path):
        import cv2
        path = Path(path)
        if path.suffix.lower() != ".png":
            raise ValueError("Export must have a .png suffix")
        ok, encoded = cv2.imencode(".png", self.render(canvas, width, height))
        if not ok:
            raise RuntimeError("PNG encoding failed")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(encoded.tobytes())
        return path
