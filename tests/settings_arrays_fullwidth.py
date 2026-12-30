from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, height, lang in [(1440, 960, 'ar'), (390, 844, 'en')]:
        p = browser.new_page(viewport=dict(width=width, height=height), offline=True)
        p.goto((Path(__file__).resolve().parents[1] / 'index.html').as_uri())
        p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
        p.evaluate("lang => {enterApp('new_gps'); setLanguage(lang)}", lang)
        p.wait_for_function('_entered')
        p.set_default_timeout(8000)

        p.evaluate("openSettings('arrays')")
        grid = p.locator('#modalBody .ag-grid')
        grid.wait_for()
        keys = p.evaluate('ARR_GUIDE.keys')
        assert len(set(keys)) == 10
        assert grid.locator('canvas[data-ag]').evaluate_all('els=>els.map(e=>e.dataset.ag)') == keys
        assert grid.evaluate("""g=>{
            const box=g.getBoundingClientRect(), parent=g.parentElement;
            const s=getComputedStyle(parent);
            const inner=parent.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight);
            const cards=Array.from(g.children,c=>c.getBoundingClientRect());
            return Math.abs(box.width-inner)<2 && cards.every((b,i)=>
                Math.abs(b.width-box.width)<2 && (!i || cards[i-1].bottom<=b.top+1));
        }""")
        spacing=p.evaluate('spM()')
        for key in keys:
            card=grid.locator('.ag-c').filter(has=p.locator(f'canvas[data-ag="{key}"]'))
            card.locator('canvas').evaluate("c=>c.scrollIntoView({block:'center',behavior:'instant'})")
            trace=card.locator('.ag-trace')
            trace.locator('.ag-tr-row').first.wait_for(state='attached')
            lengths=trace.locator('.ag-len').all_text_contents()
            assert len(lengths)==4
            for n,label in enumerate(lengths,1):
                name,value=label.split('=')
                assert name.strip()==('a' if n==1 else f'{n}a')
                assert abs(float(value.split()[0])-n*spacing)<.006
            assert trace.locator('.ag-tr-fix').inner_text().strip()
            assert all(c in trace.locator('.ag-tr-row').first.text_content() for c in 'ABMN'),key
            eq=card.locator('.ag-law-eq').all_text_contents()
            assert len(eq)==2 and 'ρa = K' in eq[0] and 'ΔV / I' in eq[0] and 'K =' in eq[1],key
            if key in ('wenner','wenner_beta','wenner_gamma'):
                assert {'wenner':'2πa','wenner_beta':'6πa','wenner_gamma':'3πa'}[key] in eq[1]
            if key=='wenner':
                trace.locator('.ag-tr-row').nth(1).wait_for(state='attached')
                assert trace.locator('[data-tri="0"]').count()==1
            print(lang,key,eq[1],lengths)
        p.close()
    browser.close()
