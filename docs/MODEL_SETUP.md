# Model setup

GestureCanvas does not download models at import or startup. Obtain the Hand Landmarker task model from the official MediaPipe documentation (https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker/python), review the model's applicable terms, and save it locally as models/hand_landmarker.task. Model binaries are ignored by Git and are not redistributed here.

Inspect the source and install requirements in an isolated Python environment. The model is supplied explicitly by path when constructing TrackingConfig. A missing model raises FileNotFoundError before any inference or camera access.

VIDEO mode requires strictly increasing millisecond timestamps; FrameClock derives them from a monotonic clock. Camera frames are processed locally, never automatically recorded or transmitted. A user must intentionally launch the desktop application to access a camera.

Actual model inference and physical webcam compatibility require separate hardware validation. Mock tests establish the adapter contract, not recognition accuracy.
