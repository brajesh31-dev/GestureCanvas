# GestureCanvas — proposed v0.1.0 camera-free preview

**Draft only. Not a tag, release, downloadable package or license grant.**

Maintained by Brajesh Kumar.

## Scope

The proposed preview is limited to the cleared static GitHub Pages drawing experience: https://brajesh31-dev.github.io/GestureCanvas/. The existing deployment was verified on source commit 0fbada708362f2c078463bdaaa4ac2b14ffcef7b in [Pages run 48806201581](https://github.com/brajesh31-dev/GestureCanvas/actions/runs/48806201581). Its build, deployment and live desktop/mobile Chromium verification passed. This is the previously deployed version, not an assertion about a later main commit.

## Highlights

- Pointer, emulated touch and keyboard drawing on a transparent canvas.
- Simulated pinch mode requiring no camera or model.
- Seven-color palette, brush sizing, transparent eraser, undo/redo and confirmed clearing.
- Explicit 960×600 RGBA artwork-only PNG export.
- Responsive layout, keyboard focus indicators, accessible control names, status text and reduced-motion support.
- No camera controls, camera adapter, model, runtime, recording or analytics in the public artifact.
- Original vector favicon, project-subpath assets and descriptive metadata.

## Evidence and limits

Live Chromium checks at 1440×900 and 390×844 verified drawing modes, history, PNG export, correct deployed commit, no camera API calls and no unexpected outbound page requests. Automated touch emulation is not physical mobile hardware verification. No actual camera inference, camera accuracy, desktop runtime, screen-reader behavior, other browser engines or full accessibility conformance is claimed.

## Distribution

The cleared camera-free artifact carries the [scoped MIT License](../pages/LICENSE), copyright (c) 2026 Brajesh Kumar. Neither supplied archive nor its unlicensed original source, runtime/model assets, recordings or uncleared material may be distributed. The proposed preview is not a desktop release or a repository-wide license grant. Do not create a GitHub release on a full-repository commit: automatic source ZIP/tar archives would contain out-of-scope source and documentation, and their rights have not been cleared for this distribution. See [release scope](RELEASE_SCOPE.md). No downloadable attachment has been created or published.

Before any future publication, record the exact final candidate SHA, all required checks and live Pages verification for that SHA; resolve distribution rights and obtain explicit publication authorization. A candidate with passing code checks is not automatically approved for release.

## Final preparation update

The checkout v7 workflow-only upgrade was merged after all four PR checks passed. Current runtime requirements remain unchanged; MediaPipe and OpenCV migration proposals are deferred and the incompatible NumPy minimum proposal remains closed. See [dependency review](DEPENDENCY_REVIEW.md). No desktop or camera functionality is added to the proposed release. The repository homepage now points to the existing verified demo. Exact final main source checks and Pages deployment evidence must be recorded externally before publication; the source archive gate remains unresolved.
