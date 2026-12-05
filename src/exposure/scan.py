"""Run the pinned safe-anything binary on a workspace and record raw output plus run metadata."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

from .common import ROOT

PINNED_VERSION = "1.2.1"
PINNED_TAG = "v1.2.1"
PINNED_COMMIT = "3e804d8bd96ef9a61eaa5cb9408e963a4ab9d5f4"


def find_binary() -> str:
    cands = [os.environ.get("SAFE_ANYTHING_BIN"), str(ROOT / "tools" / "bin" / "safe-anything"), shutil.which("safe-anything")]
    for c in cands:
        if c and Path(c).is_file():
            return c
    raise SystemExit("safe-anything not found. Run scripts/install_safe_anything.sh or set SAFE_ANYTHING_BIN.")


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tool_version(binary: str) -> str:
    return subprocess.run([binary, "--version"], capture_output=True, text=True, check=True).stdout.strip()


def run_scan(workspace: Path, out_dir: Path, extra_args: list[str] | None = None, label: str = "", sarif: bool = True) -> dict:
    """One scan. The JSON report (stdout) and the SARIF file come from the same run."""
    binary = find_binary()
    version = tool_version(binary)
    if version != f"safe-anything {PINNED_VERSION}":
        raise SystemExit(f"Expected safe-anything {PINNED_VERSION}, found {version!r}. Results are pinned to {PINNED_VERSION}.")
    out_dir.mkdir(parents=True, exist_ok=True)
    args = [binary, str(workspace), "--json"] + list(extra_args or [])
    if sarif:
        args += ["--sarif-file", str(out_dir / "scan.sarif")]
    started = datetime.now(timezone.utc)
    t0 = time.monotonic()
    proc = subprocess.run(args, capture_output=True, text=True)
    elapsed = time.monotonic() - t0
    if proc.returncode not in (0, 1):
        raise SystemExit(f"safe-anything exited {proc.returncode} (scan did not finish): {proc.stderr[:500]}")
    (out_dir / "scan.json").write_text(proc.stdout, encoding="utf-8")
    report = json.loads(proc.stdout)
    meta = {
        "label": label,
        "tool": version,
        "tool_tag": PINNED_TAG,
        "tool_commit": PINNED_COMMIT,
        "binary_sha256": sha256_file(binary),
        "args": ["safe-anything", "<workspace>", "--json"] + [a.replace(str(ROOT), "<repo>") for a in (extra_args or [])] + (["--sarif-file", "scan.sarif"] if sarif else []),
        "exit_code": proc.returncode,
        "started_utc": started.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_seconds": round(elapsed, 2),
        "files_scanned": report.get("files_scanned"),
        "packages_checked": report.get("packages_checked"),
        "dependency_check": report.get("dependency_check"),
        "findings": len(report.get("findings", [])),
    }
    (out_dir / "run_meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta
