# Desktop dashboard

The desktop studio renders a 1120×720 dashboard in an OpenCV window. The source camera image is letterboxed without altering its aspect ratio. A sidebar displays visible hand count, temporary track IDs, stable gestures, drawing state, brush size and history counts. A header displays rolling observed FPS and mean processing latency.

Mouse controls and keyboard shortcuts use a shared action controller. The color palette, drawing mode, eraser, brush size, undo/redo, view mode, landmark visibility, export, tracking reset and exit have clickable controls. Mouse clicks are separate from hand gestures; no gesture can activate a destructive toolbar action.

Press V or Camera / art to switch from camera background to a plain artwork background. This does not stop camera capture: local inference continues. L toggles landmark overlay in either view. Q or Escape exits, releasing the camera. Drawing is disabled by default. Press D, release all pinches, then pinch to begin.

Clear requires explicit confirmation: click Clear then Confirm clear, or press C followed by Enter. Repeated C presses alone do not confirm. Another toolbar or recognized keyboard action cancels the confirmation. Clearing permanently removes strokes and history. Export produces only the transparent artwork layer, without camera pixels or interface elements.

## Verification

Pure tests cover controls and layout; the headless raster job renders a synthetic dashboard image. They do not establish physical webcam accuracy, OS window scaling, mouse coordinate behavior across HighGUI backends, screen-reader compatibility or live latency. The dashboard is a fixed logical layout, not a responsive native widget toolkit. On smaller displays use window resizing; verify pointer accuracy on the installed backend before relying on the toolbar.
