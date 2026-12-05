"""Compare safe-anything with the earlier scanner (Open Code Review) on the SAME planted flaws.

The earlier repo (pfbarros2/pe-techdd-code-scan) planted 30 flaws and 15 safe decoys in a fictional Flask + JS app.
Open Code Review's results are copied from that repo (not re-run). safe-anything is run here on the same fixture.

Method (same location rule as the earlier repo, a different and explicit category rule):
- location: finding in the planted issue's file (or a listed related file) within +/-3 lines of an anchor line;
- category: the safe-anything rule id belongs to the planted issue's category (RULE_CATEGORY below);
- decoy: any finding within +/-2 lines of a decoy anchor line.
The earlier repo matched category from the model's free-text comment; here it is a rule-id lookup, so the numbers are
comparable in spirit, not identical in method.
"""
from __future__ import annotations

from .common import ROOT, load_json

COMP = ROOT / "comparison"
LINE_WINDOW = 3
DECOY_WINDOW = 2

CATEGORY_RULES = {
    "sql_injection": ["code.sql-injection"],
    "xss": ["code.xss-inner-html", "code.xss-document-write", "code.xss-dangerously-set-inner-html", "code.xss-v-html", "code.xss-reflected", "code.xss-raw-html"],
    "hardcoded_secret": ["secret.hardcoded-password", "secret.url-credentials"],
    "auth_bypass": ["code.jwt-none"],
    "insecure_deserialization": ["code.unsafe-deserialization"],
    "weak_crypto": ["code.weak-hash", "code.weak-cipher", "code.insecure-random"],
    "path_traversal": ["code.path-traversal"],
    "command_injection": ["code.command-injection"],
    "ssrf": ["code.ssrf"],
    "code_injection": ["code.eval"],
    "open_redirect": ["code.open-redirect"],
    # No safe-anything rule exists for these categories (see `rules` in `safe-anything --list-rules`):
    "race_condition": [], "null_handling": [], "input_validation": [], "sensitive_logging": [], "timing_attack": [], "error_handling": [],
}


def _lines(root, file, anchors):
    text = (root / file).read_text(encoding="utf-8").splitlines()
    return [i for i, line in enumerate(text, 1) if any(a in line for a in anchors)]


def score_safe_anything(scan: dict, fixture_root=COMP / "quillmoor-ledger", manifest_path=COMP / "quillmoor_ground_truth.json") -> dict:
    m = load_json(manifest_path)
    findings = scan["findings"]
    credited = set()
    items = []
    for p in m["planted"]:
        locs = [(p["file"], _lines(fixture_root, p["file"], p["anchors"]))]
        for r in p.get("related", []):
            locs.append((r["file"], _lines(fixture_root, r["file"], r["anchors"])))
        rules = CATEGORY_RULES[p["category"]]
        hits = [i for i, f in enumerate(findings) if f["rule"] in rules and any(f["path"] == fl and any(abs(f["line"] - ln) <= LINE_WINDOW for ln in lns) for fl, lns in locs)]
        credited.update(hits)
        items.append({"id": p["id"], "category": p["category"], "severity": p["severity"], "file": p["file"], "detected": bool(hits),
                      "rule_exists_for_category": bool(rules), "matched_rules": sorted({findings[i]["rule"] for i in hits})})
    decoys = []
    for d in m["decoys"]:
        lns = _lines(fixture_root, d["file"], d["anchors"])
        near = [f for f in findings if f["path"] == d["file"] and any(abs(f["line"] - ln) <= DECOY_WINDOW for ln in lns)]
        # a finding that is ALSO credited to a planted issue within the window is not a decoy false alarm
        near = [f for f in near if not any(findings[i] is f for i in credited)]
        decoys.append({"id": d["id"], "lure": d.get("lure"), "flagged": bool(near)})
    detected = sum(i["detected"] for i in items)
    unplanted = [f for i, f in enumerate(findings) if i not in credited]
    cats = {}
    for it in items:
        c = cats.setdefault(it["category"], {"planted": 0, "detected": 0, "rule_exists": it["rule_exists_for_category"]})
        c["planted"] += 1
        c["detected"] += it["detected"]
    return {
        "planted": len(items), "detected": detected, "recall": round(detected / len(items), 4),
        "missed_ids": [i["id"] for i in items if not i["detected"]],
        "findings": len(findings), "credited_findings": len(credited),
        "unplanted_findings": [{"rule": f["rule"], "path": f["path"], "line": f["line"]} for f in unplanted],
        "decoys": len(decoys), "decoys_flagged": [d["id"] for d in decoys if d["flagged"]],
        "by_category": cats, "items": items, "decoy_results": decoys,
    }
