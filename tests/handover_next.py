from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
doc=(root/'docs/handover-next.md').read_text(encoding='utf8')
lines=(root/'index.html').read_text(encoding='utf8').splitlines()
items=re.findall(r'\[(\w+)\]\(../index\.html#L(\d+)\)',doc)
assert len(set(items))==13
for name,num in items:
    assert 'function '+name+'(' in lines[int(num)-1],name
for term in ['Arduino','ESP32','IP','SP','Cross-hole']:
    assert term in doc
