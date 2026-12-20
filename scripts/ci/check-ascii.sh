#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
python3 - <<'PY'
from pathlib import Path
import sys
bad = False
for path in sorted(Path('CordialMiners').rglob('*.lean')) + [Path('CordialMiners.lean'), Path('lakefile.lean')]:
    for line, value in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        if not value.isascii():
            print(f'{path}:{line}: non-ASCII character')
            bad = True
sys.exit(bad)
PY
