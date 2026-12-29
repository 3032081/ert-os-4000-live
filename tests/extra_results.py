from pathlib import Path
from playwright.sync_api import sync_playwright

keys = ["📈 المنحنيات","⚡ مقاومة الأقطاب","📊 مقطع 2D","🧊 مجسم 3D","جدول القياسات","المقاومة","الخطأ%","مقاومة التلامس","مسح ميداني","المقطع الجيوفيزيائي ثنائي الأبعاد (2D Tomographic Section)","أعلى مقاومة (Max ρa)","أقل مقاومة (Min ρa)","متوسط المقاومة","جودة الأقطاب / RMS","تحليل العمق والمجسم ثلاثي الأبعاد:"]
expected = {
  "hi": [
    "📈 वक्र",
    "⚡ इलेक्ट्रोड प्रतिरोध",
    "📊 2D खंड",
    "🧊 3D मॉडल",
    "मापन तालिका",
    "प्रतिरोध",
    "त्रुटि %",
    "संपर्क प्रतिरोध",
    "क्षेत्र सर्वेक्षण",
    "2D भूभौतिकीय खंड",
    "अधिकतम आभासी प्रतिरोधकता (Max ρa)",
    "न्यूनतम आभासी प्रतिरोधकता (Min ρa)",
    "औसत प्रतिरोधकता",
    "इलेक्ट्रोड की गुणवत्ता / RMS",
    "गहराई का विश्लेषण और 3D मॉडल:"
  ],
  "th": [
    "📈 เส้นโค้ง",
    "⚡ ความต้านทานของขั้วไฟฟ้า",
    "📊 ภาพตัด 2D",
    "🧊 แบบจำลอง 3D",
    "ตารางค่าที่วัดได้",
    "ความต้านทาน",
    "ความคลาดเคลื่อน %",
    "ความต้านทานสัมผัส",
    "การสำรวจภาคสนาม",
    "ภาพตัดทางธรณีฟิสิกส์ 2D",
    "สภาพต้านทานไฟฟ้าปรากฏสูงสุด (Max ρa)",
    "สภาพต้านทานไฟฟ้าปรากฏต่ำสุด (Min ρa)",
    "สภาพต้านทานไฟฟ้าเฉลี่ย",
    "คุณภาพขั้วไฟฟ้า / RMS",
    "การวิเคราะห์ความลึกและแบบจำลอง 3D:"
  ],
  "fa": [
    "📈 منحنی‌ها",
    "⚡ مقاومت الکترودها",
    "📊 مقطع دوبعدی",
    "🧊 مدل سه‌بعدی",
    "جدول اندازه‌گیری‌ها",
    "مقاومت",
    "خطا %",
    "مقاومت تماسی",
    "برداشت میدانی",
    "مقطع ژئوفیزیکی دوبعدی",
    "بیشترین مقاومت ویژهٔ ظاهری (Max ρa)",
    "کمترین مقاومت ویژهٔ ظاهری (Min ρa)",
    "میانگین مقاومت ویژه",
    "کیفیت الکترودها / RMS",
    "تحلیل عمق و مدل سه‌بعدی:"
  ],
  "ur": [
    "📈 منحنیات",
    "⚡ الیکٹروڈ کی مزاحمت",
    "📊 دو جہتی مقطع",
    "🧊 سہ جہتی ماڈل",
    "پیمائشوں کا جدول",
    "مزاحمت",
    "غلطی %",
    "رابطے کی مزاحمت",
    "میدانی سروے",
    "دو جہتی ارضی طبیعیاتی مقطع",
    "زیادہ سے زیادہ ظاہری مخصوص مزاحمت (Max ρa)",
    "کم سے کم ظاہری مخصوص مزاحمت (Min ρa)",
    "اوسط مخصوص مزاحمت",
    "الیکٹروڈ کا معیار / RMS",
    "گہرائی کا تجزیہ اور سہ جہتی ماڈل:"
  ],
  "ar": [
    "📈 المنحنيات",
    "⚡ مقاومة الأقطاب",
    "📊 مقطع ثنائي الأبعاد",
    "🧊 مجسم ثلاثي الأبعاد",
    "جدول القياسات",
    "المقاومة",
    "الخطأ%",
    "مقاومة التلامس",
    "مسح ميداني",
    "المقطع الجيوفيزيائي ثنائي الأبعاد",
    "أعلى مقاومة",
    "أقل مقاومة",
    "متوسط المقاومة",
    "جودة الأقطاب / متوسط الخطأ",
    "تحليل العمق والمجسم ثلاثي الأبعاد:"
  ],
  "en": [
    "📈 Curves",
    "⚡ Electrode resistance",
    "📊 2D section",
    "🧊 3D model",
    "Readings table",
    "Resistance",
    "Error%",
    "Contact resistance",
    "Field survey",
    "2D geophysical section",
    "Highest resistivity (Max ρa)",
    "Lowest resistivity (Min ρa)",
    "Average resistivity",
    "Electrode quality / RMS",
    "Depth analysis and 3D model:"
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
            page.evaluate("l=>{setLanguage(l);openSettings('tools')}", lang)
            page.wait_for_timeout(350)
            assert page.evaluate("document.documentElement.dir") == ("rtl" if lang in ("fa","ur","ar") else "ltr")
            actual = page.evaluate("ks=>ks.map(k=>L10N.tx(k))", keys)
            assert actual == labels, (w,lang,actual)
            body = page.locator("#modalBody")
            assert body.is_visible()
            assert body.evaluate("b=>b.scrollWidth<=b.clientWidth+4"), (w,lang)
            page.evaluate("closeModal(true)")
    browser.close()
