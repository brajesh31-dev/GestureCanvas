# Browser studio

Run `python -m http.server 8000` from the repository root and visit http://localhost:8000/web/. Pointer, keyboard and simulated pinch modes need no external libraries, model or camera. The canvas is transparent, with a checkerboard background for display only. Export is an artwork-only PNG. Drawing history is bounded to 200 strokes and 2048 points per stroke; no artwork is persisted automatically.

## Optional real camera mode

Install a compatible MediaPipe Tasks Vision browser distribution from the official npm package and consult its documentation at https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker. Keep the matching ESM bundle (vision_bundle.mjs) and wasm directory under web/vendor/. Preserve the runtime license and notices. These files are not distributed by this repository; confirm compatibility with the documented HandLandmarker VIDEO API. Obtain a local hand landmarker .task model under its applicable terms. Select it with the model chooser and deliberately click Start camera. A missing runtime or model prevents camera startup. Use HTTPS or localhost.

The camera mode is a separate one-hand experimental adapter using normalized thumb-index pinch, hysteresis and 90 ms activation debounce. It maps mirrored index coordinates to the artwork surface. Stop camera or switch input mode to release the camera; hiding the page also stops capture. No audio, video upload, analytics or recording is implemented. The locally installed dependency is trusted executable code, so review its origin and licensing before use. The runtime and model are intentionally not bundled in public Pages deployment.

## Accessibility and testing

The pointer-independent keyboard path uses arrow keys and Space with focus on the drawing canvas. Color controls have text accessible names, buttons expose pressed state, status messages are announced, and clearing requires confirmation. Browser automation is configured at desktop and mobile viewport sizes without invoking camera permissions. Real browser MediaPipe inference, hardware access, assistive technology and recognition accuracy still need separate testing.
