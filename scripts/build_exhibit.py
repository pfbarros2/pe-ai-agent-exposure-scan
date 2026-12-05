#!/usr/bin/env python3
"""Build reports/ic_exhibit.{md,html,png} and reports/comparison_vs_earlier_scanner.md from results/."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from exposure import compare_report, exhibit  # noqa: E402
from exposure.common import REPORTS, RESULTS, load_json, load_scan  # noqa: E402


def main():
    REPORTS.mkdir(exist_ok=True)
    before, after, baseline = load_scan("before"), load_scan("after"), load_scan("after_vs_baseline")
    bm, am = load_json(RESULTS / "before" / "run_meta.json"), load_json(RESULTS / "after" / "run_meta.json")
    score = load_json(RESULTS / "score_before.json")
    comp = load_json(RESULTS / "comparison_score.json")
    md = exhibit.build(before, after, bm, am, baseline, score, sa_comp=comp)
    (REPORTS / "ic_exhibit.md").write_text(md, encoding="utf-8")
    (REPORTS / "ic_exhibit.html").write_text(exhibit.md_to_html(md, "IC exhibit: code and AI-agent exposure scan (synthetic demo)"), encoding="utf-8")
    exhibit.chart(before["findings"], after["findings"], REPORTS / "ic_exhibit_chart.png")
    (REPORTS / "comparison_vs_earlier_scanner.md").write_text(compare_report.build(comp, load_json(RESULTS / "comparison_quillmoor" / "run_meta.json")), encoding="utf-8")
    import re
    from exposure.readme_block import build_block
    readme = (REPORTS.parent / "README.md").read_text(encoding="utf-8")
    new = re.sub(r"(<!-- RESULTS:START[^\n]*-->\n).*?(<!-- RESULTS:END -->)", lambda m: m.group(1) + build_block() + m.group(2), readme, flags=re.S)
    (REPORTS.parent / "README.md").write_text(new, encoding="utf-8")
    print("wrote reports/ and README results block")


if __name__ == "__main__":
    main()
