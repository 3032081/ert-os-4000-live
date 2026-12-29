from pathlib import Path
from playwright.sync_api import sync_playwright

keys = ["خط","📍 بداية/نهاية","◀ خط يسار","خط يمين ▶","↪ بداية ونهاية","⤴ يسار الخط","يمين الخط ⤵","🔪 شريحة العمق","🔪 شريحة العمق:","العمق Z","الشفافية والعمق","💎 عزل الأهداف"]
expected = {
  "hi": [
    "रेखा",
    "📍 आरंभ / अंत",
    "◀ बाईं रेखा",
    "दाईं रेखा ▶",
    "↪ आरंभ और अंत",
    "⤴ रेखा के बाईं ओर",
    "रेखा के दाईं ओर ⤵",
    "🔪 गहराई का क्षैतिज खंड",
    "🔪 गहराई का क्षैतिज खंड:",
    "गहराई Z",
    "पारदर्शिता और गहराई",
    "💎 लक्ष्य अलग दिखाएँ"
  ],
  "th": [
    "แนวสำรวจ",
    "📍 จุดเริ่มต้น / จุดสิ้นสุด",
    "◀ แนวซ้าย",
    "แนวขวา ▶",
    "↪ จุดเริ่มต้นและจุดสิ้นสุด",
    "⤴ ด้านซ้ายของแนวสำรวจ",
    "ด้านขวาของแนวสำรวจ ⤵",
    "🔪 ภาพตัดตามระดับความลึก",
    "🔪 ภาพตัดตามระดับความลึก:",
    "ความลึก Z",
    "ความโปร่งใสและความลึก",
    "💎 แสดงเฉพาะเป้าหมาย"
  ],
  "fa": [
    "خط",
    "📍 آغاز / پایان",
    "◀ خط چپ",
    "خط راست ▶",
    "↪ آغاز و پایان",
    "⤴ سمت چپ خط",
    "سمت راست خط ⤵",
    "🔪 برش عمقی",
    "🔪 برش عمقی:",
    "عمق Z",
    "شفافیت و عمق",
    "💎 نمایش جداگانهٔ اهداف"
  ],
  "ur": [
    "لائن",
    "📍 آغاز / اختتام",
    "◀ بائیں لائن",
    "دائیں لائن ▶",
    "↪ آغاز اور اختتام",
    "⤴ لائن کے بائیں جانب",
    "لائن کے دائیں جانب ⤵",
    "🔪 گہرائی پر افقی مقطع",
    "🔪 گہرائی پر افقی مقطع:",
    "گہرائی Z",
    "شفافیت اور گہرائی",
    "💎 اہداف الگ دکھائیں"
  ],
  "ar": [
    "خط",
    "📍 بداية/نهاية",
    "◀ خط يسار",
    "خط يمين ▶",
    "↪ بداية ونهاية",
    "⤴ يسار الخط",
    "يمين الخط ⤵",
    "🔪 شريحة العمق",
    "🔪 شريحة العمق:",
    "العمق Z",
    "الشفافية والعمق",
    "💎 عزل الأهداف"
  ],
  "en": [
    "Line",
    "📍 Start / End",
    "◀ Line left",
    "Line right ▶",
    "↪ Start and end",
    "⤴ Left of line",
    "Right of line ⤵",
    "🔪 Depth slice",
    "🔪 Depth slice:",
    "Depth Z",
    "Transparency and depth",
    "💎 Isolate targets"
  ]
}
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    page.route("http**://**/*", lambda route: route.abort())
    page.goto((Path(__file__).resolve().parents[1] / "index.html").as_uri())
    page.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'", timeout=60000)
    page.evaluate("enterApp('new_gps')")
    for w,h in [(390,844),(1280,720)]:
        page.set_viewport_size({"width":w,"height":h})
        for lang, labels in expected.items():
            page.evaluate("l=>{setLanguage(l);openSettings('ctl')}", lang)
            page.wait_for_timeout(350)
            assert page.evaluate("document.documentElement.dir") == ("rtl" if lang in ("fa","ur","ar") else "ltr")
            assert page.evaluate("ks=>ks.map(k=>L10N.tx(k))", keys) == labels, (w,lang)
            body = page.locator("#modalBody")
            assert body.is_visible()
            assert body.evaluate("b=>b.scrollWidth<=b.clientWidth+4"), (w,lang)
            page.evaluate("closeModal(true)")
    browser.close()
