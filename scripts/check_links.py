"""Check repository-relative Markdown targets; no external network requests."""
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]\n]*\]\(([^\s)]+)\)")
FENCE = re.compile(r"^\s*(?:```|~~~)")
EXCLUDED = {".git", ".venv", "venv", "node_modules", "vendor", "models", "exports"}


def main():
    failures, checked = [], 0
    for file in sorted(ROOT.rglob("*.md")):
        if EXCLUDED.intersection(file.relative_to(ROOT).parts):
            continue
        fenced = False
        for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
            if FENCE.match(line):
                fenced = not fenced
                continue
            if fenced:
                continue
            for link in LINK.findall(line):
                parts = urlsplit(link)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                target = (file.parent / unquote(parts.path)).resolve()
                checked += 1
                if not target.is_relative_to(ROOT) or not target.exists():
                    failures.append(f"{file.relative_to(ROOT)}:{number}: {link}")
    if failures:
        raise SystemExit("\n".join(failures))
    print(f"PASS {checked} repository-relative Markdown links and assets (paths only)")


if __name__ == "__main__":
    main()
