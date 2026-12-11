"""Desktop dashboard: pure controls plus lazily imported OpenCV rendering."""
from dataclasses import dataclass, replace

from .canvas import PALETTE

WIDTH, HEIGHT = 1120, 720
VIEWPORT = (20, 82, 780, 568)
COLOR_NAMES = ("White", "Black", "Teal", "Blue", "Rose", "Yellow", "Purple")


@dataclass(frozen=True)
class Button:
    action: str
    label: str
    x: int
    y: int
    width: int
    height: int

    def contains(self, x, y):
        return self.x <= x < self.x + self.width and self.y <= y < self.y + self.height


BUTTONS = (
    Button("draw", "Drawing", 824, 230, 134, 36),
    Button("erase", "Eraser", 968, 230, 132, 36),
    Button("view", "Camera / art", 824, 274, 134, 36),
    Button("overlay", "Landmarks", 968, 274, 132, 36),
    *(Button(f"color:{i}", name, 824 + i * 40, 342, 32, 32)
      for i, name in enumerate(COLOR_NAMES)),
    Button("smaller", "-", 824, 400, 44, 36),
    Button("larger", "+", 1056, 400, 44, 36),
    Button("undo", "Undo", 824, 450, 134, 36),
    Button("redo", "Redo", 968, 450, 132, 36),
    Button("clear", "Clear", 824, 494, 134, 36),
    Button("save", "Export PNG", 968, 494, 132, 36),
    Button("reset", "Reset tracking", 824, 538, 276, 36),
    Button("quit", "Exit studio", 824, 582, 276, 36),
)


def hit_test(x, y):
    return next((b.action for b in BUTTONS if b.contains(x, y)), None)


def keyboard_action(key):
    if ord("1") <= key <= ord("7"):
        return f"color:{key - ord('1')}"
    return {27:"quit", ord("q"):"quit", ord("d"):"draw", ord("e"):"erase",
            ord("+"):"larger", ord("="):"larger", ord("-"):"smaller",
            ord("z"):"undo", ord("y"):"redo", ord("c"):"request_clear",
            13:"confirm_clear",
            ord("s"):"save", ord("r"):"reset", ord("v"):"view",
            ord("l"):"overlay"}.get(key)


class DesktopControls:
    """Shared keyboard and mouse behavior; file I/O remains in the caller."""
    def __init__(self, drawing):
        self.drawing = drawing
        self.artwork_only = False
        self.show_landmarks = True
        self.confirm_clear = False
        self.notice = "Enable drawing to begin"

    def apply(self, action):
        if action is None:
            return None
        d, c = self.drawing, self.drawing.canvas
        if action not in ("clear", "request_clear", "confirm_clear") and self.confirm_clear:
            self.confirm_clear = False
            self.notice = "Clear cancelled"
        if action == "draw":
            d.set_enabled(not d.enabled)
        elif action == "erase":
            d.set_brush(replace(d.brush, erase=not d.brush.erase))
        elif action.startswith("color:"):
            index = int(action.split(":")[1])
            if not 0 <= index < len(PALETTE):
                raise ValueError("Unknown color")
            d.set_brush(replace(d.brush, rgb=PALETTE[index], erase=False))
        elif action in ("smaller", "larger"):
            delta = 2 if action == "larger" else -2
            d.set_brush(replace(d.brush, size=max(1, min(64, d.brush.size + delta))))
        elif action == "view":
            d.interrupt()
            self.artwork_only = not self.artwork_only
        elif action == "overlay":
            self.show_landmarks = not self.show_landmarks
        elif action in ("undo", "redo"):
            d.interrupt()
            (c.undo if action == "undo" else c.redo)()
        elif action in ("clear", "request_clear", "confirm_clear"):
            if action == "confirm_clear" and not self.confirm_clear:
                return None
            d.set_enabled(False)
            if self.confirm_clear and action != "request_clear":
                c.clear()
                self.confirm_clear = False
                self.notice = "Canvas and history cleared"
            else:
                self.confirm_clear = True
                self.notice = "Confirm Clear or press Enter"
        elif action in ("save", "reset", "quit"):
            d.interrupt()
            return action
        else:
            raise ValueError("Unknown desktop action")
        return None


