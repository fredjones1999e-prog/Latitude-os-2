#!/usr/bin/env bash
set -euo pipefail
if [[ "${EUID}" -ne 0 ]]; then
  echo "Run this on a Debian 13 amd64 build machine with: sudo ./prepare-build.sh" >&2
  exit 1
fi
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y \
  live-build debootstrap xorriso squashfs-tools \
  dosfstools mtools grub-pc-bin grub-efi-amd64-bin \
  ca-certificates git rsync file isolinux syslinux-common syslinux-utils
printf '\nBuilder dependencies installed. Next run: sudo ./build.sh\n'
