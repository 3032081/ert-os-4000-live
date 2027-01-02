# ق5 — مراجعة أغلفة التطبيق

## Android

قبل التصحيح، اختر استيراد ملف جلسة عبر عنصر اختيار الملفات. كان MainActivity يستبدل عميل Capacitor بعميل ينفذ طلب الموقع وحده (المولّد، 81–97). أزلت الاستبدال وأبقيت تفعيل الموقع وأذونات النظام وزر الرجوع. شغلت المولّد على مشروع مؤقت، وتحققت من وجود setGeolocationEnabled وغياب الاستبدال. على الهاتف جرّب اختيار ملف وإلغاء الاختيار ثم فتحه ثانية، واختبر GPS مع رفض الإذن وقبوله.

في حزمة Capacitor Android 6.2.0 يضبط Bridge.java في السطر 275 العميل الأصلي. يتولى BridgeWebChromeClient طلب الموقع عند 274 واختيار الملفات عند 305. لذلك لا حاجة لتسجيل عميل ثانٍ.

## Windows

في النسخة الأصلية تعتمد أحداث فتح النافذة والتنقل وفشل التحميل على بادئة نصية (102 و117 و123). وحّدت التحقق من بروتوكول HTTP وأصل عنوان خادم التطبيق، وقصرت الفتح في المتصفح الخارجي على روابط HTTP وHTTPS والبريد والهاتف المستخدمة في التقرير وصفحة الاتصال. مرّ فحص Node النحوي واختبار مسار داخلي واستبعاد اختلاف المنفذ أو البروتوكول والعنوان غير الصحيح والصفحة الفارغة. يلزم فحص فتح التقرير والطباعة وروابط المساعدة في Electron فعليًا.

## iOS عند 28258d5

ينشئ المولّد نافذة مخصصة داخل المساحة الآمنة ويربط المشهد ويضيف أسباب الأذونات بالعربية والإنجليزية. يعمل حقن اختبار الصفحة تحت شرطي ERT_TEST والمحاكي معًا. يفصل سير البناء نسخة المحاكي عن تجميع الجهاز غير الموقع. مر فحص Node النحوي للمولّد ومشغل المحاكي. لم يتوفر Xcode هنا.

ملاحظة صيانة قابلة للتكرار في configure-ios.mjs عند 14–18. شغّل التهيئة مرتين على المشروع نفسه. تتم إضافة نص Swift إلى AppDelegate قبل التأكد من أن storyboard ما زال بالقالب الأصلي، فتفشل المطابقة الثانية بعد تعديل الملف. افحص القالب والملفات أولًا وامنع تكرار الإضافة أو ولّد المشروع من جديد في مجلد بناء نظيف. لا يؤثر ذلك على التشغيل الأول في سير البناء النظيف.

لم أختبر أي نسخة على جهاز فعلي.

## المصادر التي راجعتها

- [configure-android.mjs#L81-L97](https://github.com/3032081/ert-os-4000-live/blob/8709e2340b45c366b61968f800b6a8d3e5f3a383/apps/android/scripts/configure-android.mjs#L81-L97)
- [main.js#L102-L129](https://github.com/3032081/ert-os-4000-live/blob/8709e2340b45c366b61968f800b6a8d3e5f3a383/apps/windows/main.js#L102-L129)
- [configure-android.mjs](https://github.com/3032081/ert-os-4000-live/blob/6e31d71ad4833aec1e628b1238886f314ced2a18/apps/android/scripts/configure-android.mjs)
- [main.js](https://github.com/3032081/ert-os-4000-live/blob/6e31d71ad4833aec1e628b1238886f314ced2a18/apps/windows/main.js)
- [ErtViewController.swift](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/apps/ios/native/ErtViewController.swift)
- [configure-ios.mjs](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/apps/ios/scripts/configure-ios.mjs)
- [apps-ios.yml](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/.github/workflows/apps-ios.yml)
- [مصدر Bridge.java داخل حزمة 6.2.0](https://unpkg.com/@capacitor/android@6.2.0/capacitor/src/main/java/com/getcapacitor/Bridge.java)
- [مصدر BridgeWebChromeClient.java داخل الحزمة نفسها](https://unpkg.com/@capacitor/android@6.2.0/capacitor/src/main/java/com/getcapacitor/BridgeWebChromeClient.java)
- [أرشيف npm الذي فحصته](https://registry.npmjs.org/@capacitor/android/-/android-6.2.0.tgz)
- [أحداث الروابط بعد اختبار الهاتف والبريد](https://github.com/3032081/ert-os-4000-live/blob/e7cdaf63ce9fb25b7ed75f6fb8067660c73301b5/apps/windows/main.js#L62-L76)
