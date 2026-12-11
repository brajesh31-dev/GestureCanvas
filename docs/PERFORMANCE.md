# Performance engineering

## Desktop drawing
The renderer retains a single BGRA artwork buffer and an optional Boolean compositing mask. During normal drawing it consumes only newly appended points and completed strokes that have not yet been rendered. Undo, redo, clear, canvas replacement and resolution changes invalidate history and trigger a full rebuild. Repeated frames with unchanged artwork reuse the raster and compositing mask. NumPy's masked copy avoids constructing temporary arrays containing every selected RGB pixel. The frame still requires a full masked compositing pass; no claim of constant total frame cost is made.

Vector history remains bounded to 200 strokes and 2048 points per stroke by default. At 1280×720 the retained BGRA buffer and Boolean mask total 4,608,000 bytes (approximately 4.39 MiB), excluding vector objects, camera frames and inference allocations. These are theoretical buffer sizes, not measured total process memory.

## Browser drawing
The existing Canvas 2D implementation already paints newly appended segments directly. Undo, redo and clear replay the bounded history. The camera adapter processes new video frames rather than repeatedly inferring on unchanged video frames.

## Reproduce the benchmark
Install NumPy and OpenCV in an isolated environment, then run:

```sh
python scripts/benchmark_render.py
```

The synthetic fixture draws 80 existing strokes with 80 points each, then adds 100 new segments at 1280×720. It compares incremental rendering to a fresh full-history renderer after every update and asserts pixel equality. The expected operation counts are 100 incremental segments versus 637,050 full-rebuild segments across the 100 updates. Initial cache population is excluded from the incremental count. The benchmark prints median rasterization latency and dependency versions; CI enforces correctness and operation count, not a platform-dependent timing threshold.

Actual camera FPS, GPU performance, live inference latency and overall process memory still require hardware measurements. The benchmark excludes camera acquisition, detection, compositing, GUI drawing and display.
