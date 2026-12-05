"""Shared helpers: fixture naming, finding normalisation, severity ordering."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "fixture" / "brindlemoor-tallybridge"
REMEDIATION = ROOT / "remediation"
RESULTS = ROOT / "results"
REPORTS = ROOT / "reports"

SEVERITIES = ["critical", "high", "medium", "low"]
SEV_RANK = {s: i for i, s in enumerate(SEVERITIES)}
FAMILIES = ["code", "secret", "config", "agent", "dependency"]
FAMILY_LABEL = {
    "code": "Code flaws",
    "secret": "Secrets and env files",
    "config": "CI, container and cloud config",
    "agent": "AI-agent and MCP setup",
    "dependency": "Vulnerable dependencies",
}


def ws_path(fixture_path: str) -> str:
    """Fixture storage name -> name inside the scan workspace (dot_x -> .x)."""
    return re.sub(r"(^|/)dot_", r"\1.", fixture_path)


def fixture_file(workspace_path: str) -> str:
    """Scan-workspace name -> fixture storage name (.x -> dot_x)."""
    return re.sub(r"(^|/)\.", r"\1dot_", workspace_path)


def load_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_scan(run: str, results_dir: Path | None = None) -> dict:
    return load_json((results_dir or RESULTS) / run / "scan.json")


def visible(text: str) -> str:
    """Make invisible characters visible. Unicode tag characters (U+E0000-E007F) are decoded."""
    out, tags = [], []
    for ch in text:
        cp = ord(ch)
        if 0xE0000 <= cp <= 0xE007F:
            tags.append(chr(cp - 0xE0000))
            continue
        if tags:
            out.append("[%d hidden tag characters spelling: %r]" % (len(tags), "".join(tags)))
            tags = []
        if cp in (0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0x00AD):
            out.append("<U+%04X>" % cp)
        else:
            out.append(ch)
    if tags:
        out.append("[%d hidden tag characters spelling: %r]" % (len(tags), "".join(tags)))
    return "".join(out)


def agent_product(path: str) -> str:
    p = path.lower()
    if p.startswith(".claude/skills") or p.endswith("skill.md"):
        return "Agent skill (Claude Code)"
    if p.startswith(".claude/"):
        return "Claude Code"
    if p == ".mcp.json":
        return "MCP config (project, Claude Code)"
    if p.startswith(".cursor/"):
        return "Cursor"
    if p.startswith(".codex/"):
        return "Codex"
    if p.startswith(".gemini/"):
        return "Gemini CLI"
    if p.endswith("agents.md"):
        return "AGENTS.md (Codex and others)"
    return "Other"


def sort_key(f: dict):
    return (SEV_RANK[f["severity"]], FAMILIES.index(f["family"]) if f["family"] in FAMILIES else 99, f["path"], f["line"], f["rule"])


def finding_key(f: dict) -> tuple:
    """Identity of a finding across a re-scan. Line numbers move when files are edited, so the key uses the
    rule, the path and the (masked) code snippet. Dependency findings use the package name, not the version."""
    if f["family"] == "dependency":
        return (f["rule"], f["path"], f["snippet"].split("@")[0])
    return (f["rule"], f["path"], f["snippet"].strip())
