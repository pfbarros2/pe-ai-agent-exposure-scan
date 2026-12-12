#!/usr/bin/env python3
"""Draw docs/results-summary.svg from the saved scans (stdlib only). Use --check to fail on drift."""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
OUT = ROOT / "docs" / "results-summary.svg"

FONT = "Helvetica, Arial, sans-serif"
INK, GREY, LIGHT = "#1f2933", "#52606d", "#e4e7eb"
BLUE, ORANGE, RED, GREEN, AMBER, TEAL = "#2b6cb0", "#dd6b20", "#c53030", "#2f855a", "#b7791f", "#2c7a7b"


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.parts = w, h, []

    def rect(self, x, y, w, h, fill, rx=0, stroke=None):
        s = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{s}/>')

    def line(self, x1, y1, x2, y2, stroke=LIGHT, width=1):
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{width}"/>')

    def text(self, x, y, s, size=14, fill=INK, anchor="start", weight="normal"):
        s = str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>')

    def render(self, title, desc):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="t d">'
                f'<title id="t">{title}</title><desc id="d">{desc}</desc>'
                f'<rect x="0.5" y="0.5" width="{self.w - 1}" height="{self.h - 1}" rx="10" fill="#ffffff" stroke="#cbd2d9"/>')
        return head + "".join(self.parts) + "</svg>\n"


def header(svg, title, subtitle):
    svg.text(40, 42, title, size=22, weight="bold")
    svg.text(40, 68, subtitle, size=14, fill=GREY)
    svg.line(40, 84, svg.w - 40, 84)


def footer(svg, note):
    svg.text(40, svg.h - 18, note, size=11, fill=GREY)


def tile(svg, x, y, w, h, big, label, color=INK):
    svg.rect(x, y, w, h, "#f5f7fa", rx=8, stroke=LIGHT)
    svg.text(x + w / 2, y + 44, big, size=28, fill=color, anchor="middle", weight="bold")
    words, lines, cur = label.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > max(10, int(w / 6.6)):
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    for i, ln in enumerate(lines):
        svg.text(x + w / 2, y + 68 + i * 16, ln, size=12, fill=GREY, anchor="middle")


def write_or_check(path, content, check):
    import sys
    from pathlib import Path
    p = Path(path)
    if check:
        sys.exit(0 if p.exists() and p.read_text(encoding="utf-8") == content else 1)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    print(f"wrote {p}")


score = json.loads((RES / "score_before.json").read_text())
idx = json.loads((RES / "run_index.json").read_text())
sev = {}
for run in ("before", "after"):
    f = json.loads((RES / run / "scan.json").read_text())["findings"]
    sev[run] = Counter(x["severity"] for x in f)
tot = {k: sum(v.values()) for k, v in sev.items()}
AREAS = [("code", "Code flaws"), ("secret", "Secrets and env files"), ("config", "CI, container, cloud config"),
         ("agent", "AI-agent and MCP setup"), ("dependency", "Vulnerable dependencies")]

W, H = 980, 470
s = Svg(W, H)
header(s, "Code and AI-agent exposure scan on a fictional company",
       f"{idx['before']['tool']}: {score['detected']} of {score['planted']} planted flaws detected, {len(score['decoys_flagged'])} of {score['decoys']} safe decoys flagged, {tot['before']} findings before and {tot['after']} after")

# left: grouped severity bars
cx0, base, hmax = 70, 360, 190
s.text(40, 108, "Findings by severity", size=13, weight="bold")
levels = ("critical", "high", "medium", "low")
mx = max(max(sev[r][l] for l in levels) for r in sev)
gw = 100
s.line(cx0 - 10, base, cx0 + gw * len(levels), base, stroke="#9aa5b1")
for j, l in enumerate(levels):
    gx = cx0 + j * gw
    for k, (run, col) in enumerate((("before", RED), ("after", GREEN))):
        n = sev[run][l]
        h = hmax * n / mx
        x = gx + k * 38
        s.rect(x, base - h, 32, max(h, 1), col, rx=2)
        s.text(x + 16, base - h - 6, str(n), size=13, anchor="middle", weight="bold")
    s.text(gx + 35, base + 20, l.capitalize(), size=12, fill=GREY, anchor="middle")
s.rect(70, 396, 12, 12, RED, rx=2)
s.text(88, 407, "Before", size=12, fill=GREY)
s.rect(150, 396, 12, 12, GREEN, rx=2)
s.text(168, 407, "After the illustrative first sprint", size=12, fill=GREY)

# right: planted vs detected by area
rx, bw = 520, 250
s.text(rx, 108, "Planted flaws detected, by area", size=13, weight="bold")
for i, (g, name) in enumerate(AREAS):
    y = 134 + i * 52
    p, d = score["by_group"][g]["planted"], score["by_group"][g]["detected"]
    s.text(rx, y + 12, name, size=12, fill=GREY)
    s.rect(rx, y + 20, bw, 16, "#e4e7eb", rx=3)
    s.rect(rx, y + 20, bw * d / p, 16, BLUE, rx=3)
    s.text(rx + bw + 12, y + 33, f"{d} / {p}", size=14, weight="bold")
s.text(rx, 134 + 5 * 52 + 6, "Missed: " + ", ".join(score["missed"]), size=12, fill=GREY)

footer(s, "Prototype on synthetic data only; the fictional company does not exist. Source: results/. Redraw: python scripts/build_results_chart.py")
out = s.render("Exposure scan results summary",
               "Findings by severity before and after a first sprint, and planted flaws detected by area, read from the saved scan results.")
write_or_check(OUT, out, "--check" in sys.argv)
