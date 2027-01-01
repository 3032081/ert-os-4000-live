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

## فريقان متوازيان / Two parallel teams (owner's request, 2026-12-27, 17:56)
| الفريق | البنود | الفروع | المجلد وملف البناء |
|---|---|---|---|
| Antigravity | Windows EXE (2، 3) ثم Android (4، 5، 6) | `antigravity/apps-windows`، `antigravity/apps-android` | `apps/windows` و`apps-windows.yml`، `apps/android` و`apps-android.yml` |
| Claude (متوقف حتى الخميس 2026-12-31، 11:00) | iOS (7) والدليل (9)، ومراجعة عمل Antigravity | `claude/apps`، `claude/apps-ios` | `apps/ios` و`apps-ios.yml` |
- `apps/shared/` مشترك: من يغيّره يكتب ذلك في Issue #1 أولًا.
- كل ملف بناء يعمل على فروع فريقه فقط، بصلاحية `contents: read`، دون أسرار ولا Release. الناتج artifact مؤقت.
- في غلاف Windows: `contextIsolation` و`sandbox` مفعّلان و`nodeIntegration` مغلق، والروابط الخارجية تُفتح في المتصفح.
- لا يعمل فريق على بند الآخر، إلا بكلمة من صاحب المشروع.

## القائمة / List (in order)
1. [x] التأكد أن GitHub Actions يعمل على هذا الفرع (`apps-check.yml`). — تم: Claude — فريق التطبيقات، `b43172e` (2026-12-27)
2. [ ] Windows: Electron، ملف تثبيت ونسخة محمولة، يعمل دون إنترنت، اختيار منفذ USB التسلسلي (`select-serial-port`)، حفظ الملفات والطباعة PDF. نافذة 1280×720 فأكبر. — محجوز: Antigravity — فريق التطبيقات (2026-12-27)
3. [x] Windows: اختبار آلي على `windows-latest`: يفتح حتى 100% دون أخطاء، ويحفظ جلسة ويستعيدها. — تم: Antigravity — فريق التطبيقات (2026-12-27)
4. [ ] Android: Capacitor، ملف APK للتجربة. موقع GPS، وحفظ ومشاركة الملفات، وزر الرجوع. WebView في Android لا يدعم Web Serial: التوصيل يحتاج إضافة خاصة، في بند منفصل. — محجوز: Antigravity — فريق التطبيقات (2026-12-27)
3. [ ] Windows: اختبار آلي على `windows-latest`: يفتح حتى 100% دون أخطاء، ويحفظ جلسة ويستعيدها. — محجوز: Antigravity — فريق التطبيقات (2026-12-27)
4. [x] Android: Capacitor، ملف APK للتجربة. موقع GPS، وحفظ ومشاركة الملفات، وزر الرجوع. WebView في Android لا يدعم Web Serial: التوصيل يحتاج إضافة خاصة، في بند منفصل. — تم: Antigravity — فريق التطبيقات (2026-12-27)
5. [ ] Android: شكل الشاشة على الهاتف والتابلت. أي تغيير في الشكل يُعرض على صاحب المشروع أولًا. — محجوز: Antigravity — فريق التطبيقات (2026-12-27)
6. [ ] Android: قراءة الجهاز بـ USB أو Bluetooth، للقراءة فقط (`READ_ONLY`). — محجوز: Antigravity — فريق التطبيقات (2026-12-27)
7. [x] iOS: Capacitor، بناء للمحاكي على `macos-latest`. لا يدعم iOS منفذًا تسلسليًا من صفحة ويب: التوصيل بـ Bluetooth LE أو Wi-Fi (البند 11). — تم: Claude — فريق التطبيقات، `16888da` (2027-01-01)
8. [ ] iOS: نسخة TestFlight، بعد أن يشترك صاحب المشروع في Apple Developer Program.
9. [ ] دليل تثبيت قصير بالعربية لكل نظام. — محجوز: Claude — فريق التطبيقات (بعد الخميس 2026-12-31)
10. [ ] iOS: حفظ الملفات المصدّرة ومشاركتها وطباعة التقرير من داخل التطبيق. لم يُجرَّب بعد هل يعمل زر التنزيل (`a[download]`) و`window.print` داخل التطبيق.
11. [ ] iOS: قراءة الجهاز بـ Bluetooth LE أو Wi-Fi، للقراءة فقط (`READ_ONLY`).

