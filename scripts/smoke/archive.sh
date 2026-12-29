#!/usr/bin/env bash
# Unpack a gnost binary archive, check its checksum and smoke-test it with a scrubbed environment:
# scripts/smoke/archive.sh <archive-dir> <platform-tag>   (for example: dist-binary darwin-arm64)
set -euo pipefail
DIR="$1"
TAG="$2"
VERSION="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' gnost/__init__.py)"
mkdir -p unpacked
cd "$DIR"
if [ -f "gnost-$VERSION-$TAG.zip" ]; then
  7z x -y "gnost-$VERSION-$TAG.zip" -o../unpacked
else
  shasum -a 256 -c "gnost-$VERSION-$TAG.tar.gz.sha256"
  tar xzf "gnost-$VERSION-$TAG.tar.gz" -C ../unpacked
fi
cd ..
if [ "${RUNNER_OS:-}" = "Windows" ]; then
  bash scripts/smoke/binary.sh unpacked/gnost "$VERSION"
else
  env -i HOME="$HOME" PATH="/usr/bin:/bin" bash scripts/smoke/binary.sh unpacked/gnost "$VERSION"
fi
