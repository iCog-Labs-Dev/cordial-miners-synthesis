#!/usr/bin/env python3
"""Reject Lean proof placeholders and unregistered axiom declarations."""
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
registry = tomllib.loads((ROOT / 'artifacts/reports/theorem_status.toml').read_text())
allowed = {(entry['path'], entry['declaration']) for entry in registry.get('trusted_boundary', [])
           if entry.get('path') and entry.get('declaration') and entry.get('reason')}


def code_only(text):
    """Erase comments and literal text, retaining interpolated expressions and lines."""
    out = list(text)
    n = len(text)

    def erase(start, end):
        for k in range(start, min(end, n)):
            if text[k] != '\n':
                out[k] = ' '

    def string(i, interpolated=False):
        erase(i, i + 1)
        i += 1
        while i < n:
            if text[i] == '\\':
                erase(i, i + 2)
                i += 2
            elif text[i] == '"':
                erase(i, i + 1)
                return i + 1
            elif interpolated and text.startswith('{{', i):
                erase(i, i + 2)
                i += 2
            elif interpolated and text[i] == '{':
                erase(i, i + 1)
                i = code(i + 1, True)
            else:
                erase(i, i + 1)
                i += 1
        return i

    def code(i, interpolation=False):
        depth = 0
        while i < n:
            if text.startswith('--', i):
                end = text.find('\n', i)
                end = n if end < 0 else end
                erase(i, end)
                i = end
            elif text.startswith('/-', i):
                start = i
                i += 2
                nesting = 1
                while i < n and nesting:
                    if text.startswith('/-', i):
                        nesting += 1
                        i += 2
                    elif text.startswith('-/', i):
                        nesting -= 1
                        i += 2
                    else:
                        i += 1
                erase(start, i)
            elif text[i] == "'":
                # A character literal is one character or one escape. Identifier
                # primes such as x' are not literals.
                match = re.match(r"'(?:\\(?:u[0-9a-fA-F]{4}|U[0-9a-fA-F]{8}|x[0-9a-fA-F]{2}|.)|[^\\'\n])'", text[i:])
                if match and (i == 0 or not (text[i-1].isalnum() or text[i-1] in "_'") ):
                    erase(i, i + len(match.group()))
                    i += len(match.group())
                else:
                    i += 1
            elif text[i] == '"':
                # Lean's interpolated string forms have an immediately preceding !.
                i = string(i, i > 0 and text[i-1] == '!')
            elif interpolation and text[i] == '{':
                depth += 1
                i += 1
            elif interpolation and text[i] == '}':
                if depth == 0:
                    erase(i, i + 1)
                    return i + 1
                depth -= 1
                i += 1
            else:
                i += 1
        return i

    code(0)
    return ''.join(out)


def main():
    failed = False
    for path in sorted(ROOT.rglob('*.lean')):
        if any(part in {'.lake', '.git'} for part in path.relative_to(ROOT).parts):
            continue
        text = code_only(path.read_text(encoding='utf-8'))
        for match in re.finditer(r'\b(sorry|admit|axiom)\b', text):
            token = match.group()
            if token == 'axiom':
                declaration = re.match(r'\s+(_root_\.[\w.]+)', text[match.end():])
                # Require an explicit root-qualified declaration, so the file's
                # namespace cannot alter the identity of a registered axiom.
                if declaration and (str(path.relative_to(ROOT)), declaration.group(1)[7:]) in allowed:
                    continue
            print(f'{path.relative_to(ROOT)}:{text.count(chr(10), 0, match.start())+1}: forbidden {token}')
            failed = True
    sys.exit(1 if failed else 0)

if __name__ == '__main__':
    main()
