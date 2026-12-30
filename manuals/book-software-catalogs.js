// ================= VOLUME 3: COMPLETE EXTERNAL ANALYSIS SOFTWARE CATALOGS =================
// Dedicated practical manuals for Golden Software Surfer, RES2DINV (2D), RES3DINV (3D), and Google Earth / GIS / Excel / Python.
window.ERT_BOOKS = window.ERT_BOOKS || {};

window.ERT_BOOKS.surferManual = function(ctx){
  const { T } = ctx;
  return T(`## الفصل 1: نظرة عامة على تصدير Surfer في ERT PRO AI 4000
! أسماء القوائم والأوامر قد تختلف حسب إصدار البرنامج، ولم تُجرَّب خطوات هذا الكتاب داخل البرنامج نفسه بعد. عند الاختلاف اعتمد على دليل الشركة المنتجة.

يُنتج البرنامج داخل حزمة التصدير الشاملة (ZIP) ملف **\`04_Surfer_*.dat\`** جاهزاً للفتح المباشر داخل **Golden Software Surfer** بترميز نصي قياسي (ASCII Whitespace/CSV) دون الحاجة لأي تعديل يدوي.

### هيكل الأعمدة في ملف \`04_Surfer_*.dat\` (واحد للخط وللمربع)
| العمود | الاسم | المعنى
| A | \`X_m\` | المسافة على الخط (م)
| B | \`Y_m\` | موضع الخط داخل المربع (م)، وهو 0 في الخط الواحد
| C | \`Depth_Z_m\` | العمق، موجب لأسفل
| D | \`Rho_Ohm_m\` | المقاومة الظاهرية (Ω·m)
| E, F | \`Lat\`, \`Lon\` | الإحداثيات
| G | \`Data_type\` | نوع البيانات (SIMULATION)
| H | \`Elev_rel_surface_m\` | العمق بإشارة سالبة (0 عند السطح)

+ تنبيه مهم حول عمود الارتفاع السالب (\`Elev_rel_surface_m\`): عند رسم مقطع 2D في Surfer استخدم \`X_m\` كمحور **X** و\`Elev_rel_surface_m\` كمحور **Y** و\`Rho_Ohm_m\` كقيمة **Z** حتى يظهر سطح الأرض في الأعلى والعمق يتجه للأسفل طبيعياً دون الحاجة لعكس المحور يدوياً.

@@PAGEBREAK@@
## الفصل 2: خطوة بخطوة — إنشاء الشبكة (Grid Data) واختيار خوارزمية الاستيفاء المثلى
1. افتح برنامج **Golden Software Surfer** ← **Home → Wizards → Create Grid** (في إصدارات أقدم: **Grid Data**).
2. اختر الملف المصدّر **\`04_Surfer_*.dat\`** واضغط Open.
3. في نافذة **Select Data**:
   - **Data Columns X:** اختر \`Column A (X_m)\`.
   - **Data Columns Y:** لمقطع 2D اختر \`Column H (Elev_rel_surface_m)\`؛ ولمسقط أفقي لشريحة عمق من المربع 3D اختر \`Column B (Y_m)\`، بعد ترشيح البيانات على شريحة عمق واحدة من \`Column C\`، وإلا اجتمعت عدة أعماق في الموقع نفسه.
   - **Data Columns Z:** اختر \`Column D (Rho_Ohm_m)\`.
4. **نصيحة ذهبية للمقاومة الكهربية (Log Transform):** لأن المقاومة الكهربية تتراوح لوغاريتمياً (مثلاً من 10 إلى 5000 Ω·m)، اختر **Z Transform → Log, save as linear** من صفحة Output عند إنشاء الشبكة: يحسب باللوغاريتم ويحفظ القيم بوحدة Ω·m (يحتاج إلى ثلاث نقاط موجبة على الأقل). إن حفظت القيم لوغاريتمية فلا تكتب عليها Ω·m. هذا الاختيار لتجنب إنتاج قيم مقاومة سالبة وهمية (Overshoot) بجوار الفراغات عالية المقاومة!

### مقارنة خوارزميات Gridding داخل Surfer لبيانات ERT
| الخوارزمية | المبدأ الرياضي | متى تختارها في الجيوفيزياء؟ | عيوب يجب الانتباه لها
| **Kriging (الأكثر اعتماداً)** | استيفاء جيوإحصائي مثالي يعتمد على Variogram | الخيار القياسي الأول لمقاطع ERT ورسومات الكونتور الجيولوجية | بطيئة نسبياً في الملفات الضخمة جداً (>50,000 نقطة)
| **Natural Neighbor** | وزن المساحات وفق تقسيم Voronoi الطبيعي | ممتازة للبيانات غير المنتظمة ومنع أي قفزات سالبة (Zero Overshoot) | لا تستقرئ خارج المضلع المحيط بالنقاط (Convex Hull)
| **Minimum Curvature** | سطح مرن بأقل انحناء ممكن | ممتازة للطبقات المائية الأفقية السلسة (Wenner / Schlumberger) | قد تُنتج قفزات زائدة (Overshoot) عند الحواف الحادة للفراغات
| **Inverse Distance (IDW)** | متوسط مرجح بمقلوب المسافة \`1/d^p\` | سريعة جداً للمعاينة السريعة في الميدان | تُنتج أثر «عين الثور» (Bull's-eye) حول نقاط القياس
| **Radial Basis Function (RBF)** | دوال أساسية متعددة التربيع (Multiquadric) | تعطي حدوداً حادة متوازنة للأهداف المركزة | تتطلب ضبط معامل التنعيم R²

5. اضبط **Grid Geometry**: اجعل المسافة بين عقد الشبكة (Spacing) مساوية لـ \`0.25 × a\` إلى \`0.5 × a\` للحصول على خطوط كونتور ناعمة ودقيقة، ثم احفظ ملف الشبكة \`.grd\`.

@@PAGEBREAK@@
## الفصل 3: رسم الخرائط الكونتورية، التلوين الجيوفيزيائي، والمجسمات 3D وقص الفراغات (Blanking)
### 3.1 إنشاء خريطة الكونتور والتلوين اللوغاريتمي (2D Contour & Color Relief)
1. من **Home → New Map → Contour** اختر ملف \`.grd\` الذي أنشأته.
2. في لوحة **Properties → Levels**:
   - فعّل **Fill Contours** لعرض الألوان الكاملة.
   - اضبط **Level Method** إلى **Logarithmic** (لوغاريتمي) لتوزيع الألوان بعدالة بين المياه (<50 Ω·m) والتربة (100–500 Ω·m) والصخر/الفراغ (>1500 Ω·m).
   - اختر **Fill Colors → Rainbow** (أزرق للموصل/الماء ← أخضر/أصفر للتربة ← أحمر/بنفسجي للصخر والفراغ) لمطابقة ألوان ERT PRO AI 4000 وRES2DINV.
   - فعّل **Color Scale** لإظهار مسطرة الألوان بوحدة \`Ω·m\`.
3. **إخفاء المثلثين السفليين الفارغين (Assign NoData / Blanking):** في مقاطع ERT يكون شكل التغطية شبه منحرف (يضيق مع العمق). استخدم **Grids → Edit → Assign NoData** مع ملف حدود \`.bln\` لشبه المنحرف حتى لا يعرض Surfer ألواناً وهمية في الزوايا غير المقاسة!

### 3.2 إنشاء المجسم ثلاثي الأبعاد (3D Surface & 3D View / Voxel)
- لسطح 3D: **Home → New Map → 3D Surface** ← اختر ملف \`.grd\` ← فعّل **Show Base** و**Overlays** (لإسقاط خطوط الكونتور فوق السطح 3D).
- لحجم 3D من مسح المربع (\`X, Y, Z, Rho\`): اختر **XYZC** في نافذة **Create Grid** بالأعمدة A ثم B ثم H، والقيمة C من العمود D، ثم افتح **3D View** واستخرج **Isosurfaces** لعزل الفراغات (>1500 Ω·m) أو الطبقات المشبعة (<45 Ω·m) بدقة ثلاثية الأبعاد.

### 3.3 إسقاط خريطة Google Earth KML وتصدير الصور النهائية
- أضف طبقة **Base from Data** واختر ملف **\`05_GoogleMaps_Earth_*.kml\`** المصدّر من برنامجنا لإظهار مواقع الأقطاب E1..En والخط مباشرة فوق الخريطة.
- للتصدير بجودة طباعة هندسية: **File → Export** ← اختر **PNG (300–600 DPI)** أو **PDF (Vector)** أو **GeoTIFF** لإدراجها في تقارير العملاء.`,
`## Chapter 1: Overview of Surfer Export in ERT PRO AI 4000
! Menu and command names may differ between versions, and the steps of this book have not been tried inside the program itself yet. Where they differ, follow the manual of its maker.

Every export bundle (ZIP) includes **\`04_Surfer_*.dat\`**, formatted directly for **Golden Software Surfer** as clean ASCII columns requiring zero manual reformatting.

### Column Schema of \`04_Surfer_*.dat\` (the same for a line and a square)
| Column | Name | Meaning
| A | \`X_m\` | Distance along the line (m)
| B | \`Y_m\` | Position of the line in the square (m), 0 for a single line
| C | \`Depth_Z_m\` | Depth, positive downward
| D | \`Rho_Ohm_m\` | Apparent resistivity (Ω·m)
| E, F | \`Lat\`, \`Lon\` | Coordinates
| G | \`Data_type\` | Kind of data (SIMULATION)
| H | \`Elev_rel_surface_m\` | Depth with a minus sign (0 at the surface)

+ Pro Tip: When gridding a 2D section in Surfer, map **X = \`X_m\`**, **Y = \`Elev_rel_surface_m\`**, and **Z = \`Rho_Ohm_m\`** so the ground surface naturally sits at the top (Y = 0) and depth increases downward without reversing the axis.

@@PAGEBREAK@@
## Chapter 2: Step-by-Step Gridding & Algorithm Selection
1. Open **Golden Software Surfer** → **Home → Wizards → Create Grid** (older versions: **Grid Data**) → choose **\`04_Surfer_*.dat\`**.
2. Map X, Y, and Z columns as above. For a plan view of a square, keep one depth slice of column C first, or several depths meet at the same place.
3. **Logarithmic Transform Best Practice:** Because resistivity spans orders of magnitude (10 to 5,000+ Ω·m), choose **Z Transform → Log, save as linear** on the Output page: it grids the logarithm and saves the values in Ω·m (at least three positive points are needed). If the values are saved as logarithms, do not label them Ω·m. This helps to prevent artificial negative-resistivity overshoot beside sharp cavities.

### Surfer Gridding Methods for ERT Data
| Method | Best Geophysical Use | Watch-out
| **Kriging (Recommended)** | Industry-standard variogram-based ERT contouring | Slower on >50,000-point datasets
| **Natural Neighbor** | Irregular spacing; guarantees zero negative overshoot | Does not extrapolate outside data convex hull
| **Minimum Curvature** | Smooth layered groundwater horizons (Wenner/Schlumberger) | Can overshoot near abrupt cavity edges
| **Inverse Distance (IDW)** | Fast field preview | Creates bull's-eye artifacts around points
| **Radial Basis Function** | Sharp isolated anomalies | Requires tuning smoothing R²

4. Set grid node spacing to \`0.25 × a\` – \`0.5 × a\` and save the \`.grd\` file.

@@PAGEBREAK@@
## Chapter 3: Contouring, Logarithmic Color Scales, Blanking & 3D Views
1. **Home → New Map → Contour** → open your \`.grd\`.
2. Under **Properties → Levels**, enable **Fill Contours**, set **Level Method = Logarithmic**, pick the **Rainbow** colormap (blue low → green/yellow mid → red/purple high), and enable **Color Scale** in \`Ω·m\`.
3. **Mask Unmeasured Corners (Assign NoData):** ERT sensitivity forms a trapezoid narrowing with depth. Apply **Grids → Edit → Assign NoData** using a trapezoid \`.bln\` polygon so Surfer never displays extrapolated colors outside measured sensitivity.
4. **3D Surface & Voxel Slices:** Use **3D Surface** for relief or **Create Grid → XYZC** (columns A, B, H, value C from column D) **→ 3D View → Isosurfaces** on 3D Square exports to isolate high-resistivity voids (>1500 Ω·m) or conductive aquifers (<45 Ω·m).
5. Overlay **\`05_GoogleMaps_Earth_*.kml\`** as a Base layer and export at **300–600 DPI PNG / Vector PDF / GeoTIFF**.`);
};

