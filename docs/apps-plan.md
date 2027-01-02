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
7. [ ] iOS: Capacitor، بناء للمحاكي على `macos-latest`. لا يدعم iOS منفذًا تسلسليًا من صفحة ويب: التوصيل بـ Bluetooth LE أو Wi-Fi. — محجوز: Claude — فريق التطبيقات (بعد الخميس 2026-12-31)
8. [ ] iOS: نسخة TestFlight، بعد أن يشترك صاحب المشروع في Apple Developer Program.
9. [ ] دليل تثبيت قصير بالعربية لكل نظام. — محجوز: Claude — فريق التطبيقات (بعد الخميس 2026-12-31)

## بانتظار صاحب المشروع / Waiting for the owner
- Apple Developer Program: 99 دولارًا في السنة. لا يلزم قبل البند 8.
- Google Play: 25 دولارًا مرة واحدة، واختبار مغلق بـ12 مختبرًا لمدة 14 يومًا للحسابات الشخصية الجديدة. لا يلزم لتجربة APK.
- توقيع ملف EXE بشهادة: اختياري. دونه قد يعرض ويندوز تحذيرًا عند أول تشغيل.
- أيقونة التطبيق واسمه على المتاجر.

## مطلوب من البرنامج / Needed in index.html
الواجهة المكشوفة من `apps/windows/preload.js` عبر `window.ERT_DESKTOP` (موجودة فقط داخل غلاف Windows Electron، ومقيّدة بأصل التطبيق المحلي `isAppUrl`):

| الدالة / الخاصية | المدخلات | النتيجة المتوقعة | الربط المقترح في `index.html` |
|---|---|---|---|
| `ERT_DESKTOP.isDesktopShell` / `platform` | — | `true` و`'win32'` (أو نظام التشغيل) | إظهار خيارات سطح المكتب فقط عندما `window.ERT_DESKTOP?.isDesktopShell` |
| `ERT_DESKTOP.getLocation()` | بدون مدخلات (يرسل داخليًا `{ userInitiated: true }`؛ يُستدعى فقط داخل معالج ضغطة المستخدم) | `Promise<{ ok: boolean, source: 'windows-location-service', coords?: { latitude, longitude, accuracy, altitude, heading, speed }, timestamp?: number, unsupported?: boolean, error?: string }>` | بديل تلقائي عند فشل `navigator.geolocation` بعد ضغطة زر «تحديد الموقع»، مع إظهار المصدر (`Windows Location Service`) والدقة بالمتر |
| `ERT_DESKTOP.quit()` | بدون مدخلات | `Promise<{ ok: boolean, error?: string }>` (يستدعي `saveLastSession()` قبل الإغلاق) | زر الخروج في الشريط العلوي / نافذة الطاقة |
| `ERT_DESKTOP.getConfig()` | بدون مدخلات | `Promise<{ ok: boolean, config?: { kioskMode: boolean, autoStart: boolean, alwaysOnTop: boolean }, error?: string }>` | قراءة حالة الخيارات عند فتح صفحة إعدادات سطح المكتب / الطاقة |
| `ERT_DESKTOP.setConfig(patch)` | `patch`: كائن اختياري `{ kioskMode?, autoStart?, alwaysOnTop? }` (قيم منطقية فقط) | `Promise<{ ok: boolean, config?: { kioskMode, autoStart, alwaysOnTop }, error?: string }>` | مفاتيح «تشغيل مع ويندوز» و«وضع Kiosk» (مغلقان افتراضيًا، مع عرض ملاحظة مفتاح الخروج `Ctrl+Shift+Alt+X`) |
| `ERT_DESKTOP.getStatus()` | بدون مدخلات | `Promise<{ ok: boolean, platform, isPackaged, version, kioskMode, autoStart, alwaysOnTop, escapeShortcut: 'Ctrl+Shift+Alt+X' }>` | عرض الإصدار وحالة وضع Kiosk ومفتاح الخروج الطارئ في «عنا» / صفحة الطاقة |
| `ERT_DESKTOP.power(action, opts?)` | `action`: أحد `'shutdown' \| 'restart_pc' \| 'sleep' \| 'lock' \| 'restart' \| 'quit' \| 'exit_kiosk'` | `Promise<{ ok: boolean, action?: string, blocked?: boolean, reason?: 'scan_active' \| 'unsaved_work', cancelled?: boolean, unsupported?: boolean, error?: string }>` | أزرار نافذة الطاقة (يعرض رسالة واضحة عند `blocked: true` أثناء المسح أو وجود عمل غير محفوظ؛ الغلاف يطلب تأكيدًا قبل التنفيذ) |

