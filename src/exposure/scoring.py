"""Score a scan against the planted-flaw ground truth (deterministic)."""
from __future__ import annotations

from collections import Counter

from .common import FIXTURE, FAMILIES, ROOT, load_json, ws_path

MANIFEST = ROOT / "ground_truth" / "manifest.json"


def _lines_with(fixture_dir, file: str, anchor: str) -> list[int]:
    text = (fixture_dir / file).read_text(encoding="utf-8").splitlines()
    return [i for i, line in enumerate(text, 1) if anchor in line]


def resolve(manifest: dict, fixture_dir=FIXTURE) -> None:
    """Add 'lines' to every planted item and decoy (all fixture lines containing the anchor)."""
    for item in manifest["planted"] + manifest["decoys"]:
        item["lines"] = _lines_with(fixture_dir, item["file"], item["anchor"])


def score(scan: dict, manifest: dict | None = None, fixture_dir=FIXTURE) -> dict:
    manifest = manifest or load_json(MANIFEST)
    resolve(manifest, fixture_dir)
    window = manifest.get("window_lines", 1)
    findings = scan["findings"]
    credited: set[int] = set()
    items = []
    for it in manifest["planted"]:
        path = ws_path(it["file"])
        hits = [
            idx
            for idx, f in enumerate(findings)
            if f["path"] == path and f["rule"] in it["expect_rules"] and any(abs(f["line"] - ln) <= window for ln in it["lines"])
        ]
        credited.update(hits)
        items.append({
            "id": it["id"], "group": it["group"], "description": it["description"], "file": path,
            "expect_rules": it["expect_rules"], "detected": bool(hits),
            "matched": [{"rule": findings[i]["rule"], "line": findings[i]["line"]} for i in hits],
        })
    decoy_hits = []
    for d in manifest["decoys"]:
        path = ws_path(d["file"])
        near = [findings[i] for i in range(len(findings)) if findings[i]["path"] == path and any(abs(findings[i]["line"] - ln) <= window for ln in d["lines"])]
        decoy_hits.append({"id": d["id"], "lure": d["lure"], "flagged": bool(near), "findings": [{"rule": f["rule"], "line": f["line"]} for f in near]})
    unplanted = [findings[i] for i in range(len(findings)) if i not in credited]
    by_group = {}
    for g in FAMILIES:
        gi = [i for i in items if i["group"] == g]
        by_group[g] = {"planted": len(gi), "detected": sum(i["detected"] for i in gi)}
    detected = sum(i["detected"] for i in items)
    return {
        "planted": len(items), "detected": detected, "missed": [i["id"] for i in items if not i["detected"]],
        "recall": round(detected / len(items), 4),
        "findings": len(findings), "credited_findings": len(credited),
        "unplanted_findings": [{"rule": f["rule"], "path": f["path"], "line": f["line"]} for f in unplanted],
        "decoys": len(decoy_hits), "decoys_flagged": [d["id"] for d in decoy_hits if d["flagged"]],
        "by_group": by_group, "items": items, "decoy_results": decoy_hits,
    }
