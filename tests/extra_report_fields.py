from pathlib import Path
from playwright.sync_api import sync_playwright

keys = ["اسم العميل (يُحفظ التقرير باسمه)","رقم الهاتف / واتساب العميل","اسم الموقع / المنطقة","المهندس / المشرف","بيانات إضافية (نوع التربة / رقم القطعة / عمق الحفر المستهدف...)","ملاحظات ميدانية إضافية أو توصيات خاصة...","👤 بيانات العميل والمشروع (قابلة للتعديل والإضافة لاحقاً)","🔄 تحديث المعاينة","ملاحظات إضافية:","رقم تقرير المحاكاة:","👤 اسم العميل:","📍 الموقع / المشروع:","👷 المهندس المشرف:","🧠 خلاصة التقرير:","توقيع المهندس المسؤول:","اعتماد العميل / المشرف:"]
expected = {
  "hi": [
    "ग्राहक का नाम (रिपोर्ट इसी नाम से सहेजी जाएगी)",
    "ग्राहक का फ़ोन / WhatsApp",
    "स्थल / क्षेत्र का नाम",
    "अभियंता / पर्यवेक्षक",
    "अतिरिक्त विवरण (मिट्टी का प्रकार / भूखंड संख्या / प्रस्तावित ड्रिलिंग गहराई...)",
    "अतिरिक्त स्थल टिप्पणियाँ या विशेष सुझाव...",
    "👤 ग्राहक और परियोजना का विवरण (बाद में बदल सकते हैं)",
    "🔄 पूर्वावलोकन ताज़ा करें",
    "अतिरिक्त टिप्पणियाँ:",
    "सिमुलेशन रिपोर्ट संख्या:",
    "👤 ग्राहक का नाम:",
    "📍 स्थल / परियोजना:",
    "👷 पर्यवेक्षक अभियंता:",
    "🧠 रिपोर्ट का सारांश:",
    "उत्तरदायी अभियंता के हस्ताक्षर:",
    "ग्राहक / पर्यवेक्षक की स्वीकृति:"
  ],
  "th": [
    "ชื่อลูกค้า (ใช้เป็นชื่อไฟล์รายงาน)",
    "โทรศัพท์ / WhatsApp ของลูกค้า",
    "ชื่อสถานที่ / พื้นที่",
    "วิศวกร / ผู้ควบคุมงาน",
    "ข้อมูลเพิ่มเติม (ชนิดดิน / เลขแปลง / ความลึกเป้าหมายในการเจาะ...)",
    "บันทึกภาคสนามเพิ่มเติมหรือข้อเสนอแนะเฉพาะ...",
    "👤 ข้อมูลลูกค้าและโครงการ (แก้ไขภายหลังได้)",
    "🔄 อัปเดตตัวอย่าง",
    "บันทึกเพิ่มเติม:",
    "เลขที่รายงานการจำลอง:",
    "👤 ชื่อลูกค้า:",
    "📍 สถานที่ / โครงการ:",
    "👷 วิศวกรผู้ควบคุมงาน:",
    "🧠 สรุปรายงาน:",
    "ลายมือชื่อวิศวกรผู้รับผิดชอบ:",
    "การอนุมัติของลูกค้า / ผู้ควบคุมงาน:"
  ],
  "fa": [
    "نام مشتری (گزارش با این نام ذخیره می‌شود)",
    "تلفن / واتساپ مشتری",
    "نام محل / منطقه",
    "مهندس / ناظر",
    "اطلاعات تکمیلی (نوع خاک / شماره قطعه / عمق هدف حفاری...)",
    "یادداشت‌های میدانی تکمیلی یا توصیه‌های ویژه...",
    "👤 مشخصات مشتری و پروژه (قابل ویرایش در آینده)",
    "🔄 به‌روزرسانی پیش‌نمایش",
    "یادداشت‌های تکمیلی:",
    "شماره گزارش شبیه‌سازی:",
    "👤 نام مشتری:",
    "📍 محل / پروژه:",
    "👷 مهندس ناظر:",
    "🧠 خلاصه گزارش:",
    "امضای مهندس مسئول:",
    "تأیید مشتری / ناظر:"
  ],
  "ur": [
    "کلائنٹ کا نام (رپورٹ اسی نام سے محفوظ ہوگی)",
    "کلائنٹ کا فون / واٹس ایپ",
    "مقام / علاقے کا نام",
    "انجینئر / نگران",
    "اضافی معلومات (مٹی کی قسم / پلاٹ نمبر / کھدائی کی مطلوبہ گہرائی...)",
    "اضافی میدانی نوٹس یا خصوصی سفارشات...",
    "👤 کلائنٹ اور منصوبے کی تفصیلات (بعد میں ترمیم ممکن ہے)",
    "🔄 پیش منظر تازہ کریں",
    "اضافی نوٹس:",
    "سیمولیشن رپورٹ نمبر:",
    "👤 کلائنٹ کا نام:",
    "📍 مقام / منصوبہ:",
    "👷 نگران انجینئر:",
    "🧠 رپورٹ کا خلاصہ:",
    "ذمہ دار انجینئر کے دستخط:",
    "کلائنٹ / نگران کی منظوری:"
  ],
  "ar": [
    "اسم العميل (يُحفظ التقرير باسمه)",
    "رقم الهاتف / واتساب العميل",
    "اسم الموقع / المنطقة",
    "المهندس / المشرف",
    "بيانات إضافية (نوع التربة / رقم القطعة / عمق الحفر المستهدف...)",
    "ملاحظات ميدانية إضافية أو توصيات خاصة...",
    "👤 بيانات العميل والمشروع (قابلة للتعديل والإضافة لاحقاً)",
    "🔄 تحديث المعاينة",
    "ملاحظات إضافية:",
    "رقم تقرير المحاكاة:",
    "👤 اسم العميل:",
    "📍 الموقع / المشروع:",
    "👷 المهندس المشرف:",
    "🧠 خلاصة التقرير:",
    "توقيع المهندس المسؤول:",
    "اعتماد العميل / المشرف:"
  ],
  "en": [
    "Client name (the report is saved under it)",
    "Client phone / WhatsApp",
    "Site / area name",
    "Engineer / supervisor",
    "Extra details (soil type / plot number / target drilling depth...)",
    "Extra field notes or special recommendations...",
    "👤 Client and project details (you can edit them later)",
    "🔄 Refresh preview",
    "Additional notes:",
    "Simulation report number:",
    "👤 Client name:",
    "📍 Site / project:",
    "👷 Supervising engineer:",
    "🧠 Report summary:",
    "Responsible engineer's signature:",
    "Client / supervisor approval:"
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
            page.evaluate("l=>{setLanguage(l);openModal('ai_report')}", lang)
            page.wait_for_timeout(350)
            assert page.evaluate("document.documentElement.dir") == ("rtl" if lang in ("fa","ur","ar") else "ltr")
            actual = page.evaluate("ks=>ks.map(k=>L10N.tx(k))", keys)
            assert actual == labels, (w,lang,actual)
            body = page.locator("#modalBody")
            assert body.is_visible()
            fields = ["repClientName","repClientPhone","repSiteName","repEngineer","repExtraInfo","repNotes"]
            for field, label in zip(fields,labels[:6]):
                box = page.locator("#"+field)
                assert box.is_visible()
                assert box.get_attribute("placeholder") == label, (w,lang,field,box.get_attribute("placeholder"))
                assert box.evaluate("b=>b.getBoundingClientRect().width <= innerWidth"), (w,lang,field)
            page.evaluate("closeModal(true)")
    browser.close()
