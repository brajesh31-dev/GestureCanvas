# Release process

## Pre-release gates

1. Confirm the candidate commit and scope. The new implementation and original cleared documentation/branding are the only intended public materials. Neither supplied archive, unlicensed source, optional runtime/model, recordings nor sensitive data may enter the repository or Pages artifact.
2. Confirm valid licensing for distributable new code and assets. Maintainer attribution remains Brajesh Kumar. The [scoped MIT License](../pages/LICENSE) covers the cleared camera-free demo only; resolve applicable terms for other materials before any broader release. Do not infer permission for the supplied source or external assets.
3. Verify Python unit, headless raster, synthetic benchmark, Chromium desktop/mobile, mock camera lifecycle and internal documentation links on the exact candidate.
4. Run dependency advisory audit, code analysis and secret scanning; review actual findings and native repository alerts where accessible. Resolve confirmed issues and re-run on the final SHA. Review PRs, including dependency updates, before closing or merging. Preserve unmerged unique work.
5. Update the changelog, README, documentation, repository metadata and release notes with verified facts only.

## GitHub Pages

Pages is the intended target for the camera-free static studio. Enable GitHub Actions as Pages source via repository settings when authorized. The manual Pages workflow stages only the explicit static allowlist, excludes camera adapters and vendor/model/archive/test artifacts, gates deployment on successful exact-SHA push checks, and grants deployment permissions only to the deployment job. Follow [Pages deployment](PAGES_DEPLOYMENT.md) for admin steps and live browser verification. Do not claim live availability until the deployed URL is verified. Actual camera inference is not a requirement of the public static demo.

## Publishing

Do not tag the full main tree or create a GitHub release while automatic source archives exceed the cleared demo scope. See [release scope](RELEASE_SCOPE.md) and [draft release notes](RELEASE_NOTES.md). Any future release needs independently cleared distribution rights, explicit authorization, a reviewed demo-only distribution tree and verified automatic archives. The existing Pages demo can remain live. Report actual CI links, scope, licensing, known limitations and deployment URL. No release or tag is authorized during Phase 16 release-candidate preparation. Physical camera checks, other browser engines, real mobile devices, screen readers and native HighGUI scaling are not established by automated mocks. State any remaining scope limitations accurately.
