# Internal API reference

These are implementation interfaces, not a stabilized third-party package contract. Python 3.11+ type syntax is used.

| Interface | Contract |
|---|---|
| Point(x, y) | Immutable finite normalized coordinate |
| joint_angle(a,b,c,aspect=1.0) | Degrees or None for a degenerate joint |
| extension_states(points,aspect=1.0,threshold=155.0) | Five straightness estimates; bool or None |
| pinch_ratio(points,aspect=1.0) | Thumb/index separation normalized by wrist-to-middle-base distance, or None |
| Camera(CameraConfig, backend=None) | Context manager; read returns usable frame; close releases capture |
| FrameClock.next_ms() | Strictly increasing integer timestamp |
| Tracker(TrackingConfig, backend=None) | Context manager; detect(rgb,timestamp_ms) returns observations |
| HandObservation | Immutable landmarks, handedness label and optional classification confidence |
| HandStabilizer.update(observations,timestamp_ms,aspect=...) | Visible temporary track IDs and smoothed observations |
| GestureEngine.update(hands,timestamp_ms,aspect=...) | Per-track raw/stable gesture, changed flag, drawing flag and cursor |
| FrameMetrics.record(timestamp_ms,processing_ms) | Rolling diagnostics; fps and mean_processing_ms properties |
| Brush | Immutable RGB color, size and eraser flag |
| Canvas | begin, append, end, strokes, undo, redo and clear |
| DrawingController | set_enabled, set_brush, interrupt and update(gestures) |
| CanvasRenderer | render, composite and export_png |
| DesktopControls.apply(action) | Shared action controller; returns save/reset/quit effect when needed |

Pass 21 ordered landmarks to geometry functions. Aspect is width divided by height. Timestamps must increase within one tracker/gesture session. Reset association and gesture state together on tracking reset. Invalid input raises ValueError; camera or model errors are reported at the application boundary. Canvas limits are enforced by the supported methods; do not mutate internal lists directly. Raster buffers are renderer-owned and may be updated in place on future render calls.

## Browser

CameraSession(video,onSample,onStatus,dependencies={}) exposes async start(file) and stop(). Optional dependencies inject loadRuntime, mediaDevices, requestFrame and cancelFrame for tests. start returns true only for the current successful startup and false for cancellation; failure may reject. A null sample disarms drawing. A sample has normalized mirrored point, rawPinch and pinching flags. Mock injection is intended for tests, not an untrusted plugin API. The rest of studio.js is private module state; it exposes no network API.

See [architecture](ARCHITECTURE.md), [configuration](CONFIGURATION.md) and [testing](TESTING.md).
