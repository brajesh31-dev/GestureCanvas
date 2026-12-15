# Testing and verification

## Dependency-free unit tests

```sh
python -m compileall -q gesturecanvas tests
python -m unittest discover -s tests -v
```

These cover geometry, camera/track adapters via mocks, association, diagnostics, gestures, drawing state and desktop controls. Raster tests skip when NumPy/OpenCV are missing; that is expected only in the dependency-free jobs.

## Headless raster tests

In a separate environment install the same NumPy and opencv-python-headless ranges as the CI raster job, then run:

```sh
python -m unittest discover -s tests -p test_raster.py -v
python scripts/benchmark_render.py
```

The tests check opaque black, transparent erasing, compositing, PNG format/no-overwrite behavior, dashboard rendering, incremental/full-rebuild pixel equality and cache invalidation. The benchmark checks deterministic work counts; timing is machine-dependent. See [PERFORMANCE.md](PERFORMANCE.md).

## Browser tests

In a dedicated environment install Playwright as configured in CI and its Chromium browser test binary. Run `python scripts/check_web.py`. The local test server binds loopback. Tests cover pointer, touch emulation, keyboard, simulated pinch, focus order/visibility, status DOM content, reduced motion, history, clear confirmation and RGBA export at 1440×900 and 390×844. External requests are blocked and runtime/model requests and real camera calls are forbidden. Eight fake camera scenarios exercise startup, teardown, failure, cancellation, disconnection and stale-frame disarming.

## Camera-free publication checks

The approved public demo is verified separately from the local optional-camera
studio. Run `python scripts/check_pages.py` to stage exactly the eight allowed
files and exercise them on a project subpath. Checks compare the served
artifact with the build from the checked-out commit and confirm that Escape
dismisses Clear without changing the drawing, returning focus to the Clear
button. For live comparisons, check out the deployed commit and pass its SHA
explicitly; see [Pages deployment](PAGES_DEPLOYMENT.md).

## Evidence and limits

Phase 10 commit 67c45e32463287ba13c287a366c2f6f38c6c9203 passed all four jobs in [run 48791109932](https://github.com/brajesh31-dev/GestureCanvas/actions/runs/48791109932). Earlier performance baseline 7344918 passed [run 48785668896](https://github.com/brajesh31-dev/GestureCanvas/actions/runs/48785668896). These are historical check results, not a guarantee of future commits. Re-run on the release candidate.

No real camera, model download, external camera runtime, physical mobile device, screen reader or other browser engine was used. Do not claim full accessibility conformance, measured camera accuracy or real-time performance from this suite.
