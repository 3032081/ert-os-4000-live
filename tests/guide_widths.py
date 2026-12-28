from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf8')
q = 'function arrayQuads' + html.split('function arrayQuads',1)[1].split('\n}',1)[0] + '\n}'
d = 'const DIST =' + html.split('const ARR_GUIDE = (() => {')[1].split('const DIST =',1)[1].split('  const distHtml')[0]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.evaluate("()=>{\n"+q+"\n"+d+"""\nconst _quads={},medianDepth=()=>1,spM=()=>1,S={},document={documentElement:{lang:'en'}};
for(const count of [8,16,32,64]){
 S.count=count;
 for(const k of ['dipole','schlum','pole_dipole']){
 const expected=[...new Set(arrayQuads(k,count).map(q=>Math.abs(q.m-q.n)))].filter(n=>n>1);
 const got=dist(k).wide;
 if(JSON.stringify(got)!==JSON.stringify(expected)) throw Error(k+count);
 }
}
S.count=8;
if(dist('wenner').mov[0].includes('3a'))throw Error('wenner');
    }""")
    browser.close()
