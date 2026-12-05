"""Markdown for the safe-anything vs earlier scanner comparison."""
from __future__ import annotations

from .common import ROOT, load_json
from .exhibit import md_table


def build(comp: dict, meta: dict) -> str:
    ocr = load_json(ROOT / "comparison" / "open_code_review_recorded_runs.json")
    L = []
    w = L.append
    w("# safe-anything vs the earlier scanner, on the same planted flaws")
    w("")
    w("> **Prototype, synthetic data only.** Both tools were pointed at the same fictional app from [pe-techdd-code-scan](https://github.com/pfbarros2/pe-techdd-code-scan) "
      "(30 planted flaws, 15 safe decoys). The earlier scanner's figures are copied from that repo's recorded runs; they were not re-run here. This is one small fixture, not a benchmark.")
    w("")
    w("The two tools are different kinds of tool. **safe-anything** is a deterministic rule engine (no model, runs locally, about a tenth of a second here). "
      "**Open Code Review** (the earlier scanner) asks a language model to read each file, so it can reason about logic but is slower, costs tokens and varies between runs.")
    w("")
    best = ocr["runs"]
    w("## Headline numbers")
    w("")
    rows = [["safe-anything 1.2.1 (this repo, offline)", f"{comp['detected']}/{comp['planted']} ({comp['recall']*100:.1f}%)", comp["findings"], f"{len(comp['decoys_flagged'])} of {comp['decoys']} ({', '.join(comp['decoys_flagged']) or 'none'})", f"{meta['elapsed_seconds']} s", "none (no model)", "deterministic rule engine"]]
    for r in best:
        rows.append([f"Open Code Review 1.14.0, {r['run']} (recorded)", f"{r['detected']}/{r['planted']} ({r['recall']*100:.1f}%)", r["findings"], f"{r['decoy_fp']} of 15 ({', '.join(r['decoys_flagged'])})", r["elapsed"], f"{r['total_tokens']:,}", "model-based"])
    w(md_table(["Tool / run", "Planted flaws detected", "Findings reported", "Decoys flagged", "Elapsed", "Tokens used", "Note"], rows))
    w("")
    w("Precision is not directly comparable: the earlier repo scored free-text model comments against category keywords, while here a finding counts when its rule belongs to the planted category and it is on the right line (location window 3 lines, as before; decoy window 2 lines). "
      f"safe-anything reported {comp['findings']} findings, {comp['credited_findings']} of them tied to a planted flaw and {len(comp['unplanted_findings'])} not (it is the decoy flag noted below). "
      f"The earlier repo's strict precision was {best[0]['precision_strict']*100:.0f}%, {best[1]['precision_strict']*100:.0f}% and {best[2]['precision_strict']*100:.0f}%, but many of the model's unplanted comments were legitimate observations, so the two precision figures should not be ranked against each other.")
    w("")
    w("## By category")
    w("")
    w(md_table(["Planted category", "Planted", "safe-anything detected", "Has a matching safe-anything rule?"], [[k, v["planted"], v["detected"], "yes" if v["rule_exists"] else "**no**"] for k, v in comp["by_category"].items()]))
    w("")
    miss_no_rule = sum(v["planted"] - v["detected"] for v in comp["by_category"].values() if not v["rule_exists"])
    miss_rule = sum(v["planted"] - v["detected"] for v in comp["by_category"].values() if v["rule_exists"])
    w(f"Of the {comp['planted'] - comp['detected']} missed flaws, {miss_no_rule} are in categories with no safe-anything rule at all (race conditions, null handling, input validation, sensitive logging, timing attacks, error handling) and {miss_rule} are in categories the tool does cover but did not fire on: "
      "path traversal, SSRF, open redirect and an unescaped f-string response (P22, P24, P30, P03) read a request value on one line and use it on another, which a one-line pattern cannot join; "
      "two authorisation-logic flaws (P08 a debug-header backdoor, P09 a missing tenant check) sit in the auth-bypass category, which has only a JWT rule; "
      "and one `random.choice` used to build a secret (P19) was not reported by the insecure-random rule. These explanations come from reading the fixture lines, not from the tool.")
    w("")
    w("## What each tool is good for")
    w("")
    w("- **safe-anything:** fast, free, repeatable, no data leaves the machine apart from package names sent to OSV.dev, and it covers things the model-based reviewer was never asked about: secrets, CI and cloud config, dependencies and AI-agent setup (see the main exhibit). It is a good first gate and a good re-scan tool.")
    w("- **Open Code Review (model-based):** found far more of the logic-level flaws on this fixture (auth bypass, races, null handling, logging), at the cost of minutes, hundreds of thousands of tokens and many unplanted comments to triage.")
    w("- **Together:** the rule engine gives a cheap, deterministic baseline for exit readiness; the model-based pass spends tokens where rules cannot reach. This is a reasonable hypothesis from one fixture, not a measured result.")
    w("")
    w("## Per-flaw detail (safe-anything)")
    w("")
    w(md_table(["ID", "Category", "Planted severity", "File", "Detected", "Rules that matched"], [[i["id"], i["category"], i["severity"], f"`{i['file']}`", "yes" if i["detected"] else "**no**", ", ".join(f"`{r}`" for r in i["matched_rules"]) or "-"] for i in comp["items"]]))
    w("")
    w("Decoy false alarm: " + (", ".join(f"{d['id']} ({d['lure']})" for d in comp["decoy_results"] if d["flagged"]) or "none") + ". "
      "D01 is an ORDER BY clause built by concatenation from an allow-listed column; the rule engine flags the pattern and cannot see the allow-list.")
    w("")
    return "\n".join(L) + "\n"
