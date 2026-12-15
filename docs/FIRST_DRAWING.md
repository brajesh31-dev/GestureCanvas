# Make and export a drawing without a camera

This walkthrough uses the [public camera-free studio](https://brajesh31-dev.github.io/GestureCanvas/). You do not need Python, a camera, account, model, or permission prompt to follow it. The studio draws into a transparent canvas. The checkerboard is a visual guide; it is not part of the exported picture.

## Draw the same simple mark three ways

Start with an empty canvas. Choose a color with a text label and leave the brush near its default size. Make two short strokes with a little space between them. Use a plain test mark rather than personal artwork when reporting an issue.

| Input | Make the mark | End the stroke |
| --- | --- | --- |
| Pointer or touch | Keep **Pointer** selected. Press or touch the canvas, then move over the drawing surface. | Release inside or outside the drawing surface; the next stroke should start separately. |
| Keyboard | Tab to **Drawing canvas**. Press Space to start, use the arrow keys to move, and press Space again to finish. | Escape also ends an active stroke. The next move by itself should not draw. |
| Simulated pinch | Choose **Simulation**, turn on **Simulate pinch**, and move the pointer over the canvas. | Turn off **Simulate pinch** before repositioning. This tests the drawing interaction, not hand recognition. |

Try Undo and Redo after the second stroke. Undo should remove that stroke, leaving the first. Redo should restore it. Start a new stroke after Undo to see why an old redo entry is no longer available. The eraser changes artwork alpha; it is not a white brush. Use it on part of a colored stroke and look for the checkerboard behind the erased portion.

## Clear safely, then export the mark

1. Select **Clear** and verify that confirmation appears. Escape or **Cancel** keeps the artwork and returns focus to Clear. Confirm only if you intend to discard the drawing and its history.
2. Select **Export PNG** and open the downloaded file locally. Compare the stroke shape with the canvas. The 960×600 image contains artwork and transparency, not the controls, checkerboard, or a camera image.
3. Save any work you need before refreshing or closing the tab. The drawing and undo history are session-local rather than a file-backed document.

```mermaid
flowchart LR
  Select["Choose pointer, keyboard or simulation"] --> Stroke["Draw into transparent artwork"]
  Stroke --> History["Undo, redo or erase"]
  History --> Export["Export artwork-only PNG"]
  History --> Clear{"Clear confirmed?"}
  Clear -->|No or Escape| History
  Clear -->|Yes| Empty["Reset artwork and history"]
```

## If you see a permission prompt

The public Pages artifact does not include camera controls or camera code. You should not be asked for camera access while drawing there. Check the hostname and project path before proceeding, and do not grant permission just to troubleshoot the public studio.

The **optional local browser** workspace is different. Its camera adapter requires a deliberately chosen local model and a separate Start camera action. Use the [verification suite](TESTING.md#browser-tests) or [privacy guide](PRIVACY.md) to understand permission and cleanup without running an actual camera. Simulated pinch does not validate the accuracy or hardware compatibility of the optional adapter.

## Write a useful camera-free report

Include the URL or commit, input mode, browser version and viewport, the exact action, expected versus observed result, and the status text if it changed. For a navigation issue record where keyboard focus went. For an export issue use a newly drawn test mark rather than private imagery, and say whether the failure was with downloading, PNG size, transparency or the content itself. More examples live in [troubleshooting](TROUBLESHOOTING.md) and [accessibility](ACCESSIBILITY.md).
