#!/usr/bin/env bash
# Install the pinned safe-anything release binary into tools/bin and verify its checksum.
# Pinned: v1.2.1 (upstream commit 3e804d8bd96ef9a61eaa5cb9408e963a4ab9d5f4).
# Alternative: `cargo install safe-anything --version 1.2.1 --locked` (needs Rust 1.88 or newer).
set -euo pipefail
VERSION=1.2.1
cd "$(dirname "$0")/.."
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64)  target=x86_64-unknown-linux-gnu;  ext=tar.gz ;;
  Linux-aarch64) target=aarch64-unknown-linux-gnu; ext=tar.gz ;;
  Darwin-x86_64) target=x86_64-apple-darwin;       ext=tar.gz ;;
  Darwin-arm64)  target=aarch64-apple-darwin;      ext=tar.gz ;;
  *) echo "Unsupported platform $(uname -s)-$(uname -m); use cargo install instead." >&2; exit 1 ;;
esac
name="safe-anything-v${VERSION}-${target}"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
curl -fsSL -o "$tmp/$name.$ext" "https://github.com/erkamyaman/safe-anything/releases/download/v${VERSION}/$name.$ext"
expected="$(grep " $name.$ext\$" tools/SHA256SUMS-v${VERSION} | cut -d' ' -f1)"
actual="$( (sha256sum "$tmp/$name.$ext" 2>/dev/null || shasum -a 256 "$tmp/$name.$ext") | cut -d' ' -f1)"
[ -n "$expected" ] && [ "$expected" = "$actual" ] || { echo "Checksum mismatch for $name.$ext" >&2; exit 1; }
tar -xzf "$tmp/$name.$ext" -C "$tmp"
mkdir -p tools/bin
cp "$tmp/$name/safe-anything" tools/bin/safe-anything
chmod +x tools/bin/safe-anything
tools/bin/safe-anything --version
