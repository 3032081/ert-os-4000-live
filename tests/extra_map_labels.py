from pathlib import Path
from playwright.sync_api import sync_playwright

keys = ["نوع الخريطة الافتراضي:","شفافية الخريطة (%):","إحداثيات GPS","🔄 قلب الخريطة","👆 اختر من الخريطة","⏷ توسيع الخريطة","📍 على الخريطة","🗑️ مسح كاش الخرائط"]
expected = {
  "hi": [
    "डिफ़ॉल्ट मानचित्र प्रकार:",
    "मानचित्र की पारदर्शिता (%):",
    "GPS निर्देशांक",
    "🔄 मानचित्र पलटें",
    "👆 मानचित्र पर चुनें",
    "⏷ मानचित्र बड़ा करें",
    "📍 मानचित्र पर",
    "🗑️ मानचित्र कैश साफ़ करें"
  ],
  "th": [
    "ชนิดแผนที่เริ่มต้น:",
    "ความโปร่งใสของแผนที่ (%):",
    "พิกัด GPS",
    "🔄 พลิกแผนที่",
    "👆 เลือกบนแผนที่",
    "⏷ ขยายแผนที่",
    "📍 บนแผนที่",
    "🗑️ ล้างแคชแผนที่"
  ],
  "fa": [
    "نوع پیش‌فرض نقشه:",
    "شفافیت نقشه (%):",
    "مختصات GPS",
    "🔄 برگرداندن نقشه",
    "👆 انتخاب روی نقشه",
    "⏷ بزرگ کردن نقشه",
    "📍 روی نقشه",
    "🗑️ پاک کردن حافظهٔ پنهان نقشه‌ها"
  ],
  "ur": [
    "نقشے کی طے شدہ قسم:",
    "نقشے کی شفافیت (%):",
    "GPS کے نقاط",
    "🔄 نقشہ پلٹیں",
    "👆 نقشے پر منتخب کریں",
    "⏷ نقشہ بڑا کریں",
    "📍 نقشے پر",
    "🗑️ نقشوں کی کیش صاف کریں"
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
            page.evaluate("l=>{setLanguage(l);openSettings('maps')}", lang)
            page.wait_for_timeout(350)
            assert page.evaluate("document.documentElement.dir") == ("rtl" if lang in ("fa","ur") else "ltr")
            assert page.evaluate("ks=>ks.map(k=>L10N.tx(k))", keys) == labels, (w,lang)
            body = page.locator("#modalBody")
            assert body.is_visible()
            assert body.evaluate("b=>b.scrollWidth<=b.clientWidth+4"), (w,lang)
            page.evaluate("closeModal(true)")
    browser.close()
