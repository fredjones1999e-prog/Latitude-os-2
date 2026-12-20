#!/usr/bin/env bash
# Fast static checks; these do not replace an ISO build or hardware testing.
set -Eeuo pipefail
cd "$(dirname "$0")/.."

python3 - <<'PY'
import ast
import configparser
import pathlib
import xml.etree.ElementTree as ET

root = pathlib.Path('.')
errors = []

for path in sorted((root / 'apps').glob('*.py')):
    try:
        ast.parse(path.read_text(encoding='utf-8'), filename=str(path))
        print('Python syntax OK:', path)
    except SyntaxError as exc:
        errors.append(f'{path}: {exc}')

for path in sorted([*root.rglob('*.xml'), *root.rglob('*.svg')]):
    try:
        ET.parse(path)
        print('XML syntax OK:', path)
    except ET.ParseError as exc:
        errors.append(f'{path}: {exc}')

for path in sorted((root / 'config/includes.chroot/usr/share/applications').glob('*.desktop')):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    try:
        parser.read(path, encoding='utf-8')
        if not parser.has_section('Desktop Entry'):
            raise ValueError('missing [Desktop Entry] section')
        section = parser['Desktop Entry']
        for key in ('Type', 'Name'):
            if not section.get(key, '').strip():
                raise ValueError(f'missing {key}')
        if not section.get('NoDisplay', '').lower() == 'true' and not section.get('Exec', '').strip():
            raise ValueError('visible application entry is missing Exec')
        if section.get('Type') != 'Application':
            raise ValueError('Type must be Application')
        print('Desktop entry OK:', path)
    except Exception as exc:
        errors.append(f'{path}: {exc}')

# The image receives an exact copy of every app source file, including shared helpers.
image_apps = root / 'config/includes.chroot/opt/latitude-os2/apps'
for path in sorted((root / 'apps').glob('*.py')):
    target = image_apps / path.name
    if not target.exists() or target.read_bytes() != path.read_bytes():
        errors.append(f'{path}: missing or stale image copy at {target}')

# All app launch wrappers must be syntactically valid shell programs.
import subprocess
for path in sorted((root / 'config/includes.chroot/usr/local/bin').glob('latitude-*')):
    if path.is_file():
        result = subprocess.run(['sh', '-n', str(path)], capture_output=True, text=True)
        if result.returncode:
            errors.append(f'{path}: {result.stderr.strip()}')

# Release documentation in the live image must match its source counterpart.
image_docs = root / 'config/includes.chroot/usr/share/doc/latitude-os-2'
for path in sorted((root / 'docs').glob('*.md')):
    target = image_docs / path.name
    if not target.exists() or target.read_bytes() != path.read_bytes():
        errors.append(f'{path}: missing or stale live-image copy at {target}')
readme_target = image_docs / 'README.md'
if not readme_target.exists() or readme_target.read_bytes() != (root / 'README.md').read_bytes():
    errors.append(f'README.md: missing or stale live-image copy at {readme_target}')

# Source icons must be present in the image's hicolor icon theme.
image_icons = root / 'config/includes.chroot/usr/share/icons/hicolor/scalable/apps'
for path in sorted((root / 'assets/icons').glob('*.svg')):
    target = image_icons / path.name
    if not target.exists() or target.read_bytes() != path.read_bytes():
        errors.append(f'{path}: missing or stale image icon at {target}')

if errors:
    print('\nVALIDATION ERRORS:', file=__import__('sys').stderr)
    for error in errors:
        print(' -', error, file=__import__('sys').stderr)
    raise SystemExit(1)
PY

for script in build.sh prepare-build.sh install-apps.sh scripts/*.sh; do
  bash -n "$script"
done
for script in auto/config config/hooks/live/*.hook.chroot; do
  sh -n "$script"
done
printf '\nAll static project checks passed. GUI runtime, installer, ISO boot and hardware still require testing.\n'
