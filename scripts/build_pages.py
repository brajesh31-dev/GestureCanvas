"""Build the camera-free Pages artifact from explicit, cleared source files."""
from pathlib import Path
import argparse
import json
import subprocess
import shutil
from check_seo import check

ROOT = Path(__file__).resolve().parents[1]
ALLOWLIST = {
    "index.html", "studio.css", "studio.js", "assets/logo.svg",
    "robots.txt", "sitemap.xml", ".nojekyll", "build-info.json",
}
COPY = {
    "pages/index.html": "index.html",
    "pages/robots.txt": "robots.txt",
    "pages/sitemap.xml": "sitemap.xml",
    "web/studio.css": "studio.css",
    "assets/branding/logo.svg": "assets/logo.svg",
}


def source(path):
    item = ROOT / path
    if item.is_symlink() or not item.is_file() or not item.resolve().is_relative_to(ROOT):
        raise ValueError(f"Invalid source: {path}")
    return item


def public_script():
    code = source("web/studio.js").read_text(encoding="utf-8")
    prefix = 'import { CameraSession } from "./camera.js";\n'
    boundary = "let cameraArmed=false;\nconst session = new CameraSession("
    if not code.startswith(prefix) or code.count(boundary) != 1 or not code.endswith("updateBrush();sync();\n"):
        raise ValueError("Local studio layout changed: review camera exclusion")
    code = code[len(prefix):].split(boundary)[0]
    code = code.replace("cameraArmed=false;", "")
    code = code.replace(',camera:"Camera mode"', "")
    code = code.replace('mode==="camera"?"Release pinch before drawing.":', "")
    code += '''
$("pointer").onclick=()=>setMode("pointer");
$("simulate").onclick=()=>setMode("simulate");
window.addEventListener("pagehide",()=>releaseInput());
document.addEventListener("visibilitychange",()=>{if(document.hidden){releaseInput();cursor(null);}});
updateBrush();sync();
'''
    if "camera" in code.lower() or "getusermedia" in code.lower():
        raise ValueError("Camera code remains in public JavaScript")
    return code


def build(output):
    if output.exists():
        raise ValueError("Output must be a fresh directory")
    output.mkdir(parents=True)
    for original, destination in COPY.items():
        target = output / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source(original), target)
    (output / "studio.js").write_text(public_script(), encoding="utf-8")
    (output / ".nojekyll").touch()
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    (output / "build-info.json").write_text(json.dumps({"commit":sha,"scope":"camera-free"},indent=2)+"\n")
    actual = {p.relative_to(output).as_posix() for p in output.rglob("*") if p.is_file()}
    if actual != ALLOWLIST:
        raise ValueError(f"Artifact differs from allowlist: {actual}")
    check(output)
    print("PASS camera-free Pages artifact: "+", ".join(sorted(actual)))
    return sha


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