def fit_viewport(width, height):
    if width <= 0 or height <= 0:
        raise ValueError("Invalid source frame")
    x, y, w, h = VIEWPORT
    scale = min(w / width, h / height)
    fw, fh = max(1, round(width * scale)), max(1, round(height * scale))
    return x + (w-fw)//2, y + (h-fh)//2, fw, fh


def render_dashboard(frame, controls, hands, gestures, metrics):
    import cv2
    import numpy as np

    board = np.full((HEIGHT, WIDTH, 3), (20, 16, 12), dtype=np.uint8)
    d = controls.drawing
    def rect(x, y, w, h, color):
        cv2.rectangle(board, (x,y), (x+w-1,y+h-1), color, -1)
    def text(value, x, y, scale=.50, color=(224,228,235)):
        cv2.putText(board, str(value), (x,y), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, color, 1, cv2.LINE_AA)
    rect(0,0,WIDTH,66,(37,30,23))
    text("GESTURE / CANVAS",20,28,.76,(191,212,45))
    text("LOCAL COMPUTER VISION STUDIO",20,49,.39)
    text(f"{metrics.fps:.1f} FPS  |  {metrics.mean_processing_ms:.1f} ms",824,29,.52)
    text("LOCAL PROCESSING / NO RECORDING",824,49,.37)
    rect(*VIEWPORT,(9,9,9))
    h,w = frame.shape[:2]
    x,y,fw,fh = fit_viewport(w,h)
    board[y:y+fh,x:x+fw] = cv2.resize(frame,(fw,fh),interpolation=cv2.INTER_AREA if fw<w else cv2.INTER_LINEAR)
    rect(812,82,298,568,(37,30,23))
    text("TRACKING DASHBOARD",824,106,.58)
    text(f"{len(hands)} / 2 hands visible",824,132,.49)
    by_id = {g.track_id:g for g in gestures}
    for i,hand in enumerate(hands[:2]):
        gesture = by_id.get(hand.track_id)
        label = gesture.stable.value if gesture else "Unknown"
        text(f"#{hand.track_id} {hand.observation.handedness} | {label}",824,157+i*21,.46)
    text(d.status,824,211,.47,(191,212,45))
    text("PALETTE",824,332,.43)
    text(f"BRUSH SIZE: {d.brush.size}px",824,391,.43)
    text(f"{len(d.canvas.done)} strokes | {len(d.canvas.redo_stack)} redo",879,423,.41)
    for b in BUTTONS:
        active = (b.action == "draw" and d.enabled or b.action == "erase" and d.brush.erase
                  or b.action == "view" and controls.artwork_only
                  or b.action == "overlay" and controls.show_landmarks
                  or b.action == "clear" and controls.confirm_clear)
        color = (72,76,42) if active else (62,49,38)
        if b.action.startswith("color:"):
            index = int(b.action.split(":")[1])
            rgb = PALETTE[index]
            rect(b.x,b.y,b.width,b.height,(130,140,150))
            if d.brush.rgb == rgb and not d.brush.erase:
                rect(b.x+1,b.y+1,b.width-2,b.height-2,(255,255,255))
            rect(b.x+4,b.y+4,b.width-8,b.height-8,rgb[::-1])
            continue
        rect(b.x,b.y,b.width,b.height,color)
        label = "Confirm clear" if b.action == "clear" and controls.confirm_clear else b.label
        text(label,b.x+8,b.y+23,.44)
    text("ARTWORK VIEW" if controls.artwork_only else "CAMERA VIEW",20,677,.46,(191,212,45))
    text(controls.notice[:100],20,699,.45)
    text("D draw  V view  L landmarks  S save  Q quit",824,679,.36)
    return board