window.ERT_BOOKS.res2dinvManual = function(ctx){
  const { T } = ctx;
  return T(`## الفصل 1: صيغة ملف \`02_RES2DINV_*.dat\` (General Array Type 11)
! أسماء القوائم والأوامر قد تختلف حسب إصدار البرنامج، ولم تُجرَّب خطوات هذا الكتاب داخل البرنامج نفسه بعد. عند الاختلاف اعتمد على دليل الشركة المنتجة.

يصدّر ERT PRO AI 4000 ملف **\`02_RES2DINV_*.dat\`** مطابقاً تماماً لمواصفة **Geotomo RES2DINV General Array (Array Type 11)** المنشورة والمختبرة آلياً في \`tests/formats.py\`:
- **السطر 1:** عنوان المسح بأحرف ASCII قياسية.
- **السطر 2:** أصغر مسافة بين الأقطاب \`a\` بالمتر (بـ 4 خانات عشرية).
- **السطر 3:** رقم نوع المصفوفة \`11\` (General Array — يقبل أي توليفة رباعية أو ثلاثية أو ثنائية وأي خط مختلط مثل Full Matrix!).
- **السطر 4:** النوع الفرعي: رقم المصفوفة عندما تكون كل القراءات من نوع واحد (Wenner-Alpha = 1، Pole-Pole = 2، Dipole-Dipole = 3، Wenner-Beta = 4، Wenner-Gamma = 5، Pole-Dipole = 6، Wenner-Schlumberger = 7، Multi-Gradient = 15)، و\`0\` للخليط مثل Full Matrix وReciprocal QC. ثم سطر تسمية \`Type of measurement (0=app. resistivity, 1=resistance)\` متبوعاً بـ \`0\`.
- **السطر التالي:** العدد الكلي للقراءات الصالحة (تُستبعد القراءات الصفرية أو المفقودة تلقائياً).
- **صفوف البيانات:**
  - **للمصفوفات الرباعية** (Wenner, Schlumberger, Dipole-Dipole, Gradient, Full Matrix, Reciprocal): يبدأ الصف بالرقم \`4\` متبوعاً بإحداثيات \`(x, z)\` للأقطاب الأربعة \`A, B, M, N\` ثم المقاومة الظاهرية \`ρa\` (10 أرقام في الصف).
  - **لمصفوفة Pole-Dipole:** يبدأ الصف بالرقم \`3\` متبوعاً بإحداثيات 3 أقطاب فقط \`A, M, N\` ثم \`ρa\` (8 أرقام في الصف — القطب البعيد B يُستبعد حسب مواصفة RES2DINV).
  - **لمصفوفة Pole-Pole:** يبدأ الصف بالرقم \`2\` متبوعاً بإحداثيات قطبين فقط \`A, M\` ثم \`ρa\` (6 أرقام في الصف — القطبين البعيدين B وN يُستبعدان تلقائياً).
- **الإغلاق:** خمسة أصفار ختامية (\`0\`) لإنهاء الملف وفق الدليل الرسمي.

@@PAGEBREAK@@
## الفصل 2: خطوات العمل الاحترافية داخل RES2DINV من الاستيراد حتى المقطع المعكوس
### الخطوة 1: قراءة الملف وفحص البيانات الشاذة (Error Statistics)
1. افتح RES2DINV ← **File → Read data file** ← اختر \`02_RES2DINV_*.dat\`.
2. ملف المصفوفة الواحدة يحمل رقمها في السطر 4، ودليل البرنامج يتيح معه عرض شبه المقطع وأمر **Exterminate bad data points**. أما ملف الخليط (Full Matrix وReciprocal QC) فنوعه الفرعي 0، ولا يُعرض كشبه مقطع ولا يعمل معه هذا الأمر. لذلك مع الخليط:
   - اعمل عكسًا أوليًا مع **robust data constraint**.
   - افتح أداة **Error Statistics**، وراجع النقاط ذات الخطأ الكبير (مثلًا فوق 100%). قارنها بقائمة الأقطاب الحمراء قبل استبعادها.
   - احفظ النسخة المنقّحة باسم جديد دون مسح الملف الأصلي، ثم أعد العكس.

### الخطوة 2: اختيار نوع العكس الرياضي — L2 Smooth أم L1 Robust؟ (أهم قرار علمي!)
افتح قائمة **Inversion → Inversion methods and settings → Select robust inversion**:
| المعيار | عكس L2 القياسي (Smoothness-Constrained / Occam) | عكس L1 الحاد (Robust Blocky Inversion)
| دالة الهدف الرياضية | يقلل مجموع مربعات الأخطاء \`Σ(Δρ)²\` | يقلل مجموع القيم المطلقة \`Σ|Δρ|\`
| شكل الحدود الناتجة | انتقالات تدريجية ناعمة | حدود حادة وزوايا واضحة جداً
| متى يُستخدم؟ | **المياه الجوفية، الطبقات الرسوبية المتدرجة، الرطوبة، التلوث المنتشر** | **الفراغات والكهوف والأنفاق، الغرف والجدران المدفونة، عروق الكوارتز، الفوالق الحادة**
| الحساسية للضوضاء | يتأثر بشدة بالنقاط الشاذة (Outliers) | مقاوم جداً للضوضاء والنقاط الشاذة (Robust Data Constraint)

+ توصية عملية: في مشاريع الفراغات والعروق والمنشآت المدفونة فعّل دائماً **Use robust data constraint (L1)** + **Use robust model constraint (L1)**، واحفظ النتيجتين (L1 وL2) للمقارنة العلمية.

### الخطوة 3: تحسين الشبكة ومعامل التخميد والطبوغرافيا
- **Mesh Refinement:** افتح **Inversion → Model discretization → Use model refinement** واختر **Model cells with widths of half the unit spacing** عندما توجد تغيرات سطحية حادة أو فراغات ضيقة (Dipole-Dipole).
- **Damping Factor (λ):** القيمة الابتدائية القياسية \`0.15\` والحد الأدنى \`0.03\`؛ في المواقع كثيرة الضوضاء ارفعها إلى \`0.25–0.30\` لمنع تذبذب النموذج (Overfitting).
- **Topography:** إذا كان الخط مائلاً (>10%) أضف بيانات الارتفاع في نهاية ملف \`.dat\` واختر **Finite-Element method** مع **Distorted finite-element grid**.

@@PAGEBREAK@@
## الفصل 3: تشغيل العكس وقراءة اللوحات الثلاث وفحص عمق التحري (DOI)
1. اضغط **Inversion → Carry out inversion** واحفظ ملف النتيجة \`.inv\`.
2. راقب تطور خطأ **RMS / Abs error** عبر التكرارات (Iterations 1 → 5):
   - يُتوقع هبوط الخطأ بسرعة في التكرارات 1–3 ثم استقراره؛ توقف عند التكرار الذي يقل فيه التحسن عن 5% (عادة Iteration 4 أو 5) لتجنب تضخيم الضوضاء.
3. **قراءة الشاشة الثلاثية في RES2DINV** (مع النوع الفرعي 0 قد لا تظهر لوحتا شبه المقطع، ويبقى المقطع المعكوس وقيمة الخطأ):
   - **اللوحة العليا:** شبه المقطع المقاس (Measured Apparent Resistivity Pseudosection).
   - **اللوحة الوسطى:** شبه المقطع المحسوب من النموذج (Calculated Pseudosection) — يجب أن يتطابق بصرياً مع العليا.
   - **اللوحة السفلى:** **نموذج المقاومة الحقيقية المعكوس (Inverse Model Resistivity Section)** — هو أساس التفسير، لكنه حل واحد من عدة حلول ممكنة، ويُراجع مع جيولوجيا الموقع.
4. **اختبار عمق التحري الموثوق (DOI — Oldenburg & Li 1999):** افتح **Display → Show inversion results → Display model sensitivity / DOI**. المناطق ذات الحساسية الضعيفة جداً قرب الحواف والعمق السفلي لا يُبنى عليها قرار حفر.
5. **تصدير المقطع المعكوس إلى Surfer:** من **Display → Save data in XYZ format** تحصل على إحداثيات المقاومة الحقيقية المعكوسة (وليس الظاهرية فقط) لعمل خرائط عرض فاخرة في Surfer!`,
`## Chapter 1: \`02_RES2DINV_*.dat\` Format (General Array Type 11)
! Menu and command names may differ between versions, and the steps of this book have not been tried inside the program itself yet. Where they differ, follow the manual of its maker.

ERT PRO AI 4000 exports **\`02_RES2DINV_*.dat\`** strictly conforming to the published **Geotomo RES2DINV General Array (Type 11)** specification, verified automatically by \`tests/formats.py\`:
- Header: ASCII title, unit electrode spacing \`a\` (4 decimals), Array Type \`11\`, sub-array number (Wenner-Alpha 1, Pole-Pole 2, Dipole-Dipole 3, Wenner-Beta 4, Wenner-Gamma 5, Pole-Dipole 6, Wenner-Schlumberger 7, Multi-Gradient 15; \`0\` for a mixture such as Full Matrix or Reciprocal QC), apparent resistivity flag \`0\`, valid datum count (zero/missing values omitted), x-location flag \`1\`, IP flag \`0\`.
- Data rows: \`4\` electrodes (10 values) for standard 4-electrode & Full Matrix arrays; \`3\` electrodes (8 values: A, M, N) for **Pole-Dipole**; \`2\` electrodes (6 values: A, M) for **Pole-Pole**; terminated by five closing zeros.

@@PAGEBREAK@@
## Chapter 2: Professional RES2DINV Workflow
1. **Load & Clean:** **File → Read data file**. A file of one array carries its number on line 4, and the maker's manual then allows the pseudosection and **Exterminate bad data points**. A mixture (Full Matrix, Reciprocal QC) has sub-array type 0: it is not shown as a pseudosection and that command does not work with it. For a mixture, run a first inversion with the **robust data constraint**, open **Error Statistics**, compare the points of large misfit (for example over 100%) with the red electrodes, save the trimmed data under a new filename and invert again.
2. **Choose L2 Smooth vs. L1 Robust Inversion (**Inversion → Select robust inversion**):**
   - **L2 Smooth (Occam):** Best for gradual groundwater transitions, sedimentary strata, and diffuse moisture plumes.
   - **L1 Robust (Blocky):** Essential for sharp cavities, caves, tunnels, buried walls, quartz veins, and abrupt faults; also strongly resistant to residual data outliers.
3. **Mesh & Damping:** Enable half-unit cell width refinement (**Model discretization → Use model refinement**) for sharp shallow anomalies; keep initial damping \`λ = 0.15\` (raise to \`0.25–0.30\` in noisy urban sites); use Finite-Element topography whenever slope exceeds 10%.

@@PAGEBREAK@@
## Chapter 3: Inversion, 3-Panel Audit & DOI Sensitivity
1. Run **Inversion → Carry out inversion** and stop when RMS/Abs error stabilizes (typically Iteration 4–5) to prevent overfitting noise.
2. Inspect the panels (with sub-array type 0 the two pseudosections may be missing; the inverse model and its error remain): Measured Pseudosection (top), Calculated Pseudosection (middle — must closely match top), and **Inverse Model Resistivity Section (bottom — the basis of interpretation, but one of several possible solutions)**.
3. Inspect **Display → Model Sensitivity / DOI** to verify that interpreted anomalies lie inside high-sensitivity zones.
4. Export true inverted XYZ points via **Display → Save data in XYZ format** to plot publication-grade sections in Golden Software Surfer.`);
};

