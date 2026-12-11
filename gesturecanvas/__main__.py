"""Local camera preview. Run with --camera to explicitly select a device."""
import argparse
from pathlib import Path
from dataclasses import replace
from datetime import datetime, timezone
from time import perf_counter_ns

from .camera import Camera, CameraConfig, FrameClock
from .tracking import Tracker, TrackingConfig
from .stabilization import HandStabilizer
from .diagnostics import FrameMetrics
from .overlay import render_tracking
from .gestures import GestureConfig, GestureEngine
from .canvas import Canvas, DrawingController, PALETTE
from .raster import CanvasRenderer


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--camera", type=int, required=True, help="Local camera device index")
    p.add_argument("--model", type=Path, default=Path("models/hand_landmarker.task"))
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--height", type=int, default=720)
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--hands", type=int, choices=(1, 2), default=2)
    p.add_argument("--confidence", type=float, default=0.5)
    p.add_argument("--smoothing", type=float, default=0.55)
    p.add_argument("--gesture-debounce-ms", type=int, default=90)
    p.add_argument("--pinch-enter", type=float, default=0.28)
    p.add_argument("--pinch-exit", type=float, default=0.40)
    p.add_argument("--export-dir", type=Path, default=Path("exports"))
    p.add_argument("--no-mirror", action="store_true")
    return p


def run(args):
    camera_config = CameraConfig(args.camera, args.width, args.height, args.fps)
    tracking_config = TrackingConfig(args.model, args.hands, args.confidence,
                                     args.confidence, args.confidence)
    stabilizer = HandStabilizer(alpha=args.smoothing)
    gestures = GestureEngine(GestureConfig(pinch_enter=args.pinch_enter,
                                          pinch_exit=args.pinch_exit,
                                          debounce_ms=args.gesture_debounce_ms))
    if not args.model.is_file():
        raise FileNotFoundError("Local model missing; see docs/MODEL_SETUP.md")
    import cv2
    clock, metrics = FrameClock(), FrameMetrics()
    canvas = Canvas()
    drawing = DrawingController(canvas)
    renderer = CanvasRenderer()
    notice = ""
    name = "GestureCanvas | Local drawing studio"
    try:
        with Tracker(tracking_config) as tracker, Camera(camera_config) as camera:
            cv2.namedWindow(name, cv2.WINDOW_NORMAL)
            while True:
                frame = camera.read()
                if not args.no_mirror:
                    frame = cv2.flip(frame, 1)
                height, width = frame.shape[:2]
                timestamp = clock.next_ms()
                started = perf_counter_ns()
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                hands = stabilizer.update(tracker.detect(rgb, timestamp), timestamp,
                                          aspect=width / height)
                gesture_states = gestures.update(hands, timestamp, aspect=width / height)
                metrics.record(timestamp, (perf_counter_ns() - started) / 1_000_000)
                drawing.update(gesture_states)
                renderer.composite(frame, canvas)
                render_tracking(frame, hands, metrics, gestures=gesture_states)
                brush = drawing.brush
                label = f'{drawing.status} | {"Eraser" if brush.erase else "Brush"} {brush.size}px | {len(canvas.done)} strokes'
                cv2.putText(frame, label, (10, 48), cv2.FONT_HERSHEY_SIMPLEX, .55, (255,255,255), 1, cv2.LINE_AA)
                cv2.putText(frame, 'D draw | 1-7 colors | E erase | +/- size | Z/Y undo/redo | C clear | S save', (10, max(18,height-30)), cv2.FONT_HERSHEY_SIMPLEX, .43, (255,255,255), 1, cv2.LINE_AA)
                if notice:
                    cv2.putText(frame, notice, (10,max(18,height-8)), cv2.FONT_HERSHEY_SIMPLEX, .45, (0,255,255), 1, cv2.LINE_AA)
                cv2.imshow(name, frame)
                key = cv2.waitKey(1) & 0xff
                if key in (27, ord("q")) or cv2.getWindowProperty(name, cv2.WND_PROP_VISIBLE) < 1:
                    break
                if key == ord("r"):
                    stabilizer.reset()
                    gestures.reset()
                    drawing.interrupt()
                elif key == ord('d'):
                    drawing.set_enabled(not drawing.enabled)
                elif ord('1') <= key <= ord('7'):
                    drawing.set_brush(replace(drawing.brush, rgb=PALETTE[key-ord('1')], erase=False))
                elif key == ord('e'):
                    drawing.set_brush(replace(drawing.brush, erase=not drawing.brush.erase))
                elif key in (ord('+'), ord('='), ord('-')):
                    delta = -2 if key == ord('-') else 2
                    drawing.set_brush(replace(drawing.brush, size=max(1,min(64,drawing.brush.size+delta))))
                elif key in (ord('z'),ord('y'),ord('c'),ord('s')):
                    drawing.interrupt()
                    if key == ord('z'):
                        canvas.undo()
                    elif key == ord('y'):
                        canvas.redo()
                    elif key == ord('c'):
                        canvas.clear()
                        notice = 'Canvas and history cleared'
                    else:
                        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
                        try:
                            path = renderer.export_png(canvas,width,height,args.export_dir / f'gesturecanvas-{stamp}.png')
                            notice = f'Saved {path.name}'
                        except (OSError,RuntimeError,ValueError) as error:
                            notice = f'Export failed: {error}'
    finally:
        cv2.destroyAllWindows()


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    try:
        run(args)
    except (ValueError, RuntimeError, OSError, ImportError) as error:
        p.exit(1, f"GestureCanvas: {error}\n")


if __name__ == "__main__":
    main()
