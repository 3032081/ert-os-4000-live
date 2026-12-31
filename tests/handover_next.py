from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
doc=(root/'docs/handover-next.md').read_text(encoding='utf8')
lines=(root/'index.html').read_text(encoding='utf8').splitlines()
items=re.findall(r'\[(\w+)\]\(../index\.html#L(\d+)\)',doc)
assert len(set(items))==13
for name,num in items:
    found=[i for i,l in enumerate(lines,1) if 'function '+name+'(' in l]
    assert found and min(abs(i-int(num)) for i in found)<=200,(name,num,found)  # the link opens near the function; every edit above moves the lines a little
for term in ['Arduino','ESP32','IP','SP','Cross-hole']:
    assert term in doc
