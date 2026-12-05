"""Turn real safe-anything output into an investment-committee exhibit (Markdown + HTML + chart)."""
from __future__ import annotations

import html
import math
import re
from collections import Counter, defaultdict

from .common import (FAMILIES, FAMILY_LABEL, ROOT, SEV_RANK, SEVERITIES, agent_product, finding_key, load_json, sort_key, visible)

ASSUMPTIONS = ROOT / "assumptions" / "remediation_assumptions.json"

WHY = {
    "code": "Exploitable flaws in shipped code are the usual basis for breach liability and for specific indemnities or price adjustments in the SPA.",
    "secret": "Exposed credentials must be rotated and may already be in git history; weak secrets hygiene is a governance finding as well as a security one.",
    "config": "Build, container and cloud settings decide blast radius and supply-chain risk, and are often cheap to fix before an exit.",
    "agent": "Coding-agent and MCP settings decide what an AI assistant may run, read and send out; they are a new, mostly unaudited supply-chain surface.",
    "dependency": "Known-vulnerable components show patching discipline; they are cheap to find and a common questionnaire item from buyers.",
}


def load_assumptions():
    return load_json(ASSUMPTIONS)


def counts(findings):
    c = Counter(f["severity"] for f in findings)
    return {s: c.get(s, 0) for s in SEVERITIES}


def effort(findings, a=None):
    a = a or load_assumptions()
    lo = hi = 0.0
    by_family = defaultdict(lambda: [0.0, 0.0])
    for f in findings:
        l, h = a["person_days_per_finding"][f["family"]][f["severity"]]
        lo += l
        hi += h
        by_family[f["family"]][0] += l
        by_family[f["family"]][1] += h
    k = 1 + a["overhead_fraction"]
    capacity = a["engineers"] * a["working_days_per_week"] * a["focus_factor"]
    return {
        "raw": (lo, hi), "total": (lo * k, hi * k), "by_family": dict(by_family),
        "weeks": (math.ceil(lo * k / capacity) if lo else 0, math.ceil(hi * k / capacity) if hi else 0),
    }


def readiness(findings):
    c = counts(findings)
    if c["critical"] or c["high"]:
        return "RED", f"{c['critical']} critical, {c['high']} high"
    if c["medium"]:
        return "AMBER", f"{c['medium']} medium"
    return "GREEN", "low or none"


def rule_register(findings):
    rows = defaultdict(list)
    for f in findings:
        rows[(f["rule"], f["severity"])].append(f)
    out = []
    for (rule, _sev), fs in rows.items():
        fs.sort(key=sort_key)
        out.append({"rule": rule, "severity": fs[0]["severity"], "family": fs[0]["family"], "count": len(fs), "example": f"{fs[0]['path']}:{fs[0]['line']}", "fix": fs[0]["fix"]})
    out.sort(key=lambda r: (SEV_RANK[r["severity"]], FAMILIES.index(r["family"]), -r["count"], r["rule"]))
    return out


def compare_runs(before, after):
    """Multiset comparison by finding_key: resolved / remaining / new."""
    b = Counter(finding_key(f) for f in before)
    a = Counter(finding_key(f) for f in after)
    remaining = b & a
    resolved = b - a
    new = a - b
    return sum(resolved.values()), sum(remaining.values()), sum(new.values()), new


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |")
    return "\n".join(out)


def days(t):
    return f"{t[0]:.1f}-{t[1]:.1f}"


