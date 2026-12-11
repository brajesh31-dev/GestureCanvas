"""Check CodeQL's locally generated SARIF results, not historical dashboard alerts."""
import json
import sys
from pathlib import Path


def main():
    directory = Path(sys.argv[1])
    reports = sorted(directory.rglob("*.sarif"))
    if not reports:
        raise SystemExit("No CodeQL SARIF reports found")
    count = 0
    runs = 0
    for report in reports:
        data = json.loads(report.read_text(encoding="utf-8"))
        for run in data["runs"]:
            runs += 1
            for result in run.get("results", []):
                if result.get("kind") in ("pass", "notApplicable"):
                    continue
                count += 1
                location = result.get("locations", [{}])[0].get("physicalLocation", {})
                path = location.get("artifactLocation", {}).get("uri", "?")
                line = location.get("region", {}).get("startLine", "?")
                print(f"CodeQL finding: {result.get('ruleId', '?')} {path}:{line}")
    if not runs:
        raise SystemExit("No CodeQL analysis runs found in SARIF")
    print(f"CodeQL local SARIF: {len(reports)} reports, {runs} runs, {count} findings")
    if count:
        raise SystemExit("Review CodeQL findings before proceeding")


if __name__ == "__main__":
    main()
