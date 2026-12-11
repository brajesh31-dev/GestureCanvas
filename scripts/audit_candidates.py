"""Select current compatible direct dependency versions using metadata only.

No package artifacts, models or camera runtimes are downloaded by this script.
This is not a transitive dependency resolver or lockfile generator.
"""
import json
import sys
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

from packaging.requirements import Requirement
from packaging.version import Version, InvalidVersion

ROOT = Path(__file__).resolve().parents[1]


def main():
    for line in (ROOT / "requirements.txt").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        requirement = Requirement(line)
        if requirement.url or requirement.extras or requirement.marker:
            raise ValueError("Expected a simple unconditional package requirement")
        url = "https://pypi.org/pypi/" + quote(requirement.name, safe="") + "/json"
        with urlopen(Request(url, headers={"Accept": "application/json"}), timeout=30) as response:
            releases = json.load(response)["releases"]
        candidates = []
        for raw, artifacts in releases.items():
            try:
                version = Version(raw)
            except InvalidVersion:
                continue
            if version.is_prerelease or version.is_devrelease or not requirement.specifier.contains(version):
                continue
            if any(not artifact.get("yanked", False) for artifact in artifacts):
                candidates.append(version)
        if not candidates:
            raise RuntimeError("No compatible published candidate for " + requirement.name)
        print(f"{requirement.name}=={max(candidates)}")


if __name__ == "__main__":
    main()
