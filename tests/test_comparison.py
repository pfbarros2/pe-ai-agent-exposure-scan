import json
from exposure import compare
from exposure.common import RESULTS, ROOT, load_json, load_scan


def test_quillmoor_manifest_anchors_resolve():
    m = load_json(compare.COMP / "quillmoor_ground_truth.json")
    for p in m["planted"]:
        assert compare._lines(compare.COMP / "quillmoor-ledger", p["file"], p["anchors"]), p["id"]
    for d in m["decoys"]:
        assert compare._lines(compare.COMP / "quillmoor-ledger", d["file"], d["anchors"]), d["id"]


def test_every_category_has_a_rule_mapping():
    m = load_json(compare.COMP / "quillmoor_ground_truth.json")
    assert {p["category"] for p in m["planted"]} <= set(compare.CATEGORY_RULES)


def test_stored_comparison_matches_recomputation():
    s = compare.score_safe_anything(load_scan("comparison_quillmoor") if False else json.loads((RESULTS / "comparison_quillmoor" / "scan.json").read_text()))
    assert s == load_json(RESULTS / "comparison_score.json")
    assert s["planted"] == 30 and s["decoys"] == 15


def test_ocr_numbers_are_copied_from_recorded_runs():
    runs = load_json(ROOT / "comparison" / "open_code_review_recorded_runs.json")["runs"]
    assert [r["detected"] for r in runs] == [29, 29, 28]
    assert all(r["planted"] == 30 for r in runs)
