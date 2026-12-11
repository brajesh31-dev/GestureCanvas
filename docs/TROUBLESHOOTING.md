# Troubleshooting

| Symptom | Check or recovery |
|---|---|
| Missing model | Use camera-free web modes or follow the authorized local model setup guide; the app will not fetch a model |
| Cannot open camera | Check device index and OS permissions only when deliberately performing hardware validation |
| OpenCV window fails | Use the desktop distribution in a clean environment, not the CI headless wheel; check OS display support |
| Import or dependency errors | Verify Python environment, pip check and installed distributions; do not mix headless and GUI OpenCV wheels |
| Browser camera unavailable | Use localhost or HTTPS, select a permitted local model and ensure compatible local runtime files are present; no downloads are automatic |
| Camera stops unexpectedly | Check the displayed error; mode switching, visibility change, disconnection and inference failure intentionally stop capture |
| No ink | Enable desktop drawing, release all pinches and pinch again; browser pointer mode supports drag or keyboard Space and arrows |
| Unexpected stroke | Release pinch and reset tracking; reduce sensitivity or adjust smoothing, then validate under controlled conditions |
| Undo/redo unavailable | Check history and whether a new stroke discarded redo state |
| Canvas full | Undo or explicitly confirm clear; limits are intentional |
| Export fails | Check destination permissions and disk space; existing desktop files are never overwritten |
| CI raster tests skipped | Use the separate headless raster environment; dependency-free skips are expected |
| Browser CI failure | Inspect the first assertion and browser logs, reproduce at both viewports; do not enable a real camera to debug |

See [installation](INSTALLATION.md), [configuration](CONFIGURATION.md), [drawing controls](DRAWING_STUDIO.md), [accessibility](ACCESSIBILITY.md) and [testing](TESTING.md). When reporting a bug include OS, Python/browser version, exact command, commit and sanitized logs. Never attach private frames, credentials or uncleared model binaries.
