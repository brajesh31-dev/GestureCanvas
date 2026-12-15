# GitHub Pages deployment

Status: the camera-free demo is live. [Deployment 48823191815](https://github.com/brajesh31-dev/GestureCanvas/actions/runs/48823191815) passed build, deploy and live verification on `d1e0c05402f8876612d460fa89804f87804374d9`. A source-only maintenance pass does not replace that verified deployment. Preserve the existing live deployment.

## Artifact scope

The build command `python scripts/build_pages.py /path/to/fresh/output` constructs exactly eight files:

- index.html (camera-free public template with SEO metadata)
- studio.css (shared local styles)
- studio.js (shared drawing logic with camera import, camera controller and permission lifecycle removed)
- assets/logo.svg (original self-contained mark)
- robots.txt (project artifact, not host-root crawler policy)
- sitemap.xml (canonical project URL)
- build-info.json (exact source commit and camera-free scope)
- LICENSE (scoped MIT notice copied from [pages/LICENSE](../pages/LICENSE))

The output directory must not exist. The builder explicitly copies only permitted files and rejects changes to the local JavaScript exclusion boundary. It does not copy the repository root, docs, Python files, archives, recordings, vendor directory, models, credentials or test scripts. It does not fetch camera runtime or model files.

The public template uses relative CSS, JavaScript and logo paths at the exact project subpath /GestureCanvas/. No camera controls or executable camera adapter are shipped. Its content security policy denies external connections, media and workers. It supports pointer, touch, keyboard, simulated pinch, history and artwork-only PNG export.

## Administrative setup (Lord or repository administrator)

1. Open https://github.com/brajesh31-dev/GestureCanvas/settings/pages.
2. Under Build and deployment, select **GitHub Actions** as Source; do not choose Deploy from a branch. Keep the repository's existing public visibility and no custom domain.
3. In Settings > Environments, use the github-pages environment; restrict deployment to main, with required reviewer approval if appropriate. Ensure GitHub Actions permits the official actions referenced in pages.yml. Do not grant broad write permissions to all workflows.
4. In Actions, open **Publish camera-free Pages** (pages.yml), select main and Run workflow after CI, CodeQL, dependency audit and secret scan all succeed on the exact current main SHA. The workflow rejects missing, failed or unfinished required push runs. The build tests the staged artifact before uploading it; the deploy job has pages:write and id-token:write only; the verification job checks the live exact SHA.
5. Approve the github-pages environment if configured. Inspect the complete workflow result, including the verify job. Planned URL: https://brajesh31-dev.github.io/GestureCanvas/. The URL passed live verification on the deployed SHA above. Update the repository homepage when authorized; do not claim a later SHA is deployed without a successful rerun.

Official GitHub documentation: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## Browser verification

```sh
python -m pip install 'playwright>=1.65.3,<2'
python -m playwright install chromium
python scripts/check_pages.py
python scripts/check_pages.py --live --expected-sha FULL_DEPLOYED_COMMIT_SHA
```

The first check builds and serves an isolated artifact under /GestureCanvas/ on loopback. The second checks the fixed production URL and requires the deployed SHA to match the checked-out commit. Both compare all eight served files byte-for-byte with a fresh local build from that commit, including the scoped license notice, and exercise and desktop/mobile Chromium, pointer, emulated touch, keyboard, simulated pinch, undo/redo, cancelling clear with Escape and returned focus, clear, transparent PNG header/dimensions, asset loading, no horizontal overflow, no unexpected outbound requests, zero camera calls, and no camera controls. Camera access is replaced with rejecting mocks, and no runtime/model is downloaded. Local staging success is not proof of a live deployment. If the deployed SHA is stale, allow Pages propagation and rerun verification; do not change the homepage or claim success prematurely.

No release is created by this workflow. See [release process](RELEASE_PROCESS.md), [SEO](SEO.md), [workflow security](WORKFLOWS.md) and [dependency review](DEPENDENCY_REVIEW.md).
