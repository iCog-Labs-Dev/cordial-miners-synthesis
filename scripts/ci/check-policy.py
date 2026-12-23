#!/usr/bin/env python3
"""Conservative source policy for the initially empty specification layer."""
from pathlib import Path
import re
import sys
from check_placeholders import code_only

root = Path(__file__).resolve().parents[2]
failed = False
# This deliberately rejects all definitions, including mathematical ones, until
# a reviewed specification policy can distinguish them from executable code.
for path in sorted((root / 'CordialMiners' / 'Spec').rglob('*.lean')):
    source = code_only(path.read_text(encoding='utf-8'))
    for match in re.finditer(r'\b(def|abbrev|opaque|instance|inductive|structure|class|mutual|partial|unsafe|extern|implemented_by|elab|macro|syntax|run_cmd|initialize)\b', source):
        print(f'{path.relative_to(root)}:{source.count(chr(10), 0, match.start()) + 1}: specification declaration requires review: {match.group()}')
        failed = True
sys.exit(failed)
