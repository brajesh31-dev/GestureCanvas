# Installation

## Camera-free browser studio

Clone the repository or obtain the cleared source files. From the repository root, run:

```sh
python -m http.server 8000 --bind 127.0.0.1
```

Visit http://localhost:8000/web/. Pointer, touch, keyboard and simulation are available without Python computer vision dependencies, camera access or MediaPipe assets. Stop the server with Ctrl+C. Use the local address; the server is not intended for public hosting.

## Python desktop environment

Python 3.11 or 3.12 is the tested unit-test target. Create a virtual environment with `python -m venv .venv`. Activate it using your shell's normal activation command (POSIX: `source .venv/bin/activate`; PowerShell: `.venv\Scripts\Activate.ps1`). Run:

```sh
python -m pip install -r requirements.txt
python -m pip check
python -m gesturecanvas --help
```

A compatible desktop OpenCV build and OS display backend are needed for the actual window. Do not install multiple OpenCV distributions into the same environment. The CI raster job uses a separate headless environment, not a desktop installation. Runtime package compatibility and hardware remain subject to platform validation.

Only if you have authorized local model assets and intend to use your camera, follow [MODEL_SETUP.md](MODEL_SETUP.md). The explicit launch command is `python -m gesturecanvas --camera 0 --model models/hand_landmarker.task`. Importing the modules or running help does not open the camera. No automatic model download is implemented. The project does not supply the model or optional browser runtime.

## Tests without camera

See [TESTING.md](TESTING.md) for separate dependency-free, headless and browser environments. No physical camera or model is needed for the automated suite. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common failures.
