#!/usr/bin/env bash
# Copy a fixture tree to a scan workspace, turning every "dot_" path prefix into ".".
# Why: the fixture contains agent configs, an env file and a CI workflow whose real names start with a dot.
# Stored under dot_ names they cannot be picked up by a coding agent opened on this repo, and no workflow
# file is committed here. They only exist in the throwaway workspace that gets scanned.
set -euo pipefail
src="${1:?usage: materialize.sh <fixture-dir> <workspace-dir>}"
dst="${2:?usage: materialize.sh <fixture-dir> <workspace-dir>}"
rm -rf "$dst"
mkdir -p "$dst"
(cd "$src" && find . -type f | sort | while read -r f; do
  out=$(printf '%s' "$f" | sed -E 's#(^|/)dot_#\1.#g')
  mkdir -p "$dst/$(dirname "$out")"
  cp "$f" "$dst/$out"
done)

# Optional third argument: a remediation directory with overlay/ (files to replace or add) and deleted.txt.
if [ -n "${3:-}" ]; then
  rem="$3"
  (cd "$rem/overlay" && find . -type f | sort | while read -r f; do
    out=$(printf '%s' "$f" | sed -E 's#(^|/)dot_#\1.#g')
    mkdir -p "$dst/$(dirname "$out")"
    cp "$f" "$dst/$out"
  done)
  grep -v '^#' "$rem/deleted.txt" | grep -v '^$' | while read -r p; do
    out=$(printf '%s' "$p" | sed -E 's#(^|/)dot_#\1.#g')
    rm -f "$dst/$out"
  done
fi
