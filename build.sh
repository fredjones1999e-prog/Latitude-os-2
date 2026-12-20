#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ "${EUID}" -ne 0 ]]; then
  echo "Run with sudo: sudo ./build.sh" >&2
  exit 1
fi
for tool in lb xorriso debootstrap mksquashfs; do
  if ! command -v "$tool" >/dev/null 2>&1; then
    echo "Missing build dependency: $tool" >&2
    echo "Install with: apt update && apt install live-build debootstrap xorriso squashfs-tools" >&2
    exit 2
  fi
done
if [[ ! -f auto/config ]]; then echo "Missing live-build configuration." >&2; exit 3; fi
chmod +x auto/config config/hooks/live/*.hook.chroot
lb clean --purge || true
lb config
lb build
ISO=$(find . -maxdepth 1 -type f -name '*.iso' -print -quit)
if [[ -n "$ISO" ]]; then
  sha256sum "$ISO" > "$ISO.sha256"
  echo "Build complete: $ISO"
else
  echo "Build ended without an ISO file. Review live-build output above." >&2
  exit 4
fi