def build(before_scan, after_scan, before_meta, after_meta, baseline_scan, score, comparison=None, sa_comp=None, ocr=None):
    bf, af = sorted(before_scan["findings"], key=sort_key), sorted(after_scan["findings"], key=sort_key)
    a = load_assumptions()
    cb, ca = counts(bf), counts(af)
    eb, ea = effort(bf, a), effort(af, a)
    rb, rb_why = readiness(bf)
    ra, ra_why = readiness(af)
    resolved, remaining, new, _ = compare_runs(bf, af)
    L = []
    w = L.append
    w("# Investment Committee exhibit: code and AI-agent exposure scan")
    w("")
    w("> **Prototype, synthetic data only.** The target is a fictional company (\"Brindlemoor Dataworks Ltd\", product \"TallyBridge\") with flaws planted on purpose. "
      "Every number below is generated from real safe-anything output in `results/` by `scripts/build_exhibit.py`, except the remediation estimates, which are **illustrative assumptions** and are labelled as such. "
      "Nothing here describes a real company, and none of it is a security certification or an assurance opinion.")
    w("")
    w(f"Scanner: `{before_meta['tool']}` (release {before_meta['tool_tag']}, commit `{before_meta['tool_commit'][:12]}`), run {before_meta['started_utc']} UTC with a live OSV.dev dependency check. "
      f"Scope: {before_meta['files_scanned']} files, {before_meta['packages_checked']} locked packages. Re-scan after the remediation sprint: {after_meta['started_utc']} UTC.")
    w("")
    w("## 1. Headline")
    w("")
    w(f"- **{len(bf)} findings before remediation**: {cb['critical']} critical, {cb['high']} high, {cb['medium']} medium, {cb['low']} low. Exit-readiness rating: **{rb}** ({rb_why}).")
    w(f"- **{len(af)} findings after the illustrative first sprint**: {ca['critical']} critical, {ca['high']} high, {ca['medium']} medium, {ca['low']} low. Rating: **{ra}** ({ra_why}). "
      f"{resolved} findings resolved, {remaining} remaining, {new} reported as new by key matching (see section 6).")
    agent_b = [f for f in bf if f["family"] == "agent"]
    w(f"- **AI-agent and MCP setup is its own exposure area**: {len(agent_b)} findings across {len({f['path'] for f in agent_b})} agent config files "
      f"({sum(f['severity'] == 'high' for f in agent_b)} high). This is the part a conventional code scan does not look at.")
    w(f"- Indicative remediation effort (assumption-based, before the {int(a['overhead_fraction']*100)}% overhead): {days(eb['raw'])} person-days; with overhead {days(eb['total'])}; "
      f"about {eb['weeks'][0]}-{eb['weeks'][1]} calendar weeks for {a['engineers']} engineers at {int(a['focus_factor']*100)}% focus.")
    w("")
    w("![Findings before and after](ic_exhibit_chart.png)")
    w("")
    w("## 2. Exposure by area")
    w("")
    rows = []
    for fam in FAMILIES:
        fb = [f for f in bf if f["family"] == fam]
        fa = [f for f in af if f["family"] == fam]
        c1, c2 = counts(fb), counts(fa)
        rows.append([FAMILY_LABEL[fam], len(fb), c1["critical"], c1["high"], c1["medium"], c1["low"], len(fa)])
    rows.append(["**Total**", len(bf), cb["critical"], cb["high"], cb["medium"], cb["low"], len(af)])
    w(md_table(["Area", "Findings before", "Critical", "High", "Medium", "Low", "Findings after"], rows))
    w("")
    w("Why each area matters in a deal (my judgement, not scanner output):")
    w("")
    for fam in FAMILIES:
        w(f"- **{FAMILY_LABEL[fam]}:** {WHY[fam]}")
    w("")
    w("## 3. Severity-ranked exposure register (before remediation)")
    w("")
    w("One row per scanner rule and severity, ranked by severity, then area, then number of occurrences. Severity is safe-anything's own rating.")
    w("")
    reg = rule_register(bf)
    w(md_table(["#", "Severity", "Area", "Rule", "Count", "Example location", "Suggested fix (scanner)"], [[i + 1, r["severity"].upper(), FAMILY_LABEL[r["family"]], f"`{r['rule']}`", r["count"], f"`{r['example']}`", r["fix"][:110] + ("..." if len(r["fix"]) > 110 else "")] for i, r in enumerate(reg)]))
    w("")
    w("## 4. AI-agent and MCP exposure (the extension)")
    w("")
    w("Findings in the files that tell a coding agent what it may do. Each is a configuration fact read by the scanner, not a demonstrated exploit.")
    w("")
    w(md_table(["Agent / config", "Severity", "Rule", "Location", "What was found"], [[agent_product(f["path"]), f["severity"].upper(), f"`{f['rule']}`", f"`{f['path']}:{f['line']}`", visible(f["message"])] for f in sorted(agent_b, key=lambda f: (agent_product(f["path"]), SEV_RANK[f["severity"]], f["line"]))]))
    w("")
    w("## 5. Remediation estimate (illustrative assumptions)")
    w("")
    w("> **These figures are assumptions, not measurements.** They come from `assumptions/remediation_assumptions.json` (placeholder person-days per finding by area and severity). They are not a quote and not a rate card. Replace them with the target's own engineering estimates before using them for anything.")
    w("")
    rows = []
    for fam in FAMILIES:
        lo_hi = eb["by_family"].get(fam, [0.0, 0.0])
        rows.append([FAMILY_LABEL[fam], sum(f["family"] == fam for f in bf), days(lo_hi)])
    rows.append(["Subtotal", len(bf), days(eb["raw"])])
    rows.append([f"Overhead ({int(a['overhead_fraction']*100)}%): re-test, review, project management", "", days((eb['total'][0]-eb['raw'][0], eb['total'][1]-eb['raw'][1]))])
    rows.append(["**Total person-days**", "", f"**{days(eb['total'])}**"])
    w(md_table(["Area", "Findings", "Person-days (low-high)"], rows))
    w("")
    w(f"Calendar time: {eb['weeks'][0]}-{eb['weeks'][1]} weeks, assuming {a['engineers']} engineers, {a['working_days_per_week']} working days a week and a {int(a['focus_factor']*100)}% focus factor (assumption).")
    w("")
    w("## 6. Re-scan and exit-readiness view (before vs after)")
    w("")
    w("The 'after' tree applies an illustrative first remediation sprint (`remediation/`): criticals and highs mostly fixed, some mediums and lows deliberately left. The same pinned scanner was re-run.")
    w("")
    w(md_table(["Severity", "Before", "After", "Change"], [[s.upper(), cb[s], ca[s], f"{ca[s]-cb[s]:+d}"] for s in SEVERITIES] + [["**Total**", len(bf), len(af), f"{len(af)-len(bf):+d}"]]))
    w("")
    w(md_table(["Gate / rating", "Before", "After"], [
        ["Rating (RED = any critical or high; AMBER = medium only; GREEN = low or none). My rubric, not the tool's.", rb, ra],
        ["`safe-anything --fail-on high` exit code (1 = gate fails)", before_meta["exit_code"], after_meta["exit_code"]],
        ["Estimated remaining effort, person-days (assumption, with overhead)", days(eb["total"]), days(ea["total"])],
    ]))
    w("")
    w(f"Finding-level comparison (matched on rule, path and masked code snippet; dependencies on package name): **{resolved} resolved, {remaining} remaining, {new} new**. "
      f"The tool's own baseline mode (`--baseline`, recorded from the before tree) reports {len(baseline_scan['findings'])} finding(s) not in the baseline; "
      "both are the same two dependency advisories as before, on lines whose text changed because the version was bumped (so the baseline hash no longer matches). "
      "No new class of finding was introduced by the fixes.")
    w("")
    w("Remaining findings after the sprint:")
    w("")
    w(md_table(["Severity", "Rule", "Location", "Note"], [[f["severity"].upper(), f"`{f['rule']}`", f"`{f['path']}:{f['line']}`", visible(f["message"])[:200]] for f in af]))
    w("")
    w("A clean re-scan is not a clean bill of health. See section 7.")
    w("")
    w("## 7. What this scan cannot tell you")
    w("")
    missed = [i for i in score["items"] if not i["detected"]]
    w(f"- **Blind spots in this demo (needs ground truth, which a real engagement does not have):** of {score['planted']} planted issues the scanner reported {score['detected']} ({score['recall']*100:.1f}%) and missed {len(missed)}: "
      + "; ".join(f"{i['id']} {i['description'].lower()}" for i in missed) + ". "
      "The 'after' tree still contains the missed issues, so the clean-looking rows in section 6 do not cover them.")
    w(f"- **That recall is optimistic.** The fixture was written by an AI agent that had the scanner's rule list in view, with each flaw on one line in a form the rules look for. "
      + (f"On the earlier repo's independently written fixture the same scanner detected {sa_comp['detected']} of {sa_comp['planted']} ({sa_comp['recall']*100:.1f}%); see `reports/comparison_vs_earlier_scanner.md`." if sa_comp else ""))
    w("- **Patterns, not data flow.** The scanner reads one line at a time; it does not follow a value from a request to a query. It reports configuration facts, not exploitability.")
    w("- **Dependencies need the network.** Package names and versions go to OSV.dev; `--offline` skips that check and the dependency findings disappear (see `results/before_offline/`).")
    w("- **No dynamic testing, no business-logic review, no review of what the code does with data, no git-history check for secrets that were removed.**")
    w("")
    w("## Appendix A. All findings before remediation, ranked")
    w("")
    w(md_table(["#", "Severity", "Area", "Rule", "Location", "Message"], [[i + 1, f["severity"].upper(), f["family"], f"`{f['rule']}`", f"`{f['path']}:{f['line']}`", visible(f["message"])[:160]] for i, f in enumerate(bf)]))
    w("")
    w("## Appendix B. Method")
    w("")
    w("1. `scripts/materialize.sh` copies the fixture to a throwaway workspace and turns `dot_` prefixes into dots (so no agent config, env file or workflow file is committed under its real name).")
    w("2. The pinned safe-anything binary scans the workspace (`--json`, plus `--sarif-file` from the same run). Raw output is kept untouched in `results/`.")
    w("3. `scripts/build_exhibit.py` reads those files. No finding is added, removed or re-rated. Masked secrets stay masked.")
    w("4. Remediation effort uses the assumptions file only. Ratings use the rubric in section 6.")
    w("")
    return "\n".join(L) + "\n"


