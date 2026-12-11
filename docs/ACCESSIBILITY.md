# Accessibility and regression testing

## Browser interaction
The web studio uses semantic buttons, labels, a focusable drawing canvas, a skip link and native range and file inputs. The palette exposes named choices and pressed states; its selected mark is distinct from the keyboard focus ring. Buttons have a minimum 44 CSS-pixel height, and palette buttons have a 44-pixel width. The canvas remains usable by keyboard in Pointer mode: arrow keys move the cursor, Shift accelerates movement, Space toggles drawing, and Escape ends drawing. Leaving the canvas ends keyboard drawing.

Undo and redo transfer focus to the corresponding available action when the current button becomes disabled. Clear requires confirmation; focus initially goes to Cancel and returns to Clear after confirmation or cancellation. Escape cancels the prompt. A polite status region announces key actions; stroke count and brush size are visual indicators rather than duplicate live announcements. Reduced-motion preferences disable transitions and animation.

## Verification
Run the existing Chromium test command, `python scripts/check_web.py`, after installing the documented Playwright test dependency. The regression suite checks desktop (1440×900) and mobile (390×844) viewports with touch enabled and reduced motion emulated. It exercises mouse drawing, CDP touch gestures, keyboard drawing and tab focus order, visible focus styling, status DOM content, history, clear confirmation and RGBA PNG export. External network requests are blocked by the test; runtime/model requests and real camera calls are forbidden.

The camera adapter is tested with an injected fake runtime, fake media devices, fake video, mock tracks and a deterministic animation-frame scheduler. Cases cover no implicit access, invalid model, successful startup and stop, pinch debounce, stalled frames, permission denial, stop during pending permission or detector creation, device disconnection, inference failure and playback rejection. No actual camera, model file or external MediaPipe runtime is used by these tests.

## Limits
Automated Chromium checks do not certify WCAG conformance, screen-reader speech, native OpenCV accessibility, mobile hardware or other browser engines. Native desktop control and headless raster tests remain separate. Real MediaPipe inference, camera accuracy, physical touch hardware and OS window behavior are unverified. The artwork-only public web scope and attribution remain unchanged. Do not publish the original unlicensed archive or bundle the optional local runtime and model.
