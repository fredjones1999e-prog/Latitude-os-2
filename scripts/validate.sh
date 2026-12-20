#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import ast, pathlib, xml.etree.ElementTree as ET
root = pathlib.Path('.')
for path in (root / 'apps').glob('*.py'):
    ast.parse(path.read_text(encoding='utf-8'))
    print('Python syntax OK:', path)
for path in root.rglob('*.xml'):
    ET.parse(path)
    print('XML syntax OK:', path)
PY
bash -n build.sh prepare-build.sh install-apps.sh scripts/validate.sh
sh -n auto/config config/hooks/live/*.hook.chroot
printf '\nStatic project checks passed. These checks do not replace building or boot-testing the ISO.\n'
