#!/usr/bin/env bash
# Build the LATITUDE OS 2 Debian Live ISO. Run from the project root as root.
set -Eeuo pipefail
cd "$(dirname "$0")"

if [[ ${EUID} -ne 0 ]]; then
  echo "Run this script with sudo: sudo ./build.sh" >&2
  exit 1
fi

required=(lb xorriso debootstrap mksquashfs)
missing=()
for tool in "${required[@]}"; do
  command -v "$tool" >/dev/null 2>&1 || missing+=("$tool")
done
if ((${#missing[@]})); then
  printf 'Missing build tools: %s\n' "${missing[*]}" >&2
  echo "Run sudo ./prepare-build.sh first." >&2
  exit 2
fi

[[ -x auto/config ]] || chmod +x auto/config
[[ -f VERSION && -f config/package-lists/latitude-os.list.chroot ]] || {
  echo "Project structure is incomplete; VERSION or package list is missing." >&2
  exit 3
}

# Prevent a failed rebuild from accidentally leaving a stale ISO that looks successful.
find . -maxdepth 1 -type f \( -name '*.iso' -o -name '*.iso.sha256' \) -delete
chmod +x config/hooks/live/*.hook.chroot

printf '\n=== LATITUDE OS 2: CLEAN ===\n'
lb clean --purge || true
printf '\n=== LATITUDE OS 2: CONFIGURE ===\n'
lb config
printf '\n=== LATITUDE OS 2: BUILD ===\n'
lb build

mapfile -t images < <(find . -maxdepth 1 -type f -name '*.iso' -printf '%f\n' | sort)
if ((${#images[@]} != 1)); then
  echo "Expected exactly one ISO image; found ${#images[@]}." >&2
  exit 4
fi
iso="${images[0]}"
[[ -s "$iso" ]] || { echo "ISO output is empty." >&2; exit 5; }
sha256sum "$iso" > "$iso.sha256"
sha256sum -c "$iso.sha256"

if command -v xorriso >/dev/null 2>&1; then
  xorriso -indev "$iso" -pvd_info 2>&1 | sed -n '1,40p' || true
fi
printf '\nBuild complete: %s (%s bytes)\n' "$iso" "$(stat -c '%s' "$iso")"
printf 'Checksum: %s\n' "$iso.sha256"
