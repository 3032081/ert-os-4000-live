from pathlib import Path
from playwright.sync_api import sync_playwright

keys = ["التحكم","حذف","إغلاق","فهرس الكتاب","رجوع للفهرس","شرح طرق المسح","الملفات والحفظ","الأماكن المحفوظة","الصفحة الرئيسية","إلغاء","حفظ","الاتصالات","الإعدادات","عنا"]
expected = {
    "hi": [
        "नियंत्रण",
        "हटाएँ",
        "बंद करें",
        "पुस्तक की विषय सूची",
        "विषय सूची पर लौटें",
        "सर्वेक्षण विधियों की मार्गदर्शिका",
        "फ़ाइलें और सहेजना",
        "सहेजे गए स्थान",
        "मुख्य पृष्ठ",
        "रद्द करें",
        "सहेजें",
        "संचार",
        "सेटिंग्स",
        "परिचय"
    ],
    "th": [
        "การควบคุม",
        "ลบ",
        "ปิด",
        "สารบัญหนังสือ",
        "กลับไปที่สารบัญ",
        "คู่มือวิธีสำรวจ",
        "ไฟล์และการบันทึก",
        "สถานที่ที่บันทึกไว้",
        "หน้าหลัก",
        "ยกเลิก",
        "บันทึก",
        "การสื่อสาร",
        "การตั้งค่า",
        "เกี่ยวกับเรา"
    ],
    "fa": [
        "کنترل",
        "حذف",
        "بستن",
        "فهرست کتاب",
        "بازگشت به فهرست",
        "راهنمای روش‌های برداشت",
        "فایل‌ها و ذخیره‌سازی",
        "مکان‌های ذخیره‌شده",
        "صفحهٔ اصلی",
        "لغو",
        "ذخیره",
        "ارتباطات",
        "تنظیمات",
        "دربارهٔ ما"
    ],
    "ur": [
        "کنٹرول",
        "حذف کریں",
        "بند کریں",
        "کتاب کے مندرجات",
        "فہرست پر واپس جائیں",
        "سروے کے طریقوں کی رہنمائی",
        "فائلیں اور محفوظ کرنا",
        "محفوظ مقامات",
        "مرکزی صفحہ",
        "منسوخ کریں",
        "محفوظ کریں",
        "مواصلات",
        "ترتیبات",
        "ہمارے بارے میں"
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
            page.evaluate("l=>{setLanguage(l);openSettings('home')}", lang)
            page.wait_for_timeout(350)
            assert page.evaluate("document.documentElement.dir") == ("rtl" if lang in ("fa","ur") else "ltr")
            assert page.evaluate("ks=>ks.map(k=>L10N.tx(k))", keys) == labels, (w,lang)
            body = page.locator("#modalBody")
            assert body.is_visible()
            assert body.evaluate("b=>b.scrollWidth<=b.clientWidth+4"), (w,lang)
            page.evaluate("closeModal(true)")
    browser.close()
