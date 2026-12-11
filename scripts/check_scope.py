"""Check tracked names only; this is not a content/provenance scanner."""
import subprocess
from pathlib import PurePosixPath

FORBIDDEN_SUFFIXES = {".zip", ".tar", ".gz", ".7z", ".rar", ".task", ".tflite", ".wasm", ".onnx", ".mp4", ".avi"}
FORBIDDEN_ROOTS = {"models", "exports", "recordings", "node_modules", ".venv"}


def main():
    entries = subprocess.check_output(["git", "ls-files", "-z"]).decode("utf-8").split("\0")
    paths = [PurePosixPath(p) for p in entries if p]
    violations = [str(p) for p in paths if p.suffix.lower() in FORBIDDEN_SUFFIXES
                  or p.parts[0] in FORBIDDEN_ROOTS or p.parts[:2] == ("web", "vendor")]
    if violations:
        raise SystemExit("Excluded tracked paths:\n" + "\n".join(violations))
    print(f"PASS publishable-scope path guard ({len(paths)} tracked files)")


if __name__ == "__main__":
    main()
