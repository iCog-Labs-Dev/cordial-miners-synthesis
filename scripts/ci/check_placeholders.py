#!/usr/bin/env python3
"""Reject Lean proof placeholders and unregistered axiom declarations."""
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
registry = tomllib.loads((ROOT / 'artifacts/reports/theorem_status.toml').read_text())
# Each exception must name an exact Lean declaration and explain its boundary.
allowed = {(entry['path'], entry['declaration']) for entry in registry.get('trusted_boundary', [])
           if entry.get('path') and entry.get('declaration') and entry.get('reason')}

def code_only(text):
    """Erase comments and strings while preserving line numbers; handle nested comments."""
    out = list(text)
    i = 0
    depth = 0
    string = False
    while i < len(text):
        if depth:
            if text.startswith('/-', i):
                out[i:i+2] = '  '; depth += 1; i += 2
            elif text.startswith('-/', i):
                out[i:i+2] = '  '; depth -= 1; i += 2
            else:
                if text[i] != '\n': out[i] = ' '
                i += 1
        elif string:
            if text[i] == '\\' and i + 1 < len(text):
                out[i] = ' '
                if text[i+1] != '\n': out[i+1] = ' '
                i += 2
            elif text[i] == '"':
                out[i] = ' '; string = False; i += 1
            else:
                if text[i] != '\n': out[i] = ' '
                i += 1
        elif text.startswith('--', i):
            end = text.find('\n', i)
            if end < 0: end = len(text)
            out[i:end] = ' ' * (end-i); i = end
        elif text.startswith('/-', i):
            out[i:i+2] = '  '; depth = 1; i += 2
        elif text[i] == '"':
            out[i] = ' '; string = True; i += 1
        else:
            i += 1
    return ''.join(out)

def main():
    failed = False
    for path in sorted(ROOT.rglob('*.lean')):
        if any(part in {'.lake', '.git'} for part in path.relative_to(ROOT).parts): continue
        text = code_only(path.read_text(encoding='utf-8'))
        for match in re.finditer(r'\b(sorry|admit|axiom)\b', text):
            token = match.group()
            if token == 'axiom':
                declaration = re.match(r'\s+([\w.]+)', text[match.end():])
                if declaration and (str(path.relative_to(ROOT)), declaration.group(1)) in allowed: continue
            print(f'{path.relative_to(ROOT)}:{text.count(chr(10), 0, match.start())+1}: forbidden {token}')
            failed = True
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
