# Virtual drawing studio

Run the desktop application after installing the dependencies and obtaining the local MediaPipe model:

```sh
python -m gesturecanvas --camera 0 --model models/hand_landmarker.task
```

Drawing starts disabled. Press D, release all pinches, then hold a debounced pinch and move your index fingertip. Release to end the stroke. If both hands pinch simultaneously, the lower temporary tracking ID starts the stroke; the active hand retains ownership until release or interruption. Tracking loss, out-of-bounds cursor, tool changes and history commands interrupt drawing. Release before starting again.

| Key | Action |
|---|---|
| D | Toggle drawing |
| 1–7 | White, black, teal, blue, rose, yellow, purple |
| E | Toggle eraser |
| + / = / - | Adjust brush size (1–64 pixels relative to 720p) |
| Z / Y | Undo / redo completed stroke |
| C then Enter | Confirm permanent clear of artwork and history |
| S | Save transparent PNG in exports/ (or --export-dir) |
| R | Reset hand tracking |
| Q / Escape | Quit |

## Architecture

Canvas stores normalized vector strokes and bounded undo/redo history (200 strokes, 2048 points per stroke). New strokes after undo discard redo history. The eraser uses transparent pixels rather than painting black. The rasterizer composites opaque artwork onto the live preview without darkening unpainted camera pixels. Resizing rerasterizes normalized strokes. Artwork exports exclude all camera pixels, landmarks and interface text. Files are created only on an explicit save command and existing files are never overwritten.

## Limitations

Clear is irreversible. Undo history is session-local. Reaching a stroke limit requires release; reaching the canvas limit requires undo or clear. The renderer appends new segments incrementally and rebuilds after history edits or resizing. See [PERFORMANCE.md](PERFORMANCE.md) for the synthetic benchmark and remaining live performance checks. The graphical dashboard shares the keyboard actions and adds clickable controls; see [DESKTOP_UI.md](DESKTOP_UI.md). No physical camera validation has yet been completed. Synthetic controller tests and headless OpenCV tests are separate from live usability testing.