## النتائج / Results
- 2026-12-27 — البند 1 — `b43172e` — نجح التشغيل على الأنظمة الثلاثة (windows-latest وubuntu-latest وmacos-latest): https://github.com/3032081/ert-os-4000-live/actions/runs/52100103839 . ثبت: `apps/shared/copy-app.mjs` ينسخ البرنامج وقت البناء ويرفض نسخة ناقصة، و`apps/shared/page-check.mjs` يفتحها في Chrome 159 بالعربية والإنجليزية حتى 100% دون أخطاء في الصفحة، ثم يغلق المتصفح ويفتحه دون الخادم فتعود الجلسة (القراءة 7 من 198). لم يثبت: لا يوجد تطبيق بعد، والفحص للصفحة في المتصفح لا لملف EXE أو APK. لم تُجرَّب خرائط حقيقية ولا GPS ولا جهاز ولا هاتف. صور Windows وmacOS محفوظة 7 أيام في صفحة التشغيل ولم تُفتح هنا، لأن بيئة Claude لا تصل إلى خادم تنزيلها.
- 2026-12-27 — البند 3 — `52e2c67` — نجح البناء والاختبار الآلي على `windows-latest`: https://github.com/3032081/ert-os-4000-live/actions/runs/52171567455 (Artifact: `ert-os-4000-windows-exe` ، https://github.com/3032081/ert-os-4000-live/actions/runs/52171567455/artifacts/18001630245 ). ثبت: تشغيل ملف Portable EXE المبني فعليًا مرتين متتاليتين (`ERT_SESSION_TEST=1` ثم `2`) على المنفذ الثابت `43127` وبنفس مجلد `userData`: في التشغيل الأول فتح التطبيق حتى 100% دون أخطاء `console.error` أو `window.error` أو `unhandledrejection`، وتجاوز شاشة البداية (`enterApp('new_gps')`)، وسجل مسحًا (`S.scanIdx = 7` مع حفظ `saveLastSession()`)، والتقط `session-launch1.png`؛ وفي التشغيل الثاني أعاد فتح EXE وتحقق من استعادة الجلسة كاملة (`enterApp('resume')` ومطابقة `S.scanIdx` و`S.readings.length` و`S.count`) دون أخطاء والتقط `session-launch2.png`. لم يُجرَّب: التشغيل على جهاز Windows حقيقي خارج بيئة GitHub Actions، ولا منفذ USB التسلسلي الحقيقي، ولا الطباعة، ولا مثبت NSIS Setup EXE.
- 2026-12-27 — البند 4 — `628b49b` — نجح بناء ملف Android Debug APK (`app-debug.apk`، بحجم ~6.0 MB) عبر Capacitor 6 وGradle وJava 17 على `ubuntu-latest`: https://github.com/3032081/ert-os-4000-live/actions/runs/52173400330 (Artifact: `ert-os-4000-android-apk` ، https://github.com/3032081/ert-os-4000-live/actions/runs/52173400330/artifacts/18001687199 ). ثبت: نسخ المصدر الواحد (`copy-app.mjs`)، وإضافة صلاحيات GPS والموقع و`WebChromeClient.onGeolocationPermissionsShowPrompt`، وإضافات حفظ ومشاركة الملفات (`@capacitor/filesystem` و`@capacitor/share`)، ومعالجة زر الرجوع (`@capacitor/app` و`OnBackPressedCallback`)، وبناء `app-debug.apk` بنجاح. لم يُجرَّب: تثبيت أو تشغيل ملف APK على هاتف أو محاكي Android حقيقي، ولا قياس GPS فعلي، ولا حفظ/مشاركة ملفات فعليًا على الجهاز، كما أن WebView في Android لا يدعم Web Serial (توصيل USB/Bluetooth مؤجل للبند 6).

