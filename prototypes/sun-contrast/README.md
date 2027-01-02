# نموذج `sun-contrast` — تباين عالٍ تحت الشمس، CSS فقط (البند 11)

ورقة أنماط مستقلة (`sun-contrast.css`) دون أي مكتبات خارجية، تعمل على الشكلين **`2D`** (`html[data-look="2d"]`) و**`3D`** (`html[data-look="3d"]`) بمجرد ضبط السمة `data-sun-contrast="1"` على عنصر `<html>`.

## ضمان التباين (WCAG AAA ≥ 7:1)
- جرى التحقق برمجيًا عبر `node prototypes/sun-contrast/contrast-check.mjs` على جميع أزواج النص والخلفية (15 زوجًا: النصوص الأساسية والثانوية، الأزرار الـ6، الزر المختار `.on`، الأزرار المعطّلة `:disabled` على شريحتي التخطيط المائل، حقول الإدخال، وشريط تنبيه المحاكاة).
- **الزر المعطّل واضح فورًا:** إطار متقطع `2px dashed` مع خلفية مخططة مائلة وخط شطب خفيف ومؤشر `not-allowed` دون تعتيم يقلل القراءة (يبقى التباين `> 10:1` تحت الشمس).
- يحافظ مظهر `3D` على حافة سفلية سميكة مجسمة (`border-bottom-width: 4px`) دون تدرجات لامعة تبهت في الشمس، بينما يحافظ `2D` على خطوط مسطحة واضحة.

## طريقة الربط مع `index.html` (لـ Claude)
1. أضف `<style id="sunContrastCss">` بمحتوى `sun-contrast.css` (أو اربطه كملف CSS).
2. أضف مفتاحًا في «الإعدادات ← الشاشة» يحفظ القيمة في `localStorage` (`ert_os_sun_contrast_v1`) ويضبط:
   ```js
   document.documentElement.dataset.sunContrast = enabled ? '1' : '0';
   ```
3. لا يلزم تعديل أي كود رسم أو ترتيب أزرار؛ التبديل يتم بـ CSS بالكامل.

## التشغيل والفحص دون إنترنت
- فحص التباين: `node prototypes/sun-contrast/contrast-check.mjs`
- المعاينة دون إنترنت: افتح `prototypes/sun-contrast/demo.html`.
