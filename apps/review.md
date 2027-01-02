# ق5 — مراجعة أغلفة التطبيق

## Android

قبل التصحيح، اختر استيراد ملف جلسة عبر عنصر اختيار الملفات. كان MainActivity يستبدل عميل Capacitor بعميل ينفذ طلب الموقع وحده (المولّد، 81–97). أزلت الاستبدال وأبقيت تفعيل الموقع وأذونات النظام وزر الرجوع. شغلت المولّد على مشروع مؤقت، وتحققت من وجود setGeolocationEnabled وغياب الاستبدال. على الهاتف جرّب اختيار ملف وإلغاء الاختيار ثم فتحه ثانية، واختبر GPS مع رفض الإذن وقبوله.

## Windows

في النسخة الأصلية تعتمد أحداث فتح النافذة والتنقل وفشل التحميل على بادئة نصية (102 و117 و123). وحّدت التحقق من بروتوكول HTTP وأصل عنوان خادم التطبيق، وقصرت الفتح في المتصفح الخارجي على روابط HTTP وHTTPS. مرّ فحص Node النحوي واختبار مسار داخلي واستبعاد اختلاف المنفذ أو البروتوكول والعنوان غير الصحيح والصفحة الفارغة. يلزم فحص فتح التقرير والطباعة وروابط المساعدة في Electron فعليًا.

## iOS عند 28258d5

ينشئ المولّد نافذة مخصصة داخل المساحة الآمنة ويربط المشهد ويضيف أسباب الأذونات بالعربية والإنجليزية. يعمل حقن اختبار الصفحة تحت شرطي ERT_TEST والمحاكي معًا. يفصل سير البناء نسخة المحاكي عن تجميع الجهاز غير الموقع. مر فحص Node النحوي للمولّد ومشغل المحاكي. لم يتوفر Xcode هنا.

ملاحظة صيانة قابلة للتكرار في configure-ios.mjs عند 14–18. شغّل التهيئة مرتين على المشروع نفسه. تتم إضافة نص Swift إلى AppDelegate قبل التأكد من أن storyboard ما زال بالقالب الأصلي، فتفشل المطابقة الثانية بعد تعديل الملف. افحص القالب والملفات أولًا وامنع تكرار الإضافة أو ولّد المشروع من جديد في مجلد بناء نظيف. لا يؤثر ذلك على التشغيل الأول في سير البناء النظيف.

لم أختبر أي نسخة على جهاز فعلي.

## المصادر التي راجعتها

- [configure-android.mjs#L81-L97](https://github.com/3032081/ert-os-4000-live/blob/8709e2340b45c366b61968f800b6a8d3e5f3a383/apps/android/scripts/configure-android.mjs#L81-L97)
- [main.js#L102-L129](https://github.com/3032081/ert-os-4000-live/blob/8709e2340b45c366b61968f800b6a8d3e5f3a383/apps/windows/main.js#L102-L129)
- [configure-android.mjs](https://github.com/3032081/ert-os-4000-live/blob/6e31d71/apps/android/scripts/configure-android.mjs)
- [main.js](https://github.com/3032081/ert-os-4000-live/blob/6e31d71/apps/windows/main.js)
- [ErtViewController.swift](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/apps/ios/native/ErtViewController.swift)
- [configure-ios.mjs](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/apps/ios/scripts/configure-ios.mjs)
- [apps-ios.yml](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/.github/workflows/apps-ios.yml)
