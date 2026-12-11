# Configuration

Run `python -m gesturecanvas --help` to inspect the CLI. Configuration is passed explicitly; no environment secrets are needed.

| Option | Default | Meaning |
|---|---|---|
| --camera | Required | Nonnegative local device index |
| --model | models/hand_landmarker.task | Local task model path |
| --width / --height | 1280 / 720 | Requested positive frame dimensions |
| --fps | 30 | Requested positive capture FPS |
| --hands | 2 | One or two visible hands |
| --confidence | 0.5 | Detection, presence and tracking thresholds, 0 to 1 |
| --smoothing | 0.55 | EMA coefficient, greater than 0 and at most 1 |
| --gesture-debounce-ms | 90 | Nonnegative activation duration |
| --pinch-enter / --pinch-exit | 0.28 / 0.40 | Positive finite normalized distance thresholds; enter below exit |
| --export-dir | exports | Explicit PNG destination directory |
| --no-mirror | Off | Disable the default horizontal mirror |

Capture settings are requests rather than promises from the camera driver. Use actual frame dimensions for geometry. Higher smoothing reduces delay but can expose noise. Confidence is not gesture accuracy. See [TRACKING_ENGINE.md](TRACKING_ENGINE.md).

Internal defaults: association distance 0.22 aspect-corrected normalized units; track expiry 250 ms; gesture frame gap 200 ms; straightness threshold 155 degrees; 200 strokes and 2048 points per stroke; brush size 1–64 relative to 720p.

Browser defaults are independent: 960×600 artwork, 8-pixel teal brush, pointer mode, camera off, one optional camera hand, 90 ms pinch debounce and 200 ms stall disarm. Browser controls change the brush and mode for the current session only. There is no configuration persistence or remote account. See [WEB_STUDIO.md](WEB_STUDIO.md).
