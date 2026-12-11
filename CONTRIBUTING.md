# Contributing

GestureCanvas is maintained by Brajesh Kumar. Work on a focused change, document the reason, and preserve existing attribution. Do not submit archive-derived code, model binaries, runtime bundles, camera recordings, private data or assets unless their redistribution rights are established and documented. The absence of a repository license is not permission to relicense existing work; resolve contribution terms with the maintainer before submitting reusable code.

Use Python 3.11 or 3.12 for the dependency-free checks and separate environments for desktop, headless raster and browser testing. See [installation](docs/INSTALLATION.md) and [testing](docs/TESTING.md). Do not enable a real camera in CI or fetch a MediaPipe camera runtime/model. Add deterministic fixtures for regressions. Keep artwork export isolated from camera pixels, and keep the browser's default interaction camera-free.

Prefer small commits, clear names, keyboard-accessible controls and explicit resource cleanup. Before requesting review, compile Python, run unit tests, raster tests, the benchmark, Chromium checks and documentation link checks where configured. Report commands, versions, exact commit, and skipped or unverified cases.

For security concerns follow [SECURITY.md](SECURITY.md). For release gates see [release process](docs/RELEASE_PROCESS.md).