def md_to_html(md: str, title: str) -> str:
    """Tiny Markdown subset converter (headings, tables, bullets, blockquotes, bold, code, images)."""
    def inline(s):
        s = html.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1" style="max-width:100%">', s)
        return s
    out, lines, i = [], md.split("\n"), 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("|"):
            tbl = []
            while i < len(lines) and lines[i].startswith("|"):
                tbl.append(lines[i]); i += 1
            cells = lambda r: [c.strip() for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))]
            out.append("<table><thead><tr>" + "".join(f"<th>{inline(c)}</th>" for c in cells(tbl[0])) + "</tr></thead><tbody>")
            for r in tbl[2:]:
                out.append("<tr>" + "".join(f"<td>{inline(c.replace(chr(92)+'|','|'))}</td>" for c in cells(r)) + "</tr>")
            out.append("</tbody></table>")
            continue
        if ln.startswith("#"):
            n = len(ln) - len(ln.lstrip("#")); out.append(f"<h{n}>{inline(ln[n:].strip())}</h{n}>")
        elif ln.startswith("> "):
            out.append(f"<blockquote>{inline(ln[2:])}</blockquote>")
        elif ln.startswith("- "):
            items = []
            while i < len(lines) and lines[i].startswith("- "):
                items.append(f"<li>{inline(lines[i][2:])}</li>"); i += 1
            out.append("<ul>" + "".join(items) + "</ul>"); continue
        elif re.match(r"\d+\. ", ln):
            items = []
            while i < len(lines) and re.match(r"\d+\. ", lines[i]):
                items.append(f"<li>{inline(re.sub(r'^\d+\. ', '', lines[i]))}</li>"); i += 1
            out.append("<ol>" + "".join(items) + "</ol>"); continue
        elif ln.strip():
            out.append(f"<p>{inline(ln)}</p>")
        i += 1
    css = "body{font:15px/1.5 system-ui,sans-serif;max-width:1100px;margin:2em auto;padding:0 1em;color:#1a1a1a}table{border-collapse:collapse;margin:1em 0;font-size:13px}th,td{border:1px solid #ccc;padding:4px 8px;text-align:left;vertical-align:top}th{background:#f2f2f2}blockquote{background:#fff7e0;border-left:4px solid #e0a800;margin:1em 0;padding:.5em 1em}code{background:#f4f4f4;padding:0 3px}"
    return f"<!doctype html><html><head><meta charset=\"utf-8\"><title>{html.escape(title)}</title><style>{css}</style></head><body>\n" + "\n".join(out) + "\n</body></html>\n"


