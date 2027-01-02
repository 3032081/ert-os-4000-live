"""Step 3: the pictures in one file of the program: python3 tools/icons3d/build.py IN OUT
All three steps, after a drawing was added or changed: extract.py IN; render.py IN OUT; build.py IN OUT"""
import base64, json, pathlib, sys
I, O = map(pathlib.Path, sys.argv[1:3]); M = json.loads((I / 'map.json').read_text()); N = sorted(set(M.values()), key=lambda n: int(n[1:]))
t = '// Made by tools/icons3d from the drawings of index.html (EMO_ICO, SET_ICO, WORK_ICO, OP_ICO): do not edit by hand\nwindow.ICON3D = (() => { const P = {\n' + ',\n'.join(f"{n}:'{base64.b64encode((O / (n + '.webp')).read_bytes()).decode()}'" for n in N) + '\n}, M = ' + json.dumps(M, ensure_ascii=False) + ';\nreturn k => M[k] ? "data:image/webp;base64," + P[M[k]] : ""; })();\n'
(pathlib.Path(__file__).resolve().parents[2] / 'manuals/icons3d.js').write_text(t); print(len(t))
