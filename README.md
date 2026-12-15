![GestureCanvas — Motion becomes art. Original vector banner.](assets/branding/banner.svg)

# GestureCanvas

**Local-first hand tracking, gesture recognition and creative drawing.**

Maintained by **Brajesh Kumar**. GestureCanvas is a new computer vision implementation with a Python desktop studio and a static browser drawing workspace. The browser works without a camera; the desktop camera path and optional browser tracking adapter are experimental and require separately obtained, authorized local assets.

[🎨 Live studio](https://brajesh31-dev.github.io/GestureCanvas/) · [✍️ First drawing](docs/FIRST_DRAWING.md) · [📚 Documentation](docs/index.md) · [Quick start](docs/INSTALLATION.md) · [Architecture](docs/ARCHITECTURE.md) · [Testing](docs/TESTING.md) · [Security](SECURITY.md) · [GitHub Actions](https://github.com/brajesh31-dev/GestureCanvas/actions)

## What you can use

| Capability | Desktop | Browser |
|---|---|---|
| Local drawing and seven-color palette | Implemented | Implemented |
| Brush sizing, transparent eraser, undo/redo | Implemented | Implemented |
| Explicit artwork-only PNG export | Headless raster verified | Chromium verified |
| Pointer, touch and keyboard drawing | Dashboard controls; gesture drawing | Chromium verified |
| Simulated pinch | Not applicable | Chromium verified |
| Camera tracking | Two-hand adapter; mock verified | Optional one-hand adapter; mock verified |
| Live camera accuracy and hardware compatibility | Unverified | Unverified |

The application is under active development, not a published release. The [live camera-free studio](https://brajesh31-dev.github.io/GestureCanvas/) was verified on commit `d1e0c05402f8876612d460fa89804f87804374d9` in [Pages run 48823191815](https://github.com/brajesh31-dev/GestureCanvas/actions/runs/48823191815). The deployed demo excludes camera controls, models and runtime binaries. This historical deployment does not establish live verification of later commits. See [Pages deployment](docs/PAGES_DEPLOYMENT.md) and [SEO metadata](docs/SEO.md).

## Quick start — no camera required

```sh
git clone https://github.com/brajesh31-dev/GestureCanvas.git
cd GestureCanvas
python -m http.server 8000 --bind 127.0.0.1
```

Open http://localhost:8000/web/ in a browser. Drag to draw, or focus the canvas and use arrow keys and Space to start/end a stroke; Escape ends drawing. Simulation mode toggles a simulated pinch and draws as the pointer moves. Select colors, adjust the brush, erase, undo, redo and explicitly export a transparent PNG. Clearing requires confirmation.

See [browser studio](docs/WEB_STUDIO.md) and [accessibility](docs/ACCESSIBILITY.md). No camera or MediaPipe dependency is required for this path.

## Optional desktop studio

Use Python 3.11 or 3.12 in a fresh virtual environment. See [installation](docs/INSTALLATION.md) before installing requirements.

```sh
python -m pip install -r requirements.txt
python -m pip check
python -m gesturecanvas --help
```

If you have authorized local model assets and intend to use a webcam, see [model setup](docs/MODEL_SETUP.md), then explicitly launch:

```sh
python -m gesturecanvas --camera 0 --model models/hand_landmarker.task
```

The application does not download a model. Press D to enable drawing, release all pinches, and pinch to start a stroke. Q or Escape exits. V switches between camera and artwork backgrounds; it does not stop capture. L toggles landmarks.

| Control | Action |
|---|---|
| 1–7 | Select color |
| E | Toggle eraser |
| + / - | Adjust size |
| Z / Y | Undo / redo |
| C then Enter | Confirm permanent clear |
| S | Export transparent artwork |
| R | Reset tracking |

See [desktop dashboard](docs/DESKTOP_UI.md), [drawing studio](docs/DRAWING_STUDIO.md) and [CLI configuration](docs/CONFIGURATION.md).

## Engineering architecture

```text
Desktop: camera -> local detector -> stabilization -> gestures
              -> drawing controller -> incremental raster -> dashboard

Browser: pointer / touch / keyboard / simulation
              -> bounded stroke history -> Canvas 2D -> PNG export
         optional local camera -> pinch samples -> drawing controller
```

Geometry uses aspect-corrected normalized coordinates and heuristic digit straightness. Temporary hand IDs and smoothing support independent tracking; gesture classification uses pinch hysteresis and activation debounce. Drawing ownership prevents simultaneous hands from transferring an active stroke. The desktop rasterizer processes only new segments in ordinary drawing and rebuilds on history edits or resize.

| Directory | Purpose |
|---|---|
| [gesturecanvas/](gesturecanvas/) | Python application and reusable modules |
| [web/](web/) | Static browser studio |
| [tests/](tests/) | Python regression tests |
| [scripts/](scripts/) | Browser automation, mock camera tests, link checks and benchmark |
| [docs/](docs/) | Technical guides and verification limits |
| [assets/branding/](assets/branding/) | Original self-contained SVG branding |
| [.github/workflows/](.github/workflows/) | Automated checks |

See [API reference](docs/API_REFERENCE.md), [tracking](docs/TRACKING_ENGINE.md), [gesture engine](docs/GESTURE_ENGINE.md) and [performance](docs/PERFORMANCE.md).

## Verification

Phase 10 passed all four jobs on [run 48791109932](https://github.com/brajesh31-dev/GestureCanvas/actions/runs/48791109932). The documentation checkpoint also passed all four jobs on [run 48796098237](https://github.com/brajesh31-dev/GestureCanvas/actions/runs/48796098237). These are historical results; consult Actions for the latest commit.

- Python 3.11 and 3.12: geometry, mock capture/detector, state, gesture and control regressions.
- Headless OpenCV: raster output, export, dashboard, incremental pixel equivalence and synthetic benchmark.
- Chromium at 1440×900 and 390×844: mouse, emulated touch, keyboard, simulated pinch, focus, status, reduced motion, history, PNG export and mock camera lifecycle.
- Local documentation links: path validation, not a live external-link crawl.
- Pages: the camera-free artifact passed local and live project-subpath desktop/mobile Chromium checks on the deployed SHA. Re-run Pages for exact-SHA verification of a later candidate.

Run the commands in [testing](docs/TESTING.md). No physical camera, model/runtime downloads, actual mobile hardware, screen reader, other browser engines or real-world tracking accuracy were established by the automated suite.

## Privacy and source rights

Artwork remains session-local and exports contain artwork only. No automatic recording, analytics or video upload is implemented. Browser capture requires an explicit model selection and Start camera; stop or switch modes to release capture. The optional local runtime is trusted executable code and is not distributed here.

Neither supplied archive, original unlicensed source, external runtime/model, nor uncleared assets are included. The supplied source's redistribution rights remain unresolved; the independently created camera-free demo is licensed under the [MIT License (demo scope only)](pages/LICENSE). Other repository files are not covered by this grant. See [source review](docs/SOURCE_REVIEW.md), [privacy](docs/PRIVACY.md) and [branding provenance](docs/BRANDING.md). Public availability is not a license grant.

## Project governance

[Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md) · [Contribution guide](CONTRIBUTING.md) · [Security reporting](SECURITY.md) · [Release process](docs/RELEASE_PROCESS.md)

[Draft camera-free preview notes](docs/RELEASE_NOTES.md) · [Release scope and source archive gate](docs/RELEASE_SCOPE.md). The existing Pages demo remains live. Do not publish a full-repository GitHub release: its automatic source archives exceed the cleared demo scope, and rights are not established for that distribution. No GitHub release has been published. The scoped MIT grant does not clear automatic full-repository source archives.
