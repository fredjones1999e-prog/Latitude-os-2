#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
out=${1:-build-manifest.txt}
{
  echo 'LATITUDE OS 2 SOURCE MANIFEST'
  echo "Version: $(head -n 1 VERSION)"
  echo 'Base: Debian 13 Trixie'
  echo 'Architecture: amd64'
  echo "Generated (UTC): $(date -u +'%Y-%m-%dT%H:%M:%SZ')"
  echo "Git commit: $(git rev-parse HEAD 2>/dev/null || echo 'not a Git checkout')"
  echo
  echo 'Application sources:'
  find apps -maxdepth 1 -type f -name '*.py' -printf '%f\n' | sort
  echo
  echo 'Package lists:'
  find config/package-lists -maxdepth 1 -type f -printf '%f\n' | sort
} > "$out"
echo "Wrote $out"
