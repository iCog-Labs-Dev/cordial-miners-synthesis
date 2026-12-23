#!/usr/bin/env python3
"""Require provenance headers for generated target and simulator artifacts."""
from pathlib import Path
import re
import sys

root = Path(__file__).resolve().parents[2]
fields = ('source-artifact', 'source-digest', 'generator', 'proof-status', 'trusted-boundary')
failed = False
# README files document directories; every other file in these output trees is
# considered an artifact and must have metadata in its first 20 lines.
for directory in ('targets', 'simulator'):
    base = root / directory
    if not base.exists():
        continue
    for path in sorted(p for p in base.rglob('*') if p.is_file() and p.name != 'README.md'):
        try:
            header = '\n'.join(path.read_text(encoding='utf-8').splitlines()[:20])
        except (UnicodeError, OSError):
            print(f'{path.relative_to(root)}: artifact must be UTF-8 with a metadata header')
            failed = True
            continue
        for field in fields:
            if not re.search(r'^[ \t]*(?://|#|--|;|/\*|\*)[ \t]*' + re.escape(field) + r':[ \t]*[^\s]+', header, re.MULTILINE):
                print(f'{path.relative_to(root)}: missing {field} header')
                failed = True
sys.exit(failed)
