# فريق التطبيقات: EXE وAndroid وiOS / The apps team

طلب صاحب المشروع في 2026-12-27 (المحادثة الرئيسية): فريق يعمل على البرنامج كملف EXE وتطبيق Android وتطبيق iOS.

## المبدأ / Principle
- مصدر واحد: `index.html` و`manuals/` و`vendor/`. كل تطبيق غلاف ينسخها وقت البناء، ولا نسخة ثانية تُعدّل باليد.
- One source. The apps live in `apps/windows`, `apps/android`, `apps/ios`; the copy is made by the build and is never committed.
- The team does not edit `index.html`. When an app needs a change there, it is written here under «مطلوب من البرنامج» and done on a normal `claude/<topic>` branch.
- Every fixed rule of `AGENTS.md` holds in the apps too: simulation notice, read-only list, `FAULT_LATCHED`, no command for the 1200V circuit, rights notice and `LICENSE`.
- البناء على GitHub Actions، لأن بيئة Claude لا تحمل أدوات البناء. لا مفاتيح توقيع ولا كلمات سر في المستودع: توضع أسرارًا في إعدادات GitHub بيد صاحب المشروع.
- لا نشر في متجر ولا Release عام دون موافقته.

## الأدوار / Roles (one session, in this order)
1. الباحث: يتأكد من متطلبات النظام من مصدره الرسمي ويكتب الرابط.
2. المطوّر: بند واحد في الجولة على `claude/apps` أو `claude/apps-<topic>`.
3. المختبر: يقرأ نتيجة البناء، ويشغّل ما يمكن تشغيله، ويكتب بوضوح ما لم يُجرَّب على جهاز حقيقي.

## القائمة / List (in order)
1. [ ] التأكد أن GitHub Actions يعمل على هذا الفرع (`apps-check.yml`). — محجوز: Claude — فريق التطبيقات (2026-12-27)
2. [ ] Windows: Electron، ملف تثبيت ونسخة محمولة، يعمل دون إنترنت، اختيار منفذ USB التسلسلي (`select-serial-port`)، حفظ الملفات والطباعة PDF. نافذة 1280×720 فأكبر.
3. [ ] Windows: اختبار آلي على `windows-latest`: يفتح حتى 100% دون أخطاء، ويحفظ جلسة ويستعيدها.
4. [ ] Android: Capacitor، ملف APK للتجربة. موقع GPS، وحفظ ومشاركة الملفات، وزر الرجوع. WebView في Android لا يدعم Web Serial: التوصيل يحتاج إضافة خاصة، في بند منفصل.
5. [ ] Android: شكل الشاشة على الهاتف والتابلت. أي تغيير في الشكل يُعرض على صاحب المشروع أولًا.
6. [ ] Android: قراءة الجهاز بـ USB أو Bluetooth، للقراءة فقط (`READ_ONLY`).
7. [ ] iOS: Capacitor، بناء للمحاكي على `macos-latest`. لا يدعم iOS منفذًا تسلسليًا من صفحة ويب: التوصيل بـ Bluetooth LE أو Wi-Fi.
8. [ ] iOS: نسخة TestFlight، بعد أن يشترك صاحب المشروع في Apple Developer Program.
9. [ ] دليل تثبيت قصير بالعربية لكل نظام.

## بانتظار صاحب المشروع / Waiting for the owner
- Apple Developer Program: 99 دولارًا في السنة. لا يلزم قبل البند 8.
- Google Play: 25 دولارًا مرة واحدة، واختبار مغلق بـ12 مختبرًا لمدة 14 يومًا للحسابات الشخصية الجديدة. لا يلزم لتجربة APK.
- توقيع ملف EXE بشهادة: اختياري. دونه قد يعرض ويندوز تحذيرًا عند أول تشغيل.
- أيقونة التطبيق واسمه على المتاجر.

## مطلوب من البرنامج / Needed in index.html
(لا شيء بعد)

## النتائج / Results