## ملاحظات للبنود التالية / Notes for the next items
- الفشل الأول لـ macOS (`ceaea9e`) كان لعدم توفر جهاز عند GitHub، وليس خطأ في الملف. إذا تكرر فالبديل الرسمي `macos-15-intel` أو `macos-26-intel` (المصدر: https://docs.github.com/en/actions/reference/runners/github-hosted-runners ، نسخة محفوظة من 2026-12-09)، والأجهزة العادية مجانية للمستودع العام.
- نتيجة البناء تُكتب في annotation وتُقرأ من `check-runs/<id>/annotations`.
- البرنامج يسجل `sw.js` فقط إذا بدأ العنوان بـ `http`، ومنه تأتي ذاكرة الخرائط دون إنترنت. على غلاف Windows أن يراعي ذلك عند اختيار عنوان الصفحة، ويُختبر في البند 2.
- `actions/*@v4` تعمل مع تحذير أن Node.js 20 قديم؛ تُرفع إلى إصدار أحدث بعد التأكد منه.

## خطة نقل المفيد من الفروع القديمة / Useful work to carry over (owner, 2027-01-02, 11:50)
قرار صاحب المشروع: نأخذ المفيد من `antigravity/apps-windows@53b4061` و`antigravity/apps-android@b93b6bf` ولا نضيعه. **الفرعان لا يُدمجان كما هما** (متأخران 100 commit)، **ولا يُحذفان** حتى يُنقل كل بند هنا أو يرفضه صاحب المشروع.

**الطريقة:** بعد نشر `claude/ci-ai`. بند واحد في كل مرة على فرع جديد من `main` (`claude/apps-<topic>` أو `antigravity/apps-<topic>` بكلمة من صاحب المشروع)، يُكتب على النسخة الحالية من الملف ولا يُستبدل الملف بالقديم. بعد كل بند: `node --test apps/shared/shell-check.mjs`، ثم بناء GitHub، ثم علامة هنا مع رقم الـ commit. لا يُلمس `index.html`.

| # | البند | المصدر | يُراجع قبل النقل |
|---|---|---|---|
| W1 | [x] اختيار منفذ COM من قائمة، ومنافذ USB-UART أولًا (`antigravity/batch-1@aa688d6` — فُحص بـ `shell-check.mjs`، لم يُجرَّب على ويندوز حقيقي) | `0ddf8b6` | أذونات usb و hid و bluetooth لصفحة البرنامج وحدها (`isAppUrl`)، والحافظة للكتابة فقط. الأوامر تبقى قراءة فقط |
| W2 | [x] الموقع من خدمة ويندوز عندما لا يعطيه المتصفح (`antigravity/batch-1@b447f37` — فُحص بـ `shell-check.mjs`، لم يُجرَّب على ويندوز حقيقي) | `014205c`، `b15eb5a` | يُطلب بضغطة من المستخدم، ويظهر أن مصدره ويندوز ودقته |
| W3 | [x] نافذة واحدة فقط، وخروج سليم، وملء الشاشة بـ F11 و Esc (`antigravity/batch-1@3a911d3` — فُحص بـ `shell-check.mjs`، لم يُجرَّب على ويندوز حقيقي) | `8017dd7`، `59cb5e2`، `7f1f1c8` | الحفظ قبل الخروج. أقل مقاس يبقى 1280×720 (القديم جعله 1024×680) |
| W4 | [x] تشغيل تلقائي مع ويندوز ووضع Kiosk، اختياري ومغلق افتراضيًا (`antigravity/batch-1@662584b` — فُحص بـ `shell-check.mjs`، لم يُجرَّب على ويندوز حقيقي) | `59cb5e2`، `58f5d22` | من إعدادات البرنامج وليس من ملفات `.bat`. مفتاح خروج معروف مكتوب في الدليل |
| W5 | [x] إغلاق الجهاز وإعادة تشغيله وسكونه وقفله من صفحة الطاقة (`antigravity/batch-1@b7757bc` — فُحص بـ `shell-check.mjs`، لم يُجرَّب على ويندوز حقيقي) | `59cb5e2` | تأكيد قبل التنفيذ، ورفض أثناء المسح أو مع عمل غير محفوظ، ومن صفحة البرنامج وحدها |
| W6 | [x] نسختا 64 و32 بت، وملف `SHA256SUMS.txt` (`antigravity/batch-1@836d563` — فُحص بـ `shell-check.mjs`، لم يُجرَّب بناء ويندوز بعد) | `8e64e9e`، `afb00c0`، `69da05b` | رقم الإصدار يُقرأ من `package.json` وليس مكتوبًا في كل ملف |
| W7 | [ ] توقيع EXE من أسرار GitHub | `69da05b`، `35824e2` | يحتاج شهادة مدفوعة: قرار صاحب المشروع. لا مفتاح في المستودع |
| W8 | [x] دليل التثبيت والتعريفات بالعربية، وفاحص منافذ COM (`antigravity/batch-1@1de7a7a` — دُمج في `docs/reviews/install-guide.md` وفُحصت الروابط في `2027-01-02`، لم يُجرَّب على ويندوز حقيقي) | `01faaec` | يُدمج مع `docs/reviews/install-guide.md`. الروابط تُفتح وتُراجع |
| W9 | [ ] معالج التشغيل `AUTORUN_WIZARD.ps1` و`autorun.inf` | `2250143` | الأقل أولوية: يتجاوز سياسة PowerShell، وقد توقفه برامج الحماية. الأفضل أن يقوم بعمله ملف التثبيت نفسه |
| A1 | [x] أندرويد: ملء الشاشة، وتسريع العرض (`antigravity/batch-1` — فُحص بـ `shell-check.mjs` دون `FLAG_LAYOUT_NO_LIMITS` ودون استبدال `WebChromeClient`، لم يُجرَّب على هاتف حقيقي) | `64de27b` | ألا يمنع لوحة المفاتيح أو زر الرجوع أو اختيار الملفات |
| A2 | [ ] أندرويد: توقيع APK وAAB من أسرار GitHub، ورقم الإصدار | `1e8a0ab` | المفتاح عند صاحب المشروع وحده، ونسخة احتياطية منه خارج المستودع |

الترتيب المقترح: W1، W2، W3، A1، ثم W4، W5، W6، W8. وW7 وA2 بعد قرار صاحب المشروع. لم يُجرَّب أي بند منها هنا على ويندوز أو هاتف حقيقي: هذه قراءة للكود فقط.
