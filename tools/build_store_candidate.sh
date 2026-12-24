#!/bin/sh
# Local build only, never login, push, contact a VM, run or deploy this image.
set -eu
[ "$#" -eq 1 ] || { printf '%s\n' 'usage: build_store_candidate.sh EXACT_COMMIT' >&2; exit 2; }
cd "$(dirname "$0")/.."
PYTHONDONTWRITEBYTECODE=1 python3 -B tools/store_release_gate.py --commit "$1" >/dev/null
command -v docker >/dev/null 2>&1 || { printf '%s\n' 'BLOCKED: no already available Docker builder; no install or daemon changes authorized' >&2; exit 3; }
# Never uses the proposed GHCR name as a local output tag.
docker build --platform linux/amd64 --build-arg BUILD_VERSION=0.4.127.1 \
  --build-arg BUILD_ARCH=amd64 --build-arg SOURCE_REVISION="$1" \
  --build-arg CHANNEL= --tag "tessera-private-candidate:$1" screen_manager
# This recipe does not certify startup, health, arm64 or publication.
