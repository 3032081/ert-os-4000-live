# ق6 — تثبيت نسخة التجربة

استخدم ناتج بناء موثوقًا للمراجعة المطلوبة. لا توصل جهاز حقن أثناء التجربة. لم أختبر التثبيت على هاتف أو حاسوب Windows أو جهاز Apple فعلي. أسماء الحزم أدناه من ملفات البناء، وتوفرها يتوقف على نجاح البناء وبقاء مرفقاته.

## Windows

1. فك ضغط مرفق ert-os-4000-windows-exe. اختر ملف Setup للتثبيت أو الملف الآخر لتشغيل النسخة المحمولة.
2. شغّل النسخة من مجلد قابل للكتابة. عند تحذير أمني تحقق من الناشر ومصدر الملف قبل المتابعة.
3. انتظر اكتمال شاشة البدء. احفظ جلسة محاكاة وأغلق البرنامج وافتحها مجددًا من النسخة نفسها.

## Android

1. فك ضغط ert-os-4000-android-apk وانقل app-debug.apk إلى هاتف الاختبار.
2. افتح الملف من مدير الملفات. إذا سمحت سياسة الهاتف فامنح هذا المصدر إذن التثبيت مؤقتًا وألغِ الإذن بعد التثبيت.
3. افتح التطبيق وراجع طلب الموقع. جرّب استيراد ملف جلسة ثم الرجوع. لا تعتمد على Web Serial في WebView.

## iOS

1. البناء موجود في فرع claude/apps-ios عند 28258d5. على Mac مع Xcode شغّل محاكي iPhone أو iPad وفك ضغط ert-os-4000-ios-simulator.
2. اسحب App.app إلى المحاكي المفتوح ثم افتح التطبيق وتحقق من حدود الشاشة وتبديل اللغة.
3. للهاتف الحقيقي يلزم مشروع موقع. من apps/ios في نسخة الفرع المذكور مع Node 22 نفذ بالترتيب التالي في مشروع نظيف.

```sh
node ../shared/copy-app.mjs www
npm install --no-audit --no-fund --no-package-lock --ignore-scripts
npx cap add ios
node scripts/configure-ios.mjs
open ios/App/App.xcodeproj
```

اختر فريق التوقيع ومعرّف التطبيق المصرح به وجهاز الاختبار داخل Xcode، ثم شغّل Run. ملف المحاكي وتجميع الجهاز دون توقيع لا يصلحان للتثبيت المباشر على الهاتف.

## المصادر التي راجعتها

- [apps-windows.yml](https://github.com/3032081/ert-os-4000-live/blob/8709e2340b45c366b61968f800b6a8d3e5f3a383/.github/workflows/apps-windows.yml)
- [package.json](https://github.com/3032081/ert-os-4000-live/blob/8709e2340b45c366b61968f800b6a8d3e5f3a383/apps/windows/package.json)
- [apps-android.yml](https://github.com/3032081/ert-os-4000-live/blob/8709e2340b45c366b61968f800b6a8d3e5f3a383/.github/workflows/apps-android.yml)
- [README.md](https://github.com/3032081/ert-os-4000-live/blob/8709e2340b45c366b61968f800b6a8d3e5f3a383/apps/android/README.md)
- [apps-ios.yml](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/.github/workflows/apps-ios.yml)
- [package.json](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/apps/ios/package.json)
- [configure-ios.mjs](https://github.com/3032081/ert-os-4000-live/blob/28258d5c2bcedc5e4d55dd198376bf1e116b0dd4/apps/ios/scripts/configure-ios.mjs)
