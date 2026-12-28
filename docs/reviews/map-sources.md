# مراجعة مصادر الخرائط والصور التاريخية (البند 52)
*تاريخ المراجعة: 2026-12-27 — الاستخدام الحالي: شخصي، والمستقبلي: تجاري.*

## جدول المقارنة السريع
| المصدر | التكلفة والمفتاح | الحفظ دون إنترنت (Offline) | التغطية في مصر | هل يجوز تجارياً؟ |
|---|---|---|---|---|
| **Google Maps (طريقة `mt0.google.com/vt` الحالية)** | بدون مفتاح حالياً | تُخزَّن محلياً حالياً، **لكن شروط Google تمنعها** | ممتازة (عالية الدقة) | **لا** — الطريقة غير الرسمية تخالف القسم 3.2.3 من الشروط؛ النسخة التجارية تلزم **Map Tiles API** بمفتاح وفوترة |
| **Google Map Tiles API (2D + 3D)** | مفتاح API + حساب فوترة Google Cloud (حصة مجانية شهرية ثم الدفع بالطلب) | **ممنوع** (تُمنع أي إتاحة Offline أو استخراج/رسم بيانات فوق الصور) | ممتازة (2D شاملة، 3D في المدن الكبرى) | **نعم** — مع مفتاح API، وفوترة، وإظهار شعار Google Maps ونصوص الإسناد |
| **Google Earth Web (`earth.google.com/web`)** | مجاني بدون مفتاح (فتح رابط خارجي لموقع المسح) | عبر تطبيق Google Earth نفسه فقط | ممتازة + صور تاريخية متوفرة | **نعم كرابط خارجي** يفتح الموقع للمستخدم دون سحب بلاطات داخل التطبيق |
| **Esri World Imagery Wayback** | مجاني بدون مفتاح للعرض عبر WMTS/TMS مع إظهار الإسناد | **ممنوع** سحب البلاطات للعمل Offline في تطبيق طرف ثالث | جيدة جداً (1م فأفضل للمدن والدلتا، و15م للصحراء، إصدارات من 2014 إلى 2026) | **نعم للعرض المرجعي مع الإسناد** (وفق Esri Master License Agreement)، ودون تخزين Offline |
| **CORONA Atlas (جامعة أركنساس CAST)** | مجاني بدون مفتاح | للتصفح والتنزيل البحثي المحدود | قوية جداً في مصر والشرق الأوسط (1960–1972) | **لا** — مرخصة للاستخدام غير التجاري / `CC BY-SA 4.0` مع ذكر المصدر (تُوقف في النسخة التجارية) |
| **USGS EROS CORONA (الأصلية 1960–1972)** | مجاني للمسوح المرقمنة مسبقاً، و**$30 لكل إطار** عند طلب المسح | نعم (ملفات TIFF خام، غير مرجعة جغرافياً `Un-georeferenced`) | شاملة لمصر (دقة 6–9 قدم في KH-4A/4B) | **نعم** — ملك عام (`Public Domain` بموجب الأمر التنفيذي 12951)، لكنها تحتاج إرجاعاً جغرافياً يدوياً ولا تُبث كطبقة XYZ جاهزة |

## التفاصيل والمصادر الرسمية المفتوحة
1. **Google Maps Platform Terms & Map Tiles API Policies:**
   - الروابط: https://cloud.google.com/maps-platform/terms • https://developers.google.com/maps/documentation/tile/policies • https://developers.google.com/maps/documentation/tile/usage-and-billing
   - **القرار:** طريقة `mt0.google.com/vt` الحالية وحفظ البلاطات دون إنترنت لا يتوافقان مع القسم 3.2.3 من شروط Google للنسخة التجارية. في النسخة التجارية يجب الانتقال إلى **Map Tiles API** الرسمي (بدون تخزين Offline، ودون وضع مفتاح API في المستودع العام).
2. **Esri World Imagery Wayback:**
   - الروابط: https://www.esri.com/arcgis-blog/products/arcgis-living-atlas/imagery/create-more-with-world-imagery-wayback • https://www.arcgis.com/home/item.html?id=903f0abe9c3b452dafe1ca5b8dd858b9
   - **القرار:** مناسبة جداً كشريط سنين للصور القديمة (2014–2026) مع إظهار اسم المصدر وسنة الإصدار على الخريطة، وبلا تخزين Offline لبلاطاتها في `sw.js` أو ذاكرة التطبيق.
3. **USGS EROS Declassified CORONA & CORONA Atlas:**
   - الرابط الرسمي: https://www.usgs.gov/centers/eros/science/usgs-eros-archive-declassified-data-declassified-satellite-imagery-1
   - **القرار:** صور USGS الأصلية ملك عام (`Public Domain`) ولكنها أشرطة بانورامية غير مرجعة جغرافياً. أما خرائط CORONA Atlas المرجعة جغرافياً فهي غير تجارية (`CC BY-SA 4.0` / Non-Commercial)، لذا تُربط بمفتاح تحكم واحد (`ALLOW_NON_COMMERCIAL_MAP_SOURCES`) لتُفصل فوراً في النسخة التجارية.
