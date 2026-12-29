from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    from urllib.parse import urlsplit,parse_qs
    msg="بلاغ + & # ? % = 🧭\nسطر ثانٍ / <test>"
    for lang in ['ar','en']:
        page.evaluate("l=>{setLanguage(l);openModal('about')}",lang)
        for mode in ['wa1','wa2','email','both','blank']:
            urls=page.evaluate("""([mode,msg])=>{
                const urls=[],w={open:u=>urls.push(u),location:{set href(u){urls.push(u)}}};
                document.getElementById('fbSender').value='اسم & +';
                document.getElementById('fbMessage').value=mode==='blank'?'  ':msg;
                Function('window','navigator','setTimeout','setStatus','return ('+submitAboutFeedback.toString()+')')(
                    w,{platform:'test'},fn=>fn(),()=>{})(mode);
                return urls;
            }""",[mode,msg])
            assert len(urls)==dict(both=2,blank=0).get(mode,1)
            for idx,url in enumerate(urls):
                u=urlsplit(url)
                params=parse_qs(u.query)
                mail=mode=='email' or idx==1
                assert not u.fragment
                assert (u.scheme=='mailto' and 'subject' in params) if mail else (u.scheme=='https' and u.hostname=='wa.me')
                body=params['body' if mail else 'text'][0]
                assert body.endswith(msg) and 'اسم & +' in body
        page.evaluate("closeModal(true)")
    browser.close()
