# GestureCanvas

Real-time hand tracking, finger recognition and touchless drawing studio.

Maintained by Brajesh Kumar. GestureCanvas is a new implementation of a local-first computer vision workspace using Python, OpenCV and MediaPipe. The target functionality includes two-hand landmark tracking, finger extension detection and gesture-controlled drawing.

## Development status

The repository now includes dependency-free geometry utilities, explicit camera lifecycle management, a monotonic frame clock and a local MediaPipe VIDEO-mode adapter. Mock-based lifecycle and adapter tests are configured in CI. The local desktop preview now includes two-hand association, exponential smoothing, landmark overlays and rolling diagnostics. Actual webcam/model inference, drawing tools, browser showcase and deployment remain unverified.

## Local model setup

See [MODEL_SETUP.md](docs/MODEL_SETUP.md) for the explicit local model path and setup requirements. No model is downloaded automatically. Launch the tracking preview explicitly with `python -m gesturecanvas --camera 0 --model models/hand_landmarker.task`. Press Q or Escape to exit, or R to reset tracking. See [TRACKING_ENGINE.md](docs/TRACKING_ENGINE.md) for configuration and limitations. Drawing controls remain under development.

## Gesture recognition

The desktop preview includes heuristic pinch, fist, open palm, pointing and victory recognition, with independent per-hand state, hysteresis and configurable debounce. A highlighted fingertip indicates debounced pinch activation, not yet a drawing surface. See [GESTURE_ENGINE.md](docs/GESTURE_ENGINE.md) for rules and limitations.

## Privacy

Camera processing is intended to remain local. No automatic recording or video upload is planned. Camera permission must be explicit, and model downloads must be separate from camera execution.

## Source and licensing

The supplied archive contains an unlicensed Python script and dependency list. Its redistribution rights are unresolved; the original files are not included here. New implementation work is distinct from that source. See [source review](docs/SOURCE_REVIEW.md).

## Roadmap

See [ROADMAP.md](ROADMAP.md) for planned features and verification gates.
