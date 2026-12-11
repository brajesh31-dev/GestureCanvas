# GestureCanvas

Real-time hand tracking, finger recognition and touchless drawing studio.

Maintained by Brajesh Kumar. GestureCanvas is a new implementation of a local-first computer vision workspace using Python, OpenCV and MediaPipe. The target functionality includes two-hand landmark tracking, finger extension detection and gesture-controlled drawing.

## Development status

The repository now includes dependency-free geometry utilities, explicit camera lifecycle management, a monotonic frame clock and a local MediaPipe VIDEO-mode adapter. Mock-based lifecycle and adapter tests are configured in CI. The local desktop preview now includes two-hand association, exponential smoothing, landmark overlays and rolling diagnostics. The drawing studio includes continuous strokes, palette, eraser, undo/redo and transparent PNG export, with a graphical desktop dashboard and shared mouse/keyboard controls. Actual webcam/model inference, live drawing usability, browser inference and deployment remain unverified.

## Local model setup

See [MODEL_SETUP.md](docs/MODEL_SETUP.md) for the explicit local model path and setup requirements. No model is downloaded automatically. Launch the tracking preview explicitly with `python -m gesturecanvas --camera 0 --model models/hand_landmarker.task`. Press Q or Escape to exit, or R to reset tracking. See [TRACKING_ENGINE.md](docs/TRACKING_ENGINE.md) for configuration and limitations. Press D to enable drawing, then release and pinch to begin a stroke.

## Gesture recognition

The desktop preview includes heuristic pinch, fist, open palm, pointing and victory recognition, with independent per-hand state, hysteresis and configurable debounce. A highlighted fingertip indicates debounced pinch activation. Drawing occurs only when drawing mode is enabled and armed. See [GESTURE_ENGINE.md](docs/GESTURE_ENGINE.md) for rules and limitations.

## Drawing studio

Use 1–7 for colors, E for eraser, +/- for size, Z/Y for undo/redo, C then Enter to permanently clear history and S for artwork-only PNG export. See [DRAWING_STUDIO.md](docs/DRAWING_STUDIO.md) for the full controls and limits.

## Desktop interface

The dashboard includes a clickable toolbar, palette, brush sizing, tracking status, camera/artwork display modes (V) and landmark visibility (L). Artwork mode hides the camera background but does not stop local inference. See [DESKTOP_UI.md](docs/DESKTOP_UI.md).

## Browser studio

Serve the repository with `python -m http.server 8000` and open http://localhost:8000/web/. The browser studio supports pointer, keyboard and simulated pinch drawing without a camera. Optional one-hand camera inference requires a separately installed local MediaPipe runtime and model. See [WEB_STUDIO.md](docs/WEB_STUDIO.md).

## Performance

Desktop artwork rasterization now processes only new stroke segments during normal drawing, reuses the compositing mask on unchanged frames and rebuilds after history edits or resizing. Run `python scripts/benchmark_render.py` with OpenCV and NumPy installed. See [PERFORMANCE.md](docs/PERFORMANCE.md) for the benchmark scope and limitations.

## Privacy

Camera processing is intended to remain local. No automatic recording or video upload is planned. Camera permission must be explicit, and model downloads must be separate from camera execution.

## Source and licensing

The supplied archive contains an unlicensed Python script and dependency list. Its redistribution rights are unresolved; the original files are not included here. New implementation work is distinct from that source. See [source review](docs/SOURCE_REVIEW.md).

## Roadmap

See [ROADMAP.md](ROADMAP.md) for planned features and verification gates.
