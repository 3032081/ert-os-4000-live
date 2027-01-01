"""Exercise the actual files template with synthetic same-origin storage only."""
from pathlib import Path
from playwright.sync_api import sync_playwright

html = (Path(__file__).resolve().parents[1] / 'index.html').read_text(encoding='utf8')
start = html.index('    const list = getSavedFiles();', html.index('💾 الملفات المحفوظة وأرشيف المسوحات الميدانية'))
template = html[start:html.index("  } else if(id === 'settings'){", start)]
getter = next(line for line in html.splitlines() if line.startswith('function getSavedFiles(){'))
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    ctx = browser.new_context()
    ctx.route('**/*', lambda r: r.fulfill(content_type='text/html', body='<main></main>'))
    page, other = ctx.new_page(), ctx.new_page()
    for tab in (page, other):
        tab.goto('https://archive.invalid/')
    def write(names):
        other.evaluate("""names => localStorage.setItem('ert_os_saved_files_v1',
          JSON.stringify(Array.from(names, name=>({name}))))""", names)
    write('AB')
    page.add_script_tag(content="""
const PRIV={box:()=>''}, userKey=x=>x, cleanTxt=x=>x, suggestSaveName=()=>'',
      b=document.querySelector('main'), actions=[];
GETTER
function openModal(id){
TEMPLATE
}
openModal('files');
for(const btn of b.querySelectorAll('tbody button')){
  const name=btn.getAttribute('onclick').split('(')[0];
  window[name]=i=>actions.push(getSavedFiles()[i]?.name);
}
""".replace('GETTER', getter).replace('TEMPLATE', template))
    row = page.locator('tbody tr').nth(1)
    buttons = row.locator('button')
    assert buttons.count() >= 10
    for n in range(buttons.count()):
        write('AB')
        page.evaluate("openModal('files')")
        write('CAB')
        buttons.nth(n).click()
        assert page.evaluate('actions.length') == 0, n
        assert 'A' in row.locator('td').first.inner_text()
    buttons.first.click()
    assert page.evaluate('actions') == ['A']
    browser.close()
