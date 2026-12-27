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
1. [x] التأكد أن GitHub Actions يعمل على هذا الفرع (`apps-check.yml`). — تم: Claude — فريق التطبيقات، `b43172e` (2026-12-27)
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
- 2026-12-27 — البند 1 — `b43172e` — نجح التشغيل على الأنظمة الثلاثة (windows-latest وubuntu-latest وmacos-latest): https://github.com/3032081/ert-os-4000-live/actions/runs/52100103839 . ثبت: `apps/shared/copy-app.mjs` ينسخ البرنامج وقت البناء ويرفض نسخة ناقصة، و`apps/shared/page-check.mjs` يفتحها في Chrome 159 بالعربية والإنجليزية حتى 100% دون أخطاء في الصفحة، ثم يغلق المتصفح ويفتحه دون الخادم فتعود الجلسة (القراءة 7 من 198). لم يثبت: لا يوجد تطبيق بعد، والفحص للصفحة في المتصفح لا لملف EXE أو APK. لم تُجرَّب خرائط حقيقية ولا GPS ولا جهاز ولا هاتف. صور Windows وmacOS محفوظة 7 أيام في صفحة التشغيل ولم تُفتح هنا، لأن بيئة Claude لا تصل إلى خادم تنزيلها.

## ملاحظات للبنود التالية / Notes for the next items
- الفشل الأول لـ macOS (`ceaea9e`) كان لعدم توفر جهاز عند GitHub، وليس خطأ في الملف. إذا تكرر فالبديل الرسمي `macos-15-intel` أو `macos-26-intel` (المصدر: https://docs.github.com/en/actions/reference/runners/github-hosted-runners ، نسخة محفوظة من 2026-12-09)، والأجهزة العادية مجانية للمستودع العام.
- نتيجة البناء تُكتب في annotation وتُقرأ من `check-runs/<id>/annotations`.
- البرنامج يسجل `sw.js` فقط إذا بدأ العنوان بـ `http`، ومنه تأتي ذاكرة الخرائط دون إنترنت. على غلاف Windows أن يراعي ذلك عند اختيار عنوان الصفحة، ويُختبر في البند 2.
- `actions/*@v4` تعمل مع تحذير أن Node.js 20 قديم؛ تُرفع إلى إصدار أحدث بعد التأكد منه.