window.ERT_BOOKS.res3dinvManual = function(ctx){
  const { T } = ctx;
  return T(`## الفصل 1: متى وكيف يُنتَج ملف \`03_RES3DINV_*.dat\`؟
! أسماء القوائم والأوامر قد تختلف حسب إصدار البرنامج، ولم تُجرَّب خطوات هذا الكتاب داخل البرنامج نفسه بعد. عند الاختلاف اعتمد على دليل الشركة المنتجة.

يولّد ERT PRO AI 4000 ملف **\`03_RES3DINV_*.dat\`** تلقائياً داخل حزمة التصدير (ZIP) عندما تقوم بمسح **مربع ثلاثي الأبعاد (3D Square Survey)** وحفظ **خطين متوازيين على الأقل** (ويوصى بـ 5 إلى 9 خطوط متوازية بمسافة بينية ≤ \`1.5 × a\` للحصول على حجم ثلاثي الأبعاد عالي الدقة).
- يتضمن الملف ترويسة RES3DINV القياسية مع سطري \`Type of measurement\` وإحداثيات \`(x, y)\` لكل قطب على الخط في كل قراءة (قطبان أو ثلاثة أو أربعة حسب المصفوفة)، منتهياً بالأصفار الختامية المعتمدة، ومختبراً آلياً في \`tests/formats.py\`.

@@PAGEBREAK@@
## الفصل 2: خطوات العكس الحجمي ثلاثي الأبعاد داخل RES3DINV
1. افتح برنامج **RES3DINV** ← **File → Read data file** ← اختر \`03_RES3DINV_*.dat\`.
2. **الخطوط الإضافية:** ملفنا يجمع خطوط المربع المتوازية جاهزة. أما ضم خطوط ثنائية أخرى في ملف ثلاثي الأبعاد فيتم من برنامج **RES2DINV** نفسه (راجع دليله)، وضم ملفات ثلاثية الأبعاد جاهزة يتم من **File → Data conversion options → Combine 3-D files into a single data set**.
3. **ضبط إعدادات العكس 3D:**
   - افتح **Inversion → Inversion methods and settings**.
   - للأهداف الحادة (غرف، كهوف، أنفاق، كتل خام مركزة): فعّل **L1 Robust Inversion (Blocky 3D)** مع **Incomplete Gauss-Newton** للسرعة والدقة معاً.
   - للأحواض المائية والجيولوجيا المتدرجة: استخدم **L2 Smoothness-Constrained 3D**.
   - في الشبكات الضخمة (مثلاً 64 أو 128 قطباً × عدة خطوط): فعّل **Multi-core / Parallel solver** واضبط **Half-size blocks** فقط إذا توفرت ذاكرة RAM كافية (≥ 16 GB).
4. اضغط **Inversion → Carry out inversion** وانتظر اكتمال التكرارات (4–6 تكرارات).

@@PAGEBREAK@@
## الفصل 3: استعراض الشرائح الأفقية والعمودية واستخراج المجسمات 3D (Isosurfaces)
1. **الشرائح الأفقية حسب العمق (Horizontal Depth Slices — X/Y):** من **Display → Horizontal slices** استعرض الخريطة طبقة بعد طبقة (مثلاً 0–2 م، 2–4 م، 4–7 م، 7–11 م...) لتحديد الشكل الأفقي الحقيقي للغرفة أو الفراغ أو الخزان.
2. **المقاطع الرأسية (Vertical Slices — X/Z وY/Z):** استعرض المقاطع الطولية والعرضية للتأكد من سقف وقاع الشذوذ وسمكه الرأسي.
3. **التصدير لبرامج العرض ثلاثي الأبعاد (Voxler / Surfer 3D / ParaView):**
   - من نافذة **Display** اختر **File → Model Export**، ثم صيغة XYZ أو صيغة VTK لبرنامج ParaView، واحفظ نموذج المقاومة 3D.
   - افتحه في **Golden Software Voxler** أو **Surfer 3D View** أو **ParaView** وأضف مرشّح **Isosurface** عند القيمة المستهدفة (مثلاً \`> 1,500 Ω·m\` لعزل الفراغات والكهوف كمجسم صلب ثلاثي الأبعاد، أو \`< 40 Ω·m\` لعزل عدسة المياه الجوفية).
! تحذير مهم: عندما تكون المسافة بين الخطوط المتوازية أكبر من \`2 × a\`، قد تُخفي فجوة الاستيفاء بين الخطوط أهدافاً ضيقة أو تُظهرها ممدودة؛ التزم بكثافة الخطوط «ممتاز» داخل نافذة المربع 3D.`,
`## Chapter 1: Generating \`03_RES3DINV_*.dat\`
! Menu and command names may differ between versions, and the steps of this book have not been tried inside the program itself yet. Where they differ, follow the manual of its maker.

ERT PRO AI 4000 automatically emits **\`03_RES3DINV_*.dat\`** inside the export ZIP whenever a **3D Square Survey** has **at least 2 saved parallel lines** (5–9 lines spaced ≤ \`1.5 × a\` recommended for crisp 3D imaging). The file follows the published RES3DINV header and the \`(x, y)\` place of every electrode on the line (two, three or four, by the array), verified by \`tests/formats.py\`.

@@PAGEBREAK@@
## Chapter 2: Running 3D Volumetric Inversion in RES3DINV
1. Open **RES3DINV** → **File → Read data file** → load \`03_RES3DINV_*.dat\`.
2. Our file already joins the parallel lines of the square. Other 2-D lines are combined into a 3-D file by **RES2DINV** (see its manual); ready 3-D files are joined with **File → Data conversion options → Combine 3-D files into a single data set**.
3. Configure **Inversion → Inversion methods and settings**:
   - Use **L1 Robust (Blocky 3D)** with **Incomplete Gauss-Newton** for sharp chambers, cavities, tunnels, or concentrated ore bodies.
   - Use **L2 Smooth 3D** for regional groundwater basins and layered soils.
4. Run **Inversion → Carry out inversion** for 4–6 iterations until RMS/Abs error stabilizes.

@@PAGEBREAK@@
## Chapter 3: Horizontal Depth Slices, Vertical Cuts & 3D Isosurfaces
1. **Horizontal Slices (X/Y):** Inspect layer-by-layer depth slices to trace exact plan-view target geometry.
2. **Vertical Cuts (X/Z & Y/Z):** Verify anomaly roof, floor, and true vertical thickness.
3. **3D Visualization Export:** In the **Display** window choose **File → Model Export**, then XYZ or VTK, and load into **Surfer 3D View**, **Voxler**, or **ParaView** to extract solid **Isosurfaces** (e.g., \`> 1,500 Ω·m\` for air voids or \`< 40 Ω·m\` for aquifers).`);
};

