#!/usr/bin/env python3
"""Materialise the fixture (before and after remediation), run the pinned safe-anything on each, score against ground truth.

Writes results/<run>/{scan.json,scan.sarif,run_meta.json} and results/score_before.json.
Needs network access for the dependency check (OSV.dev) unless --offline-only is given.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from exposure.common import FIXTURE, REMEDIATION, RESULTS, ROOT, load_scan  # noqa: E402
from exposure.scan import run_scan  # noqa: E402
from exposure.scoring import score  # noqa: E402


def materialize(dst: Path, remediation: bool):
    cmd = [str(ROOT / "scripts" / "materialize.sh"), str(FIXTURE), str(dst)]
    if remediation:
        cmd.append(str(REMEDIATION))
    subprocess.run(cmd, check=True)


def main():
    with tempfile.TemporaryDirectory(prefix="scan-ws-") as tmp:
        tmp = Path(tmp)
        before, after = tmp / "before", tmp / "after"
        materialize(before, False)
        materialize(after, True)
        runs = {}
        runs["before"] = run_scan(before, RESULTS / "before", [], "before remediation (live OSV.dev dependency check)")
        runs["before_offline"] = run_scan(before, RESULTS / "before_offline", ["--offline"], "before remediation, --offline (no dependency check)", sarif=False)
        runs["after"] = run_scan(after, RESULTS / "after", [], "after remediation sprint (live OSV.dev dependency check)")
        # Baseline: record the 'before' findings, then scan the 'after' tree and show only findings NOT in the baseline.
        baseline = RESULTS / "before" / "baseline.json"  # recorded below from the 'before' tree (offline; contains rule, path and a line hash only)
        subprocess.run([str(__import__("exposure.scan", fromlist=["find_binary"]).find_binary()), str(before), "--write-baseline", str(baseline), "--offline"], check=True, capture_output=True)
        runs["after_vs_baseline"] = run_scan(after, RESULTS / "after_vs_baseline", ["--baseline", str(baseline)], "after remediation, hiding findings recorded in the before baseline (shows NEW findings only)", sarif=False)
    (RESULTS / "run_index.json").write_text(json.dumps(runs, indent=2) + "\n")
    # Ground truth line numbers describe the BEFORE tree only, so only that scan is scored.
    s = score(load_scan("before"))
    (RESULTS / "score_before.json").write_text(json.dumps(s, indent=2) + "\n")
    print("before", f"{s['detected']}/{s['planted']} planted detected, {s['findings']} findings, decoys flagged: {s['decoys_flagged']}")


if __name__ == "__main__":
    main()
