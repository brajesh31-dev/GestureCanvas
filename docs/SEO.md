# SEO and repository metadata

Proposed About description (exact):

> Camera-free browser drawing studio with pointer, touch, keyboard, simulated pinch, undo/redo, and transparent PNG export.

Proposed repository topics (lowercase, each under 50 characters):

- `drawing-app`
- `canvas`
- `html5-canvas`
- `javascript`
- `creative-coding`
- `interactive-art`
- `digital-art`
- `gesture-simulation`
- `pointer-events`
- `touch-input`
- `keyboard-accessibility`
- `png-export`
- `local-first`
- `privacy-friendly`
- `github-pages`
- `responsive-design`

Planned homepage: https://brajesh31-dev.github.io/GestureCanvas/

Set the homepage only after successful deployment and browser verification. The About description and topics describe the static camera-free demo, not verified live tracking. The repository also contains an experimental local desktop and browser camera adapter, but the public demo deliberately excludes it.

The public page template in pages/index.html includes a descriptive title, description, author, canonical URL, Open Graph and Twitter text metadata, robots directive and relative original SVG favicon. The sitemap uses the exact project subpath. pages/robots.txt is provided as a project artifact; crawlers normally consult the host-root robots.txt, which a project Pages site does not control. Do not represent this file as authoritative for the entire github.io host. Search engine discovery, indexing, rankings and social card rendering are not guaranteed.

Repository metadata and Pages settings require administrative access. Update the About panel on the repository home page and use GitHub Actions as the Pages source when authorized. Do not change repository visibility or licensing. See [release process](RELEASE_PROCESS.md).