window.ERT_BOOKS.gisEarthManual = function(ctx){
  const { T } = ctx;
  return T(`## الفصل 1: الدليل الشامل لجميع ملفات التصدير الثمانية داخل حزمة المشروع (ZIP)
عند حفظ أو تصدير أي مسح من **ERT PRO AI 4000** تحصل على حزمة ملفات موحّدة ومنظّمة جاهزة لكل برامج التحليل والخرائط والجامعات:

| رقم الملف | الاسم / الصيغة | البرامج المتوافقة | الوظيفة العلمية والتشغيلية الكاملة |
| **01** | \`01_Report_*.pdf / .html\` | PDF / المتصفح / Word | التقرير الفني والهندسي النهائي (بيانات الموقع، المصفوفة، المقطع، الأهداف، إشعار المحاكاة) |
| **02** | \`02_RES2DINV_*.dat\` | RES2DINV (2D), ResIPy | صيغة Geotomo General Array Type 11 (تدعم 2، 3، أو 4 أقطاب والمصفوفة الكاملة وReciprocal QC) |
| **03** | \`03_RES3DINV_*.dat\` | RES3DINV (3D) | يُولَّد تلقائياً للمربع ثلاثي الأبعاد (خطان متوازيان فأكثر) بإحداثيات \`(x, y)\` كاملة |
| **04** | \`04_Surfer_*.dat\` | Golden Software Surfer, Voxler | جدول ASCII جاهز (X, Y, Depth_Z, Rho, Lat, Lon, Data_type, Elev_rel_surface) |
| **05** | \`05_GoogleMaps_Earth_*.kml\` | Google Earth Pro, QGIS, ArcGIS | خط المسح، الأقطاب \`E1..En\` المنحنية/المستقيمة، ودبابيس الشذوذ فوق صور الأقمار الصناعية |
| **06** | \`06_Universal_Analysis_*.txt\` | MATLAB, R, Python, برامج جامعية | ملف نصي شامل يبدأ ببيانات التعريف ثم جدول مفصول بـ Tab ثم ملخص الأهداف |
| **07** | \`07_Excel_Data_*.csv\` | Microsoft Excel, LibreOffice, Python | جدول قياسي لفرز القراءات، الفلترة الإحصائية، وحساب الانحراف والخطأ النسبي |
| **08** | \`08_Project_Backup_*.ert.json\` | ERT PRO AI 4000 | نسخة احتياطية كاملة للمشروع لإعادة فتحه أو نقله بين الأجهزة والهواتف دون فقدان أي بيانات |

+ تنبيه أكاديمي مهم: كل ملفات البيانات الصادرة دون اتصال عتاد حقيقي تحمل الوسم الصريح **\`SIMULATION\`** التزاماً بالأمانة العلمية وعدم الخلط بين المحاكاة والقياسات الحقلية.

@@PAGEBREAK@@
## الفصل 2: مقارنة شاملة لبرامج التحليل والعكس الرياضي (التجارية ومفتوحة المصدر)
يوضح الجدول التالي أهم البرامج المعتمدة عالمياً في الجامعات والشركات الجيوفيزيائية وكيفية توظيف ملفاتنا مع كل منها:

| البرنامج | الترخيص | الأبعاد | أبرز المميزات العلمية | أنسب ملف من حزمتنا |
| **RES2DINV** | تجاري | 2D (+ IP) | المعيار الصناعي الأشهر؛ يدعم L1/L2 وDOI والطبوغرافيا | \`02_RES2DINV_*.dat\` |
| **RES3DINV** | تجاري | 3D (+ IP) | عكس حجمي ثلاثي الأبعاد للشرائح الأفقية والعمودية | \`03_RES3DINV_*.dat\` |
| **Golden Software Surfer** | تجاري | 2D / 3D | خرائط كونتور احترافية (Kriging)، Blanking، وVoxel 3D | \`04_Surfer_*.dat\` |
| **PyGIMLi / BERT** | **مفتوح المصدر (مجاني)** | 2D / 3D | مكتبة Python جامعية متقدمة للعناصر المحدودة (FEM) والعكس المشترك | \`02_RES2DINV_*.dat\` / \`07_*.csv\` |
| **ResIPy** | **مفتوح المصدر (مجاني)** | 2D / 3D (+ IP) | واجهة رسومية سهلة مبنية على R2/cR2 مثالية للطلاب والأبحاث | \`02_RES2DINV_*.dat\` / \`07_*.csv\` |
| **SimPEG** | **مفتوح المصدر (مجاني)** | 2D / 3D | إطار عمل بحثي متعدد الفيزياء (ERT/IP/EM/Gravity) بلغة Python | \`07_Excel_Data_*.csv\` |
| **EarthImager 2D/3D** | تجاري (AGI) | 2D / 3D | عكس سريع للقياسات الميدانية وتحليل الإحصاءات | \`07_Excel_Data_*.csv\` |
| **AarhusInv / Workbench** | أكاديمي / تجاري | 1D / 2D / 3D | رائد في نماذج الطبقات المقيدة مكانياً (SCI/LCI) | \`06_*.txt\` / \`07_*.csv\` |
| **E4D** | مفتوح المصدر (PNNL) | 3D / 4D | مصمم للحوسبة المتوازية والمراقبة الزمنية (Time-lapse) | \`07_Excel_Data_*.csv\` |
| **ParaView** | مفتوح المصدر (مجاني) | 3D | استعراض الأسطح المتساوية (Isosurfaces) والشرائح من ملفات VTK | نموذج \`.vtk\` من RES3DINV |
| **QGIS / Google Earth Pro** | مجاني | خرائط GIS | دمج خطوط المسح مع DEM والآبار والصور التاريخية | \`05_GoogleMaps_Earth_*.kml\` |

@@PAGEBREAK@@
## الفصل 3: فتح \`05_GoogleMaps_Earth_*.kml\` في Google Earth Pro وQGIS
1. **Google Earth Pro:** انقر نقراً مزدوجاً على الملف أو اسحبه داخل النافذة لعرض مسار الخط (أو خطوط المربع 3D) ودبابيس الأقطاب \`E1..En\` والأهداف المكتشفة فوق صور الأقمار الصناعية. استخدم **Historical Imagery** لمراجعة تغير الأرض عبر السنوات (ردم قديم، مجرى سيل، حفر سابق).
2. **QGIS / ArcGIS:** اسحب ملف KML إلى لوحة **Layers** وادمجْه مع نماذج الارتفاع الرقمية (DEM) والخرائط الجيولوجية ومواقع الآبار لعمل خريطة موقع أكاديمية متكاملة.

## الفصل 4: تحليل ملفات \`07_Excel_Data_*.csv\` و\`06_Universal_Analysis_*.txt\` عملياً
### 4.1 Microsoft Excel / LibreOffice Calc
- افتح \`07_Excel_Data_*.csv\` مباشرة بترميز \`UTF-8\`.
- نفّذ **Filter** على عمود نوع المصفوفة أو نسبة الخطأ، واحسب **المتوسط (AVERAGE)** و**الانحراف المعياري (STDEV.S)**، وارسم مخطط **Scatter** لعرض منحنى السبر (VES) أو القطاع الأفقي (Profile) بمحور لوغاريتمي.

### 4.2 سير عمل Python البحثي (\`pandas\` / \`PyGIMLi\` / \`ResIPy\`)
- اقرأ البيانات بسطر واحد:
  \`import pandas as pd; df = pd.read_csv("07_Excel_Data_....csv")\`
- افحص الإحصاءات السريعة والقيم الشاذة قبل العكس:
  \`df.describe()\` و\`df[df["Rho_Ohm_m"] > 0]\`.
- يمكن تمرير ملف \`02_RES2DINV_*.dat\` مباشرة إلى **ResIPy** أو تحويله لمحرك **PyGIMLi** لتنفيذ عكس بحثي مفتوح المصدر وتوليد أشكال نشر علمي بدقة **600 DPI**.

### 4.3 النسخة الاحتياطية \`08_Project_Backup_*.ert.json\` وإدارة الأرشيف
- تحفظ كامل المشروع وإحداثياته وبيانات العميل وإعدادات العرض.
- للاستعادة على أي جهاز (متصفح، ويندوز، أندرويد): افتح **الملفات المحفوظة ← استعادة نسخة احتياطية** واختر ملف \`.ert.json\`.
- **قاعدة النسخ الاحتياطي (3-2-1):** احتفظ بنسخة على الجهاز، ونسخة على فلاشة USB، ونسخة سحابية مشفّرة.`,

`## Chapter 1: Complete Guide to All 8 Exported Project Files (ZIP Bundle)
Every export from **ERT PRO AI 4000** produces a standardized, analysis-ready bundle for universities, consultants, and GIS teams:

| # | Filename / Format | Compatible Software | Complete Scientific & Operational Purpose |
| **01** | \`01_Report_*.pdf / .html\` | PDF Viewer / Browser / Word | Final engineering report (site metadata, array, section, anomalies, simulation notice) |
| **02** | \`02_RES2DINV_*.dat\` | RES2DINV (2D), ResIPy | Geotomo General Array Type 11 (2, 3, or 4 electrodes, Full Matrix, Reciprocal QC) |
| **03** | \`03_RES3DINV_*.dat\` | RES3DINV (3D) | Auto-generated for 3D Square surveys (≥2 parallel lines) with full \`(x, y)\` coordinates |
| **04** | \`04_Surfer_*.dat\` | Golden Software Surfer, Voxler | Clean ASCII table (X, Y, Depth_Z, Rho, Lat, Lon, Data_type, Elev_rel_surface) |
| **05** | \`05_GoogleMaps_Earth_*.kml\` | Google Earth Pro, QGIS, ArcGIS | Survey line(s), curved/straight \`E1..En\` electrode pins, and flagged anomalies |
| **06** | \`06_Universal_Analysis_*.txt\` | MATLAB, R, Python, Custom Tools | Header metadata + Tab-separated data table + anomaly summary |
| **07** | \`07_Excel_Data_*.csv\` | Excel, LibreOffice, Python | Standard tabular dataset for sorting, QC filtering, and statistical plots |
| **08** | \`08_Project_Backup_*.ert.json\` | ERT PRO AI 4000 | Complete lossless project archive for cross-device backup and restore |

+ Academic Integrity Notice: Every file exported without live hardware attached carries the explicit **\`SIMULATION\`** tag so simulated models are never confused with physical field data.

@@PAGEBREAK@@
## Chapter 2: Comprehensive Analysis & Inversion Software Matrix
| Software | License | Dimensions | Key Scientific Strengths | Best File from Bundle |
| **RES2DINV** | Commercial | 2D (+ IP) | Industry benchmark; L1/L2 inversion, DOI, topography | \`02_RES2DINV_*.dat\` |
| **RES3DINV** | Commercial | 3D (+ IP) | Volumetric 3D inversion with horizontal & vertical slices | \`03_RES3DINV_*.dat\` |
| **Golden Software Surfer** | Commercial | 2D / 3D | Publication contouring (Kriging), blanking, 3D voxels | \`04_Surfer_*.dat\` |
| **PyGIMLi / BERT** | **Open-Source (Free)** | 2D / 3D | University-grade Python FEM & coupled inversion framework | \`02_RES2DINV_*.dat\` / \`07_*.csv\` |
| **ResIPy** | **Open-Source (Free)** | 2D / 3D (+ IP) | Intuitive GUI wrapping R2/cR2; ideal for teaching & research | \`02_RES2DINV_*.dat\` / \`07_*.csv\` |
| **SimPEG** | **Open-Source (Free)** | 2D / 3D | Multi-physics Python inversion (ERT/IP/EM/Gravity) | \`07_Excel_Data_*.csv\` |
| **EarthImager 2D/3D** | Commercial (AGI) | 2D / 3D | Fast field inversion and statistical data audit | \`07_Excel_Data_*.csv\` |
| **AarhusInv / Workbench** | Academic / Comm. | 1D / 2D / 3D | Spatially & laterally constrained inversion (SCI/LCI) | \`06_*.txt\` / \`07_*.csv\` |
| **E4D** | Open-Source (PNNL) | 3D / 4D | Parallel HPC inversion & 4D time-lapse monitoring | \`07_Excel_Data_*.csv\` |
| **ParaView** | Open-Source (Free) | 3D | Solid isosurfaces and volumetric slicing via VTK | \`.vtk\` export from RES3DINV |
| **QGIS / Google Earth Pro** | Free | GIS Mapping | Overlay survey lines with DEMs, boreholes & historical imagery | \`05_GoogleMaps_Earth_*.kml\` |

@@PAGEBREAK@@
## Chapter 3: Using \`05_GoogleMaps_Earth_*.kml\` in Google Earth Pro & QGIS
1. **Google Earth Pro:** Double-click to inspect exact lines, bent-line \`E1..En\` pins, and anomalies over satellite imagery. Use **Historical Imagery** to detect old earthworks, buried channels, or terrain changes.
2. **QGIS / ArcGIS:** Drag-and-drop into **Layers** to combine ERT surveys with DEMs, geological maps, and borehole logs.

## Chapter 4: Analyzing CSV, TXT & Project Backups in Excel, Python & MATLAB
- **Excel / LibreOffice:** Open \`07_Excel_Data_*.csv\` (UTF-8) to filter by array or error, compute mean/std dev, and plot logarithmic VES/Profile scatter charts.
- **Python (\`pandas\` / \`PyGIMLi\` / \`ResIPy\`):** Load with \`import pandas as pd; df = pd.read_csv("07_Excel_Data_....csv")\`, inspect \`df.describe()\`, filter positive resistivity values, and export 600 DPI publication figures.
- **\`08_Project_Backup_*.ert.json\`:** Restore any project across browser, Windows, and Android via **Saved Files → Restore Backup**. Follow the **3-2-1 backup rule** (device + USB flash + encrypted cloud copy).`);
};

