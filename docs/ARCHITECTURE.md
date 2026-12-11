# Architecture

GestureCanvas has two independent local-first interaction paths. The Python desktop path uses an explicitly selected webcam and local model; the static browser path supports pointer, keyboard and simulated pinch without either dependency. The optional browser camera adapter is experimental and uses separately supplied local assets.

## Desktop data flow

```text
Camera -> BGR frame -> optional mirror -> RGB conversion
  -> MediaPipe VIDEO detector -> HandObservation
  -> HandStabilizer -> GestureEngine -> DrawingController
  -> Canvas vector history -> CanvasRenderer -> OpenCV dashboard
                                  -> explicit artwork PNG export
```

| Module | Responsibility |
|---|---|
| camera.py | Explicit capture lifecycle and monotonic frame clock |
| tracking.py | Local detector configuration and normalized observations |
| geometry.py | Aspect-aware joint angles and pinch distance |
| stabilization.py | Temporary IDs, wrist association and smoothing |
| gestures.py | Per-track heuristic classification and debounce |
| canvas.py | Bounded stroke history and drawing ownership |
| raster.py | Incremental BGRA artwork and cached compositing mask |
| diagnostics.py | Rolling FPS and mean processing time |
| overlay.py | Clipped landmark visualization |
| desktop.py | Fixed logical dashboard and shared input actions |
| __main__.py | CLI, orchestration, explicit exports and cleanup |

Two-hand association is based on geometric proximity, not persistent identity. A temporary track ID can change when hands cross or disappear. The gesture engine requires a debounced pinch before drawing; losing the observation, releasing pinch or interrupting the tool ends authorization. One track owns a stroke. Undo, redo, clearing and resolution changes invalidate the raster cache. See [tracking](TRACKING_ENGINE.md), [gestures](GESTURE_ENGINE.md), [drawing](DRAWING_STUDIO.md) and [performance](PERFORMANCE.md).

## Browser data flow

```text
Pointer / touch / keyboard / simulated pinch -> stroke controller
Optional local model + explicit camera permission -> CameraSession
  -> one-hand pinch sample -> stroke controller
Stroke controller -> Canvas 2D -> explicit PNG download
```

web/index.html defines semantic controls, web/studio.css defines responsive presentation, web/studio.js owns the artwork and input state, and web/camera.js owns asynchronous camera lifecycle and injected mock dependencies. No server is required. The browser retains bounded vector history and paints new segments directly; history edits replay it.

## Trust boundaries

Camera frames and model input stay in the local process in the implemented application. Model and runtime binaries are outside the distribution. The web content security policy restricts scripts and connections to its own origin and permits required blob/wasm usage. This is a defense-in-depth boundary, not a sandbox for arbitrary untrusted local runtimes. The optional runtime executes code in the page and must be obtained and reviewed separately.

GitHub Pages is the intended static target, limited to cleared first-party browser files. Deployment is not enabled or verified yet. See [privacy](PRIVACY.md), [configuration](CONFIGURATION.md) and [release process](RELEASE_PROCESS.md).
