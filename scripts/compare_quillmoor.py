#!/usr/bin/env python3
"""Run the pinned safe-anything (offline) on the earlier repo's fictional app and score it on the same planted flaws."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from exposure.common import RESULTS, load_json  # noqa: E402
from exposure.compare import COMP, score_safe_anything  # noqa: E402
from exposure.scan import run_scan  # noqa: E402

out = RESULTS / "comparison_quillmoor"
meta = run_scan(COMP / "quillmoor-ledger", out, ["--offline"], "safe-anything on the earlier repo's fictional app (offline)", sarif=False)
s = score_safe_anything(load_json(out / "scan.json"))
(RESULTS / "comparison_score.json").write_text(json.dumps(s, indent=2) + "\n")
print(f"{s['detected']}/{s['planted']} detected, {s['findings']} findings, decoys flagged {s['decoys_flagged']}, unplanted {len(s['unplanted_findings'])}, {meta['elapsed_seconds']}s")