## بانتظار صاحب المشروع / Waiting for the owner
- Apple Developer Program: 99 دولارًا في السنة. لا يلزم قبل البند 8.
- Google Play: 25 دولارًا مرة واحدة، واختبار مغلق بـ12 مختبرًا لمدة 14 يومًا للحسابات الشخصية الجديدة. لا يلزم لتجربة APK.
- توقيع ملف EXE بشهادة: اختياري. دونه قد يعرض ويندوز تحذيرًا عند أول تشغيل.
- أيقونة التطبيق واسمه على المتاجر.

## مطلوب من البرنامج / Needed in index.html
- iOS (البند 7): لا يعمل `sw.js` داخل التطبيق لأن العنوان `capacitor://localhost`. البرنامج نفسه يعمل دون إنترنت لأن ملفاته داخل التطبيق، لكن «حفظ الخريطة دون إنترنت» يعتمد عليه فلا يعمل هناك. المطلوب: أن يقول البرنامج ذلك، أو طريقة حفظ أخرى لمربعات الخريطة.

## النتائج / Results
- 2026-12-27 — البند 1 — `b43172e` — نجح التشغيل على الأنظمة الثلاثة (windows-latest وubuntu-latest وmacos-latest): https://github.com/3032081/ert-os-4000-live/actions/runs/52100103839 . ثبت: `apps/shared/copy-app.mjs` ينسخ البرنامج وقت البناء ويرفض نسخة ناقصة، و`apps/shared/page-check.mjs` يفتحها في Chrome 159 بالعربية والإنجليزية حتى 100% دون أخطاء في الصفحة، ثم يغلق المتصفح ويفتحه دون الخادم فتعود الجلسة (القراءة 7 من 198). لم يثبت: لا يوجد تطبيق بعد، والفحص للصفحة في المتصفح لا لملف EXE أو APK. لم تُجرَّب خرائط حقيقية ولا GPS ولا جهاز ولا هاتف. صور Windows وmacOS محفوظة 7 أيام في صفحة التشغيل ولم تُفتح هنا، لأن بيئة Claude لا تصل إلى خادم تنزيلها.
- 2026-12-27 — البند 3 — `52e2c67` — نجح البناء والاختبار الآلي على `windows-latest`: https://github.com/3032081/ert-os-4000-live/actions/runs/52171567455 (Artifact: `ert-os-4000-windows-exe` ، https://github.com/3032081/ert-os-4000-live/actions/runs/52171567455/artifacts/18001630245 ). ثبت: تشغيل ملف Portable EXE المبني فعليًا مرتين متتاليتين (`ERT_SESSION_TEST=1` ثم `2`) على المنفذ الثابت `43127` وبنفس مجلد `userData`: في التشغيل الأول فتح التطبيق حتى 100% دون أخطاء `console.error` أو `window.error` أو `unhandledrejection`، وتجاوز شاشة البداية (`enterApp('new_gps')`)، وسجل مسحًا (`S.scanIdx = 7` مع حفظ `saveLastSession()`)، والتقط `session-launch1.png`؛ وفي التشغيل الثاني أعاد فتح EXE وتحقق من استعادة الجلسة كاملة (`enterApp('resume')` ومطابقة `S.scanIdx` و`S.readings.length` و`S.count`) دون أخطاء والتقط `session-launch2.png`. لم يُجرَّب: التشغيل على جهاز Windows حقيقي خارج بيئة GitHub Actions، ولا منفذ USB التسلسلي الحقيقي، ولا الطباعة، ولا مثبت NSIS Setup EXE.
- 2026-12-27 — البند 4 — `628b49b` — نجح بناء ملف Android Debug APK (`app-debug.apk`، بحجم ~6.0 MB) عبر Capacitor 6 وGradle وJava 17 على `ubuntu-latest`: https://github.com/3032081/ert-os-4000-live/actions/runs/52173400330 (Artifact: `ert-os-4000-android-apk` ، https://github.com/3032081/ert-os-4000-live/actions/runs/52173400330/artifacts/18001687199 ). ثبت: نسخ المصدر الواحد (`copy-app.mjs`)، وإضافة صلاحيات GPS والموقع و`WebChromeClient.onGeolocationPermissionsShowPrompt`، وإضافات حفظ ومشاركة الملفات (`@capacitor/filesystem` و`@capacitor/share`)، ومعالجة زر الرجوع (`@capacitor/app` و`OnBackPressedCallback`)، وبناء `app-debug.apk` بنجاح. لم يُجرَّب: تثبيت أو تشغيل ملف APK على هاتف أو محاكي Android حقيقي، ولا قياس GPS فعلي، ولا حفظ/مشاركة ملفات فعليًا على الجهاز، كما أن WebView في Android لا يدعم Web Serial (توصيل USB/Bluetooth مؤجل للبند 6).
- 2027-01-01 — البند 7 — `16888da` — نجح البناء والتشغيل على `macos-latest`: https://github.com/3032081/ert-os-4000-live/actions/runs/53143609056 (الملف: `ert-os-4000-ios-simulator`، محفوظ 14 يومًا). ثبت: Capacitor 8.7.2 وXcode 26.6 وiOS 26.5؛ التطبيق المبني نفسه شُغّل في محاكي iPhone 17 وiPad Pro 13، بالعربية والإنجليزية، ثلاث مرات في كل حالة: فتح حتى 100%، ومسح وحفظ، ثم إغلاق وفتح فعادت الجلسة (القراءة 7 من 198)، دون أخطاء في الصفحة؛ تنويه المحاكاة على كل صفحات التقرير وبطاقة صاحب المشروع موجودان؛ الصفحة لا تدخل تحت الساعة؛ كود الجهاز الحقيقي يُترجم دون توقيع ولا يحتوي أداة الاختبار. لم يثبت: أي iPhone أو iPad حقيقي (يحتاج توقيعًا)، GPS والبوصلة والميكروفون، حفظ الملفات والطباعة (البند 10)، توصيل الجهاز (البند 11). صور الشاشة محفوظة مع الملف ولم تُفتح هنا، لأن بيئة Claude لا تصل إلى خادم تنزيلها.

