"""The generated results block of the README (kept in sync by a test)."""
from __future__ import annotations

from .common import RESULTS, SEVERITIES, load_json, load_scan
from . import exhibit
from .exhibit import md_table


def build_block() -> str:
    b, a = load_scan("before")["findings"], load_scan("after")["findings"]
    bm = load_json(RESULTS / "before" / "run_meta.json")
    sc = load_json(RESULTS / "score_before.json")
    comp = load_json(RESULTS / "comparison_score.json")
    cb, ca = exhibit.counts(b), exhibit.counts(a)
    resolved, remaining, new, _ = exhibit.compare_runs(b, a)
    agent = [f for f in b if f["family"] == "agent"]
    L = []
    L.append(f"Scanner: `{bm['tool']}` (release {bm['tool_tag']}, commit `{bm['tool_commit']}`), run {bm['started_utc']} UTC, live OSV.dev dependency check, {bm['files_scanned']} files and {bm['packages_checked']} packages scanned.\n")
    L.append(md_table(["Severity", "Before", "After first sprint"], [[s.title(), cb[s], ca[s]] for s in SEVERITIES] + [["**Total**", len(b), len(a)]]) + "\n")
    L.append(md_table(["Area", "Planted", "Detected", "Findings before", "Findings after"], [[exhibit.FAMILY_LABEL[g], v["planted"], v["detected"], sum(f["family"] == g for f in b), sum(f["family"] == g for f in a)] for g, v in sc["by_group"].items()]) + "\n")
    L.append("Planted and Detected follow the ground-truth grouping (the secret baked into the Dockerfile counts under secrets); the findings columns use the scanner's own family labels.\n")
    L.append(f"- **Planted flaws detected:** {sc['detected']} of {sc['planted']} ({sc['recall']*100:.1f}%). Missed: {', '.join(sc['missed'])}. Decoys flagged: {len(sc['decoys_flagged'])} of {sc['decoys']}. Findings not tied to a planted flaw: {len(sc['unplanted_findings'])}.")
    L.append(f"- **AI-agent and MCP findings:** {len(agent)} across {len({f['path'] for f in agent})} files ({sum(f['severity'] == 'high' for f in agent)} high, {sum(f['severity'] == 'medium' for f in agent)} medium).")
    L.append(f"- **Re-scan after the illustrative sprint:** {resolved} resolved, {remaining} remaining, {new} new. Exit-readiness rating {exhibit.readiness(b)[0]} before, {exhibit.readiness(a)[0]} after.")
    L.append(f"- **Same scanner on the earlier repo's fictional app:** {comp['detected']} of {comp['planted']} planted flaws ({comp['recall']*100:.1f}%), {len(comp['decoys_flagged'])} of {comp['decoys']} decoys flagged; the earlier model-based scanner's recorded runs detected 28-29 of 30. See [reports/comparison_vs_earlier_scanner.md](reports/comparison_vs_earlier_scanner.md).")
    return "\n".join(L) + "\n\n"
