"""Rasterization uses OpenCV and NumPy only when requested."""
from pathlib import Path
from .overlay import pixel


class CanvasRenderer:
    def __init__(self):
        self.key = None
        self.layer = None

    def render(self, canvas, width, height):
        import cv2
        import numpy as np
        if width <= 0 or height <= 0 or width * height > 16_777_216:
            raise ValueError("Invalid canvas dimensions")
        key = (canvas, canvas.revision, width, height)
        if key == self.key:
            return self.layer
        layer = np.zeros((height, width, 4), dtype=np.uint8)
        for stroke in canvas.strokes():
            r,g,b = stroke.brush.rgb
            color = (0,0,0,0) if stroke.brush.erase else (b,g,r,255)
            size = max(1, round(stroke.brush.size * height / 720))
            pts = [pixel(p,width,height) for p in stroke.points]
            cv2.circle(layer, pts[0], size//2, color, -1, cv2.LINE_8)
            for a,b in zip(pts, pts[1:]):
                cv2.line(layer,a,b,color,size,cv2.LINE_8)
        self.key, self.layer = key, layer
        return layer

    def composite(self, frame, canvas):
        height,width = frame.shape[:2]
        layer = self.render(canvas,width,height)
        mask = layer[:,:,3] != 0
        frame[mask] = layer[:,:,:3][mask]
        return frame

    def export_png(self, canvas, width, height, path):
        import cv2
        path = Path(path)
        if path.suffix.lower() != ".png":
            raise ValueError("Export must have a .png suffix")
        ok, encoded = cv2.imencode(".png", self.render(canvas,width,height))
        if not ok:
            raise RuntimeError("PNG encoding failed")
        path.parent.mkdir(parents=True, exist_ok=True)
        # Never overwrite an existing image; export no webcam pixels.
        with path.open("xb") as stream:
            stream.write(encoded.tobytes())
        return path