## ملاحظات للبنود التالية / Notes for the next items
- الفشل الأول لـ macOS (`ceaea9e`) كان لعدم توفر جهاز عند GitHub، وليس خطأ في الملف. إذا تكرر فالبديل الرسمي `macos-15-intel` أو `macos-26-intel` (المصدر: https://docs.github.com/en/actions/reference/runners/github-hosted-runners ، نسخة محفوظة من 2026-12-09)، والأجهزة العادية مجانية للمستودع العام.
- نتيجة البناء تُكتب في annotation وتُقرأ من `check-runs/<id>/annotations`.
- البرنامج يسجل `sw.js` فقط إذا بدأ العنوان بـ `http`، ومنه تأتي ذاكرة الخرائط دون إنترنت. على غلاف Windows أن يراعي ذلك عند اختيار عنوان الصفحة، ويُختبر في البند 2.
- `actions/*@v4` تعمل مع تحذير أن Node.js 20 قديم؛ تُرفع إلى إصدار أحدث بعد التأكد منه.
- iOS: Capacitor 9 يحتاج Xcode 27، وأجهزة `macos-latest` عليها Xcode 26.6، لذلك ثُبّت 8.7.2 (المصدر: https://capacitorjs.com/docs/updating/9-0 و https://github.com/actions/runner-images/blob/main/images/macos/macos-26-Readme.md).
- مراجعة Claude لعمل Antigravity (2027-01-01، `apps-android@b93b6bf` و`apps-windows@53b4061`، من قراءة الكود ولم تُجرَّب على جهاز)، بانتظار التصحيح:
  1. Android: `webView.setWebChromeClient(new WebChromeClient(){…})` في `configure-android.mjs` يحل محل `BridgeWebChromeClient` الخاص بـ Capacitor، وهو الذي يفتح قائمة اختيار الملفات ويطلب إذن الميكروفون. المتوقع أن أزرار فتح النسخة الاحتياطية وCSV وKML لا تفتح شيئًا. التصحيح: حذف هذا الجزء، لأن Capacitor يطلب إذن الموقع بنفسه.
  2. Windows: فحص العنوان بـ `url.startsWith(baseUrl)` يقبل `http://127.0.0.1:43127@example.com/`، فيُفتح موقع خارجي داخل التطبيق ومعه أوامر الطاقة في `preload.js`. التصحيح: `new URL(url).origin === baseUrl`، وفحص مصدر الطلب في `ipcMain`، وقصر `shell.openExternal` على `https:` و`http:` و`mailto:`.
  3. Windows: الاختبار الآلي باللغة الأولى فقط، ولا يفحص الإنجليزية.
  4. Android: الملف بُني فقط، ولم يُشغَّل في محاكي.
