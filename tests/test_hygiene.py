"""Repository hygiene: fictional data only, nothing that looks like a real credential, no personal or internal details."""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Patterns are assembled from pieces so this file does not match its own scan.
FORBIDDEN = [
    "g" + "mail", "deloi" + "tte", "nv" + "api", "/work" + "space", "/home/" + "box", r"(?-i:\bDirec" + r"tor\b)",
    r"\bcerti" + r"fied\b", r"\bpro" + r"ven\b", "linked" + "in", "secrets/" + "nvidia",
]
REAL_KEY_SHAPES = [
    r"AKIA[0-9A-Z]{16}", r"gh[pousr]_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{20,}", r"sk-[A-Za-z0-9]{20,}",
    r"xox[abprs]-[A-Za-z0-9-]{10,}", r"AIza[0-9A-Za-z_-]{30,}", r"-----BEGIN [A-Z ]*PRIVATE KEY-----", r"sk_live_[0-9a-zA-Z]{10,}",
    r"nv" + r"api-[A-Za-z0-9_-]{10,}",
]


def tracked_files():
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\n")
    return [ROOT / p for p in out if p and (ROOT / p).is_file()]


def text_of(p: Path):
    try:
        return p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return None


def test_no_forbidden_terms():
    bad = []
    for p in tracked_files():
        t = text_of(p)
        if t is None:
            continue
        for pat in FORBIDDEN:
            if re.search(pat, t, re.IGNORECASE):
                bad.append((str(p.relative_to(ROOT)), pat))
    assert not bad, bad


def test_no_real_looking_keys():
    bad = []
    for p in tracked_files():
        t = text_of(p)
        if t is None:
            continue
        for pat in REAL_KEY_SHAPES:
            if re.search(pat, t):
                bad.append((str(p.relative_to(ROOT)), pat))
    assert not bad, bad


def test_no_workflow_files_or_real_agent_configs_committed():
    bad = []
    for p in tracked_files():
        rel = p.relative_to(ROOT).parts
        if ".github" in rel or ".claude" in rel or ".cursor" in rel or ".codex" in rel or ".gemini" in rel or rel[-1] in (".env", ".mcp.json"):
            bad.append("/".join(rel))
    assert not bad, bad


def test_every_fixture_secret_is_marked_fake():
    """Any long mixed letter-digit token in the fixture must start with FAKE-; and the secrets that exist are all FAKE-."""
    fx = ROOT / "fixture" / "brindlemoor-tallybridge"
    tok = re.compile(r"[A-Za-z0-9_-]{20,}")
    fake = 0
    for p in fx.rglob("*"):
        if not p.is_file() or p.name == "package-lock.json":
            continue
        t = text_of(p) or ""
        fake += t.count("FAKE-")
        for m in tok.finditer(t):
            v = m.group(0)
            if re.search(r"\d", v) and re.search(r"[A-Za-z]", v) and not v.startswith("FAKE-"):
                raise AssertionError((p.name, v))
    assert fake >= 9
    assert (fx / "dot_env").read_text().count("FAKE-") == 2


def test_commit_authors_are_the_noreply_address():
    log = subprocess.run(["git", "log", "--format=%an <%ae>|%cn <%ce>"], cwd=ROOT, capture_output=True, text=True).stdout.strip().split("\n")
    for line in filter(None, log):
        for who in line.split("|"):
            assert who == "Pedro Fernandes Barros <33323710+pfbarros2@users.noreply.github.com>", who


def test_readme_has_prototype_banner_first():
    first = [l for l in (ROOT / "README.md").read_text().splitlines() if l.strip()][1]
    assert first.startswith("> **Prototype.**")
