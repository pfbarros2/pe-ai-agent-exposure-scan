import json
from exposure.common import FIXTURE, ROOT, ws_path
from exposure import scoring


def manifest():
    return json.loads((ROOT / "ground_truth" / "manifest.json").read_text())


def test_ids_unique_and_anchors_resolve():
    m = manifest()
    scoring.resolve(m)
    ids = [i["id"] for i in m["planted"] + m["decoys"]]
    assert len(ids) == len(set(ids))
    for it in m["planted"] + m["decoys"]:
        assert it["lines"], (it["id"], "anchor not found")
        assert (FIXTURE / it["file"]).is_file()


def test_planted_and_decoy_lines_do_not_collide():
    m = manifest()
    scoring.resolve(m)
    w = m["window_lines"]
    for d in m["decoys"]:
        for p in m["planted"]:
            if p["file"] == d["file"]:
                assert not any(abs(a - b) <= w for a in p["lines"] for b in d["lines"]), (p["id"], d["id"])


def test_score_logic_on_synthetic_scan():
    m = manifest()
    scan = {"findings": [
        {"rule": "code.sql-injection", "path": "app/main.py", "line": 22, "severity": "high", "family": "code"},
        {"rule": "code.eval", "path": "app/main.py", "line": 22, "severity": "high", "family": "code"},       # wrong rule for C01
        {"rule": "code.xss-inner-html", "path": "web/static/app.js", "line": 99, "severity": "medium", "family": "code"},  # unplanted
    ]}
    s = scoring.score(scan, m)
    assert s["detected"] == 1 and s["items"][0]["detected"]
    assert s["credited_findings"] == 1 and len(s["unplanted_findings"]) == 2
    assert s["decoys_flagged"] == []


def test_decoy_flagged_when_finding_on_safe_line():
    m = manifest()
    scoring.resolve(m)
    d = m["decoys"][0]
    line = d["lines"][0]
    scan = {"findings": [{"rule": "code.sql-injection", "path": ws_path(d["file"]), "line": line, "severity": "high", "family": "code"}]}
    assert scoring.score(scan, m)["decoys_flagged"] == [d["id"]]