def chart(before, after, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colours = {"critical": "#8b0000", "high": "#d9534f", "medium": "#f0ad4e", "low": "#5bc0de"}
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    ax = axes[0]
    cb, ca = counts(before), counts(after)
    x = range(len(SEVERITIES))
    ax.bar([i - 0.2 for i in x], [cb[s] for s in SEVERITIES], 0.4, label="Before", color="#444")
    ax.bar([i + 0.2 for i in x], [ca[s] for s in SEVERITIES], 0.4, label="After sprint", color="#8fbf8f")
    ax.set_xticks(list(x)); ax.set_xticklabels([s.title() for s in SEVERITIES]); ax.set_ylabel("Findings"); ax.set_title("Findings by severity"); ax.legend()
    for i, s in enumerate(SEVERITIES):
        ax.text(i - 0.2, cb[s] + 0.4, str(cb[s]), ha="center", fontsize=8); ax.text(i + 0.2, ca[s] + 0.4, str(ca[s]), ha="center", fontsize=8)
    ax = axes[1]
    labels = [FAMILY_LABEL[f].split(" and ")[0] for f in FAMILIES]
    for k, (name, fs) in enumerate((("Before", before), ("After", after))):
        bottoms = [0] * len(FAMILIES)
        for s in SEVERITIES:
            vals = [sum(1 for f in fs if f["family"] == fam and f["severity"] == s) for fam in FAMILIES]
            ax.bar([i + (k - 0.5) * 0.4 for i in range(len(FAMILIES))], vals, 0.38, bottom=bottoms, color=colours[s], label=s.title() if k == 0 else None, edgecolor="white", linewidth=0.5)
            bottoms = [b + v for b, v in zip(bottoms, vals)]
    ax.set_xticks(range(len(FAMILIES))); ax.set_xticklabels(labels, rotation=20, ha="right", fontsize=8)
    top = max(sum(1 for f in before if f["family"] == fam) for fam in FAMILIES)
    ax.set_ylim(0, top + 2)
    ax.set_title("By area (left bar before, right bar after)"); ax.legend(fontsize=8)
    fig.suptitle("Synthetic demo: findings from safe-anything 1.2.1", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)
