# Automated workflows

All workflows use read-only repository permissions by default. CodeQL grants security-events write only to the analysis job for uploading results. Checkout credentials are not persisted. Workflows run on pushes to main, pull requests and manual dispatch; security scans also run weekly. Dependabot configuration proposes updates for declared pip dependencies and GitHub Actions. Review proposals and advisories rather than merging automatically.

| Workflow | Purpose |
|---|---|
| ci.yml | Python 3.11/3.12 unit tests, internal link checks, headless OpenCV raster regression, benchmark and Chromium |
| dependency-audit.yml | Audit selected current direct runtime candidates via metadata; audit resolved test-environment packages |
| codeql.yml | Analyze Python, JavaScript/TypeScript and GitHub Actions |
| secret-scan.yml | Redacted Gitleaks scan of reachable repository history |
| pages.yml | Manual main-only gated deployment of camera-free static artifact and live Chromium verification |

The runtime advisory job selects the latest non-yanked stable version satisfying each declared range from PyPI metadata; it does not install runtime packages or fetch model assets. pip-audit queries advisory data for those exact candidates. This is not a lockfile or a complete audit of the desktop transitive dependency graph, all historical allowed versions, or every platform. Full runtime installation and resolved transitive audit remain separate checks. The test-environment job installs the already-used headless test dependencies in an isolated environment and audits the frozen resolved versions without downloading a camera runtime or model. Advisory service errors or findings fail the audit rather than silently passing. CI browser provisioning downloads its existing test browser tooling, not MediaPipe camera assets.

CodeQL analyzes each language and checks the locally generated SARIF for findings; missing results or reported findings fail the gate. Even a zero-finding current report does not establish that native security dashboards have zero open historical findings. Review code scanning, Dependabot and secret scanning alerts in repository settings/security before release. The chat connector may not expose these admin-only records or settings. Gitleaks scans reachable history, not deleted/unreachable commits or other repositories; output is redacted. Never commit secrets even in tests. Rotate compromised credentials through the provider.

CI also checks tracked paths for excluded archive, model, vendor and recording paths. This name-based guard supplements, rather than replaces, manual provenance and artifact review.

GitHub Pages remains the intended deployment target. The manual Pages workflow is prepared; repository Pages source is an admin setting and live verification remains required. No release workflow is enabled. See [Pages deployment](PAGES_DEPLOYMENT.md). The release checklist is [here](RELEASE_PROCESS.md). See [testing](TESTING.md) and [security policy](../SECURITY.md).
