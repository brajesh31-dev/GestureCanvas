# Privacy and data handling

GestureCanvas does not implement accounts, analytics, a recording service, a server-side inference endpoint or an automatic artwork upload. The public static browser studio works in camera-free modes. Normal browser drawing keeps strokes in memory until refresh or close; no localStorage persistence is implemented.

| Data | Handling |
|---|---|
| Camera frames | In-memory local desktop or optional browser inference and preview |
| Landmarks and temporary IDs | In-memory geometric calculations; not persistent biometric identifiers |
| Model file | Local file selected by the operator; not bundled or uploaded by application code |
| Browser runtime | Separately installed trusted local executable code |
| Artwork | Bounded session-local vector and raster history |
| Export | Explicit artwork-only transparent PNG; excludes webcam and interface pixels |

Desktop capture starts only from an explicit camera-index launch. Artwork mode hides the camera background but does not stop capture; quit to release it. Browser startup requires a local model selection and Start camera; switch modes, stop, hide or leave the page to stop capture. Camera errors and disconnected tracks trigger cleanup. The browser adapter uses no audio request.

The application has no intentional external requests in camera-free drawing. GitHub Pages and linked external websites have their own hosting/access logs and privacy terms. A separately installed runtime may have behavior outside this project's control; review its source and terms. Avoid using sensitive environments or people in the camera frame without consent. Do not attach private images or camera recordings to public issues.

Automated verification uses mocks and synthetic artwork; no real camera, model or external camera runtime is needed. See [ACCESSIBILITY.md](ACCESSIBILITY.md) and [TESTING.md](TESTING.md).
