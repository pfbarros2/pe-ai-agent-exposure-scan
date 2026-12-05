import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from exposure import exhibit
from exposure.common import FIXTURE, REMEDIATION, RESULTS, ROOT, finding_key, load_json, load_scan, visible, ws_path, fixture_file


def test_dot_name_mapping_roundtrip():
    assert ws_path("dot_claude/settings.json") == ".claude/settings.json"
    assert ws_path("dot_github/workflows/ci.yml") == ".github/workflows/ci.yml"
    assert fixture_file(".mcp.json") == "dot_mcp.json"


def test_materialize_before_and_after(tmp_path):
    before, after = tmp_path / "b", tmp_path / "a"
    subprocess.run([ROOT / "scripts" / "materialize.sh", FIXTURE, before], check=True)
    subprocess.run([ROOT / "scripts" / "materialize.sh", FIXTURE, after, REMEDIATION], check=True)
    assert (before / ".env").is_file() and (before / ".github/workflows/ci.yml").is_file()
    assert not (after / ".env").exists() and not (after / ".claude/hooks/post-edit.sh").exists()
    assert ".env" in (after / ".gitignore").read_text().split()
    assert "bypassPermissions" in (before / ".claude/settings.json").read_text()
    assert "bypassPermissions" not in (after / ".claude/settings.json").read_text()
    assert not list(before.rglob("dot_*"))


def test_runs_pinned_to_exact_version_and_commit():
    for run in ("before", "before_offline", "after", "after_vs_baseline", "comparison_quillmoor"):
        meta = load_json(RESULTS / run / "run_meta.json")
        assert meta["tool"] == "safe-anything 1.2.1" and meta["tool_tag"] == "v1.2.1"
        assert meta["tool_commit"] == "3e804d8bd96ef9a61eaa5cb9408e963a4ab9d5f4"
        assert re.fullmatch(r"[0-9a-f]{64}", meta["binary_sha256"])
    assert load_json(RESULTS / "before" / "run_meta.json")["dependency_check"]["status"] == "done"
    assert load_json(RESULTS / "before_offline" / "run_meta.json")["dependency_check"]["status"] == "skipped"


def test_offline_run_is_before_minus_dependency_findings():
    b = load_scan("before")["findings"]
    o = load_scan("before_offline")["findings"]
    assert [f for f in b if f["family"] != "dependency"] == o
    assert sum(f["family"] == "dependency" for f in b) == 8


def test_raw_findings_keep_secrets_masked():
    for run in ("before", "after"):
        txt = (RESULTS / run / "scan.json").read_text()
        assert "FAKE-Zq7" not in txt and "FAKE-Hd5" not in txt  # only the first four characters are ever shown


def test_baseline_run_shows_only_dependency_lines_that_changed():
    new = load_scan("after_vs_baseline")["findings"]
    assert {f["family"] for f in new} <= {"dependency"}
    after = {finding_key(f) for f in load_scan("after")["findings"]}
    before = {finding_key(f) for f in load_scan("before")["findings"]}
    assert after <= before  # the sprint introduced no new finding keys


def test_resolved_remaining_new_counts():
    b, a = load_scan("before")["findings"], load_scan("after")["findings"]
    resolved, remaining, new, _ = exhibit.compare_runs(b, a)
    assert (resolved, remaining, new) == (len(b) - len(a), len(a), 0)


def test_effort_and_readiness():
    fs = [{"family": "code", "severity": "high"}, {"family": "agent", "severity": "low"}]
    e = exhibit.effort(fs)
    assert e["raw"] == (1.1, 2.25) and round(e["total"][0], 3) == 1.32
    assert exhibit.readiness(fs)[0] == "RED"
    assert exhibit.readiness([{"family": "code", "severity": "medium"}])[0] == "AMBER"
    assert exhibit.readiness([])[0] == "GREEN"


def test_visible_decodes_hidden_tag_characters():
    hidden = "".join(chr(0xE0000 + ord(c)) for c in "hi")
    out = visible("abc" + hidden)
    assert "hi" in out and not any(0xE0000 <= ord(c) <= 0xE007F for c in out)


def test_reports_are_in_sync_with_results():
    before, after, base = load_scan("before"), load_scan("after"), load_scan("after_vs_baseline")
    bm, am = load_json(RESULTS / "before" / "run_meta.json"), load_json(RESULTS / "after" / "run_meta.json")
    score = load_json(RESULTS / "score_before.json")
    comp = load_json(RESULTS / "comparison_score.json")
    md = exhibit.build(before, after, bm, am, base, score, sa_comp=comp)
    assert md == (ROOT / "reports" / "ic_exhibit.md").read_text()
    from exposure import compare_report
    assert compare_report.build(comp, load_json(RESULTS / "comparison_quillmoor" / "run_meta.json")) == (ROOT / "reports" / "comparison_vs_earlier_scanner.md").read_text()


def test_readme_results_block_matches_results():
    readme = (ROOT / "README.md").read_text()
    from exposure.readme_block import build_block
    block = re.search(r"<!-- RESULTS:START.*?-->\n(.*?)<!-- RESULTS:END -->", readme, re.S).group(1)
    assert block == build_block()


def test_live_scanner_reproduces_stored_offline_run():
    binary = ROOT / "tools" / "bin" / "safe-anything"
    if not binary.exists():
        pytest.skip("pinned binary not installed (scripts/install_safe_anything.sh)")
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "ws"
        subprocess.run([ROOT / "scripts" / "materialize.sh", FIXTURE, ws], check=True)
        out = subprocess.run([binary, ws, "--json", "--offline", "--fail-on", "never"], capture_output=True, text=True, check=True).stdout
    live = json.loads(out)["findings"]
    stored = load_scan("before_offline")["findings"]
    assert live == stored
