# Gesture recognition

The new heuristic engine operates on each visible temporary hand track. It uses aspect-corrected finger joint straightness and the normalized thumb-index tip distance. No trained gesture classifier or biometric identity is involved.

| Gesture | Rule |
|---|---|
| Pinch | Thumb-index normalized distance enters at 0.28 and stays active until it exceeds 0.40 |
| Open palm | All five digit straightness estimates are true |
| Fist | Four non-thumb digits are bent; thumb unrestricted |
| Point | Index straight, other three non-thumb digits bent |
| Victory | Index and middle straight, ring and little bent |
| Unknown | Invalid distance or indeterminate digit pattern outside pinch |
| Other | Remaining determinate patterns |

Pinch takes precedence. Default debounce is 90 ms for gesture activation. Drawing authorization requires both raw and stable pinch; release, invalid observations, absent tracks, or gaps exceeding 200 ms immediately cancel it. Returning hands must requalify. Cursor position is the smoothed index fingertip.

The desktop preview displays raw and stable gesture labels. The drawing state is consumed by the drawing controller when drawing mode is enabled; see DRAWING_STUDIO.md. Gesture recognition is an approximate geometric heuristic affected by orientation, occlusion, landmark quality and smoothing delay. Synthetic fixtures verify state transitions, not live gesture accuracy.

See TRACKING_ENGINE.md for the underlying tracking assumptions.
