#!/usr/bin/env python3
"""Automated 22-language I18N & L10N audit for ERT OS 4000 (index.html)."""
import json
import re
import sys
from pathlib import Path

LANGS = ['ar','en','fr','es','de','tr','ru','zh','ja','ko','pt','it','nl','pl','id','uk','vi','el','hi','th','fa','ur']
RTL = {'ar', 'fa', 'ur'}
ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / 'index.html'

def parse_object_block(block):
    out = {}
    for km in re.finditer(r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*('(?:\\.|[^'])*'|\"(?:\\.|[^\"])*\")", block):
        out[km.group(1)] = km.group(2)[1:-1]
    return out

def main():
    txt = INDEX.read_text(encoding='utf-8')
    m = re.search(r'const\s+I18N\s*=\s*\{', txt)
    if not m:
        print('ERROR: I18N object not found')
        return 1
    start = m.start()
    depth = 0; end = start; in_str = None; esc = False
    for i in range(start, len(txt)):
        ch = txt[i]
        if in_str:
            if esc: esc = False
            elif ch == '\\': esc = True
            elif ch == in_str: in_str = None
        else:
            if ch in ("'", '"', '`'): in_str = ch
            elif ch == '{': depth += 1
            elif ch == '}':
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
    block = txt[start:end]
    lang_keys = {}
    for lm in re.finditer(r'^\s{0,6}(?:[\'"])?([a-z]{2})(?:[\'"])?\s*:\s*\{([^{}]*)\}', block, re.M):
        lang_keys[lm.group(1)] = set(parse_object_block(lm.group(2)).keys())

    # Merge Object.assign(I18N.xx, {...})
    for am in re.finditer(r'Object\.assign\(I18N\.([a-z]{2})\s*,\s*(\{[\s\S]*?\})\);', txt):
        code, obj_str = am.group(1), am.group(2)
        try:
            data = json.loads(obj_str)
            lang_keys.setdefault(code, set()).update(data.keys())
        except Exception as e:
            print(f'ERROR parsing Object.assign(I18N.{code}): {e}')
            return 1

    ar_keys = lang_keys.get('ar', set())
    failed = False
    print(f'Reference ar core I18N keys: {len(ar_keys)}')
    for code in LANGS:
        ks = lang_keys.get(code)
        if ks is None:
            print(f'  FAIL [{code}] missing from I18N')
            failed = True
            continue
        miss = sorted(ar_keys - ks)
        if miss:
            print(f'  FAIL [{code}] missing {len(miss)}: {miss}')
            failed = True
        else:
            print(f'  PASS [{code}] {len(ar_keys)}/{len(ar_keys)} core keys')

    # Check Arabic character leaks in non-RTL late override blocks
    lines = txt.splitlines()
    cur = None
    leaks = 0
    for idx, line in enumerate(lines[55800:], start=55801):
        ml = re.match(r'^\s*"([a-z]{2})"\s*:\s*\{', line)
        if ml:
            cur = ml.group(1)
            continue
        if cur and cur not in RTL and re.search(r'[\u0600-\u06FF]', line):
            print(f'  LEAK [{cur}] L{idx}: {line.strip()[:100]}')
            leaks += 1
    if leaks:
        print(f'FAIL: {leaks} Arabic leak(s) in non-RTL late override blocks')
        failed = True
    else:
        print('PASS: 0 Arabic leaks in non-RTL late override blocks')

    return 1 if failed else 0

if __name__ == '__main__':
    sys.exit(main())
