#!/usr/bin/env python3
"""Check imports among the project layers follow the declared dependency order."""
from pathlib import Path
import re
import sys
from check_placeholders import code_only

root = Path(__file__).resolve().parents[2]
layers = ['Foundation', 'Spec', 'Ref', 'Trec', 'Tfine', 'CMIR', 'Extract', 'Sim', 'Tests', 'Proofs']
failed = False
for source in sorted((root / 'CordialMiners').rglob('*.lean')):
    parts = source.relative_to(root / 'CordialMiners').parts
    if parts[0] not in layers:
        print(f'{source.relative_to(root)}: unknown project layer')
        failed = True
        continue
    for match in re.finditer(r'\bimport[ \t]+([^\n]+)', code_only(source.read_text()), re.MULTILINE):
        for module in match.group(1).split():
            if module == 'CordialMiners':
                print(f'{source.relative_to(root)}: invalid root import {module}')
                failed = True
                continue
            if not module.startswith('CordialMiners.'):
                continue
            layer = module.split('.')[1]
            if layer not in layers or layers.index(layer) > layers.index(parts[0]):
                print(f'{source.relative_to(root)}: invalid import {module}')
                failed = True
sys.exit(failed)