window.ERT_BOOKS.auxAnalysisSoftware = function(ctx){
  const { T } = ctx;
  return T(`## 1. برامج التحليلية المساعدة — كتالوجاتنا + الكتالوجات والمواقع الأصلية
يجمع هذا القسم **كتالوجات ERT OS 4000 التشغيلية** مع **الكتالوجات والمواقع الرسمية الأصلية للتحميل والتوثيق** لكل برامج الفحص والعكس الرياضي والخرائط، بالإضافة إلى **مجلد التثبيت المحلي** لوضع نسخك المرخّصة الجاهزة للتثبيت على الحاسوب.

## 2. مجلد البرامج الجاهزة للتثبيت المحلي (\`tools/installers/\`)
لحفظ الخصوصية وحقوق الترخيص وعدم رفع ملفات تثبيت تجارية إلى GitHub، خصّصنا مجلد **\`tools/installers/\`** بجانب البرنامج / على فلاشة التثبيت لوضع نسخك المرخّصة من برامج الفحص التالية:
| البرنامج | اسم المجلد/الملف المقترح محلياً | ملف الإدخال من حزمة التصدير (ZIP) | الحالة |
| **Golden Software Surfer** | \`tools/installers/Surfer_Setup.exe\` | \`04_Surfer_*.dat\` | ضع نسختك المرخّصة هنا |
| **RES2DINV (2D)** | \`tools/installers/RES2DINV_Setup.exe\` | \`02_RES2DINV_*.dat\` | ضع نسختك المرخّصة هنا |
| **RES3DINV (3D)** | \`tools/installers/RES3DINV_Setup.exe\` | \`03_RES3DINV_*.dat\` | ضع نسختك المرخّصة هنا |
| **برامج إضافية اختيارية** | \`tools/installers/*.exe\` أو \`*.msi\` | \`05_*.kml / 06_*.txt / 07_*.csv\` | اختياري (QGIS / Google Earth / ParaView) |

! **تنبيه قانوني وأمني مهم:** لا يُرفق أي برنامج تجاري مقرصن أو غير مرخّص داخل المستودع؛ يوضع في مجلد \`tools/installers/\` فقط ما تملكه من **نسخ رسمية مرخّصة**، وتُستثنى ملفات \`.exe / .msi / .zip\` تلقائياً من Git.

@@PAGEBREAK@@
## 3. الكتالوجات الرسمية الأصلية ومواقع التحميل المباشرة
### أ. البرامج التجارية الأساسية (تتكامل مباشرة مع ملفات التصدير)
| البرنامج | كتالوجنا داخل المكتبة | الموقع الرسمي للتحميل | الكتالوج / التوثيق الرسمي الأصلي |
| **Golden Software Surfer** | كتالوج Surfer الكامل | https://www.goldensoftware.com/products/surfer | https://surferhelp.goldensoftware.com/ |
| **RES2DINV (2D Inversion)** | كتالوج RES2DINV الكامل | https://www.seequent.com/products-solutions/res2dinv/ | https://www.aarhusgeosoftware.dk/res2dinv |
| **RES3DINV (3D Inversion)** | كتالوج RES3DINV الكامل | https://www.seequent.com/products-solutions/res3dinv/ | https://www.aarhusgeosoftware.dk/res3dinv |
| **Golden Software Voxler** | ضمن كتالوج Surfer / 3D | https://www.goldensoftware.com/products/voxler | https://www.goldensoftware.com/support |
| **AGI EarthImager 2D / 3D** | مقارنة البرامج | https://www.agiusa.com/earthimager-2d | https://www.agiusa.com/earthimager-3d |
| **Aarhus Workbench / Inv** | مقارنة البرامج | https://www.aarhusgeosoftware.dk/aarhus-workbench | https://www.aarhusgeosoftware.dk/ |
| **MATLAB** | تحليل \`06_*.txt\` و\`07_*.csv\` | https://www.mathworks.com/products/matlab.html | https://www.mathworks.com/help/ |

### ب. البرامج العلمية المجانية ومفتوحة المصدر (مثالية للجامعات والأبحاث)
| البرنامج | المجال | الموقع الرسمي للتحميل / المستودع |
| **PyGIMLi / BERT** | عكس 2D/3D بالعناصر المحدودة (Python) | https://www.pygimli.org/ |
| **ResIPy** | واجهة رسومية سهلة للعكس 2D/3D وIP | https://gitlab.com/hkex/resipy |
| **SimPEG** | إطار عمل متعدد الفيزياء (ERT/IP/EM/Gravity) | https://simpeg.xyz/ |
| **E4D (PNNL)** | عكس متوازٍ 3D ومراقبة زمنية 4D | https://www.pnnl.gov/projects/e4d |
| **ParaView** | عرض المجسمات ثلاثية الأبعاد وVTK/Isosurface | https://www.paraview.org/download/ |
| **QGIS** | نظم معلومات جغرافية ودمج KML/DEM | https://qgis.org/download/ |
| **Google Earth Pro** | استعراض المواقع والصور التاريخية KML | https://www.google.com/earth/about/versions/#earth-pro |
| **LibreOffice Calc** | بديل مجاني لـ Excel لفتح \`07_*.csv\` | https://www.libreoffice.org/download/ |
| **Python / Anaconda** | تشغيل PyGIMLi وSimPEG وResIPy وpandas | https://www.python.org/downloads/ |`,

`## 1. Auxiliary Analysis Software — Our Catalogs & Original Official Catalogs
This dedicated volume pairs **ERT OS 4000's built-in operational catalogs** with **original manufacturer manuals, official download sites**, and a **local ready-to-install folder (\`tools/installers/\`)** for licensed field PC copies.

## 2. Local Ready-to-Install Folder (\`tools/installers/\`)
To respect software licensing and keep commercial binaries out of GitHub, place your **own licensed installers** inside **\`tools/installers/\`** next to the application or USB deployment drive:
| Software | Suggested Local Filename | Export Bundle Input | Status |
| **Golden Software Surfer** | \`tools/installers/Surfer_Setup.exe\` | \`04_Surfer_*.dat\` | Place your licensed copy here |
| **RES2DINV (2D)** | \`tools/installers/RES2DINV_Setup.exe\` | \`02_RES2DINV_*.dat\` | Place your licensed copy here |
| **RES3DINV (3D)** | \`tools/installers/RES3DINV_Setup.exe\` | \`03_RES3DINV_*.dat\` | Place your licensed copy here |
| **Optional Helpers** | \`tools/installers/*.exe\` or \`*.msi\` | \`05_*.kml / 06_*.txt / 07_*.csv\` | Optional (QGIS / Google Earth / ParaView) |

! **Licensing & Security Notice:** No cracked or unlicensed commercial software is ever committed to the repository. Only place properly licensed installers inside \`tools/installers/\`; \`.exe / .msi / .zip\` files in that folder are ignored by Git.

@@PAGEBREAK@@
## 3. Original Official Catalogs & Direct Download Links
### A. Core Commercial Platforms (Direct Export Compatibility)
| Software | Our Library Catalog | Official Download Page | Official Documentation / Catalog |
| **Golden Software Surfer** | Surfer Complete Catalog | https://www.goldensoftware.com/products/surfer | https://surferhelp.goldensoftware.com/ |
| **RES2DINV (2D Inversion)** | RES2DINV Complete Catalog | https://www.seequent.com/products-solutions/res2dinv/ | https://www.aarhusgeosoftware.dk/res2dinv |
| **RES3DINV (3D Inversion)** | RES3DINV Complete Catalog | https://www.seequent.com/products-solutions/res3dinv/ | https://www.aarhusgeosoftware.dk/res3dinv |
| **Golden Software Voxler** | Surfer / 3D Catalog | https://www.goldensoftware.com/products/voxler | https://www.goldensoftware.com/support |
| **AGI EarthImager 2D / 3D** | Software Comparison | https://www.agiusa.com/earthimager-2d | https://www.agiusa.com/earthimager-3d |
| **Aarhus Workbench / Inv** | Software Comparison | https://www.aarhusgeosoftware.dk/aarhus-workbench | https://www.aarhusgeosoftware.dk/ |
| **MATLAB** | \`06_*.txt\` & \`07_*.csv\` | https://www.mathworks.com/products/matlab.html | https://www.mathworks.com/help/ |

### B. Free & Open-Source Scientific Tools (Universities & Research)
| Software | Domain | Official Download / Repository |
| **PyGIMLi / BERT** | 2D/3D FEM inversion (Python) | https://www.pygimli.org/ |
| **ResIPy** | Intuitive 2D/3D ERT & IP GUI | https://gitlab.com/hkex/resipy |
| **SimPEG** | Multi-physics Python inversion (ERT/IP/EM/Gravity) | https://simpeg.xyz/ |
| **E4D (PNNL)** | Parallel 3D & 4D time-lapse inversion | https://www.pnnl.gov/projects/e4d |
| **ParaView** | 3D scientific isosurfaces & VTK visualization | https://www.paraview.org/download/ |
| **QGIS** | GIS mapping with KML & DEM overlays | https://qgis.org/download/ |
| **Google Earth Pro** | Satellite & historical imagery (KML) | https://www.google.com/earth/about/versions/#earth-pro |
| **LibreOffice Calc** | Free Excel alternative for \`07_*.csv\` | https://www.libreoffice.org/download/ |
| **Python / Anaconda** | Runtime for PyGIMLi, SimPEG, ResIPy & pandas | https://www.python.org/downloads/ |`);
};
