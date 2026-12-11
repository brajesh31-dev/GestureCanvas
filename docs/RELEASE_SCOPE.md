# Release scope and redistribution gate

The already deployed camera-free Pages site is the approved demonstration boundary. Preserve it. This document does not itself grant a license, authorize distribution of the supplied archive, or certify rights beyond the cleared demo.

## Allowlisted public demo

The existing builder stages precisely these eight paths:

| Output | Origin |
|---|---|
| index.html | pages/index.html (camera-free template) |
| studio.css | web/studio.css |
| studio.js | web/studio.js transformed to remove the camera import and lifecycle |
| assets/logo.svg | assets/branding/logo.svg (original mark) |
| robots.txt | pages/robots.txt |
| sitemap.xml | pages/sitemap.xml |
| build-info.json | Generated exact source SHA and camera-free scope |
| LICENSE | pages/LICENSE (scoped MIT license notice) |

The artifact has no camera adapter, model, vendor runtime, Python files, test scripts or archive. The original vector logo is documented in [branding](BRANDING.md). A new release attachment has not been generated. The existing Pages demo may remain live, but a new distribution requires its own authorization and rights review.

## Mandatory exclusions

- Both supplied ZIP archives (finger.zip and finger(1).zip), including the original hand-tracking.py, original .gitignore and requirements.txt from the unlicensed archive. The separately authored repository .gitignore and requirements.txt are not the supplied files. The source review records observations, not a redistribution grant.
- Any externally obtained camera runtime, model file, third-party assets, sample recordings, personal data or uncleared material. Examples: web/vendor/, models/, *.task, *.wasm, recordings/, exports/. The current tracked-file inventory contains no such files.
- For this demo-only release, also exclude gesturecanvas/ (all Python desktop modules), requirements.txt, web/camera.js, web/index.html (local optional-camera template), the untransformed web/studio.js, tests/, scripts/, .github/, source-review and other engineering docs, repository metadata and unused branding assets. These are outside the eight-file artifact even when independently implemented; exclusion is a scope decision, not a claim they are copied from the archive.

## GitHub automatic source archives — not cleared for this release

GitHub generates source ZIP and tar.gz archives for a tagged release. The full main tree has no demo-only export policy and includes the out-of-scope files listed above. The absence of the supplied archives in Git does not make the full tree an approved demo-only distribution. The [scoped MIT grant](../pages/LICENSE) covers only the cleared camera-free artifact. Redistribution rights for non-demo material have not been independently established. Treat automatic archives on the proposed main SHA as **not cleared for publication**. Do not tag or publish a GitHub release on that SHA, and do not rely on attaching an allowlisted bundle to prevent automatic source archives.

A future option, only after explicit approval and rights confirmation, is a separately reviewed distribution tree containing exclusively cleared demo materials (and any required notices), verified to produce only those files in GitHub's automatic source archives. Alternatively keep the existing Pages demonstration without a GitHub release. Do not rewrite history, remove the live demo, or create a tag or distribution branch in this phase.

Reference: https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases

## Verification boundary

The path guard and secret scan provide technical evidence, not a copyright clearance audit. The native dashboard alert status was reported by the repository administrator; the chat connector cannot independently enumerate those native alerts. Full desktop runtime dependency resolution, camera hardware, real inference, operating system GUI behavior, physical mobile devices and assistive technology remain unverified. See [release process](RELEASE_PROCESS.md) and [draft notes](RELEASE_NOTES.md).
