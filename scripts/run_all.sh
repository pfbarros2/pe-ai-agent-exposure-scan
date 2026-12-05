#!/usr/bin/env bash
# Reproduce everything: install the pinned scanner, scan, score, compare, build the exhibit, run tests.
set -euo pipefail
cd "$(dirname "$0")/.."
[ -x tools/bin/safe-anything ] || scripts/install_safe_anything.sh
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
.venv/bin/python scripts/run_scans.py          # needs network for the OSV.dev dependency check
.venv/bin/python scripts/compare_quillmoor.py  # offline
.venv/bin/python scripts/build_exhibit.py
.venv/bin/python -m pytest -q
