# Security policy

This is an unreleased development project. No version is currently promised security support. Report suspected vulnerabilities privately using the repository's private vulnerability reporting feature if enabled; otherwise contact the maintainer through a private channel. Do not post exploit details, credentials, camera recordings or sensitive data in public issues.

Include affected commit, environment, reproduction using synthetic data, expected behavior and potential impact. Avoid testing against other people's devices or accounts. Do not send a real model or camera feed to reproduce a report.

Important boundaries include explicit camera opt-in, local processing, prompt cancellation and cleanup, bounded artwork history, artwork-only export, no automatic model download, and the static browser content security policy. A separately supplied camera runtime is trusted executable code and is not part of the published scope.

Before release, review dependency advisories, code scanning, secret detection, workflow permissions and relevant native GitHub alerts. A successful scan does not prove absence of vulnerabilities. See [privacy](docs/PRIVACY.md) and [release process](docs/RELEASE_PROCESS.md).
