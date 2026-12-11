# Tracking engine

The desktop preview uses MediaPipe VIDEO mode with strictly increasing frame timestamps and a local model. Run:

```sh
python -m gesturecanvas --camera 0 --model models/hand_landmarker.task
```

Use Q or Escape to quit and R to reset hand association. The preview supports resolution, requested camera FPS, hand count, confidence, smoothing and mirroring options. Camera hardware may not honor requested settings.

## Stabilization

Each observation is associated with up to two recent tracks using wrist distance in aspect-corrected coordinates and a small handedness mismatch penalty. Assignment maximizes the number of valid matches and then minimizes cost. An exponential moving average with default alpha 0.55 reduces landmark jitter; tracks expire after 250 ms. Only current observations are rendered. IDs are temporary session counters, not biometric identities. Crossed hands, occlusions and sudden movements may switch IDs.

The overlay clips normalized coordinates to frame boundaries and reports straight-digit estimates, unknown joints, temporary track IDs, reported handedness, rolling observed frame rate and mean processing latency. Processing latency covers color conversion, inference and stabilization, not camera acquisition or display rendering. These are diagnostic metrics, not measured performance guarantees.

See [MODEL_SETUP.md](MODEL_SETUP.md) for model setup. Mock tests do not establish camera compatibility, gesture accuracy or live performance. No camera data is automatically recorded, uploaded or persisted.
