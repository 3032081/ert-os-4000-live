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
  return T(`## الفصل 1: فتح ملف \`05_GoogleMaps_Earth_*.kml\` في Google Earth Pro وQGIS
1. **Google Earth Pro (مجاني على الكمبيوتر):** انقر نقراً مزدوجاً على ملف \`05_GoogleMaps_Earth_*.kml\` أو اسحبه داخل النافذة. يظهر فوراً:
   - مسار خط المسح (أو جميع خطوط المربع 3D) مرسوماً فوق صور الأقمار الصناعية التاريخية والحديثة.
   - دبابيس جميع الأقطاب من \`E1\` حتى \`En\` بإحداثياتها الحقيقية (بما فيها أي انحناء ميداني).
   - دبابيس الأهداف الشاذة المكتشفة مع عمقها ومقاومتها.
   - يمكنك استخدام أداة **Historical Imagery** (الصور التاريخية في Google Earth) لمراجعة شكل الأرض قبل 10 أو 20 سنة واكتشاف الردم أو الحفر القديم أو مجاري السيول المدفونة!
2. **QGIS / ArcGIS:** اسحب ملف KML مباشرة إلى لوحة Layers لدمجه مع الخرائط الجيولوجية والطبوغرافية (DEM) وخرائط الآبار.

## الفصل 2: تحليل ملفات \`07_Excel_Data_*.csv\` و\`06_Universal_Analysis_*.txt\` في Excel وMATLAB وPython
- **Microsoft Excel:** افتح ملف CSV مباشرة لفرز القراءات حسب المستوى أو نسبة الخطأ، وحساب المتوسط والانحراف المعياري، ورسم منحنيات VES وProfile مخصّصة.
- **Python (pyGIMLi / ResIPy) وMATLAB:** ملف \`07_Excel_Data_*.csv\` يُقرأ بسطر واحد عبر \`pandas.read_csv()\`. وملف \`06_Universal_Analysis_*.txt\` يبدأ بمعلومات المسح، ثم جدول أعمدته مفصولة بـ Tab، ثم الأهداف. هذا يتيح إجراء عكس مفتوح المصدر في **pyGIMLi** أو **ResIPy** وتصدير نتائج بحثية أكاديمية.
- **ملف النسخة الاحتياطية \`08_Project_Backup_*.ert.json\`:** يحفظ كامل المشروع وإحداثياته وبيانات العميل لإعادة فتحه لاحقاً داخل ERT PRO AI 4000 على أي جهاز آخر عبر (الملفات المحفوظة ← استعادة نسخة احتياطية).`,
`## Chapter 1: Using \`05_GoogleMaps_Earth_*.kml\` in Google Earth Pro & QGIS
1. **Google Earth Pro:** Double-click \`05_GoogleMaps_Earth_*.kml\` to inspect exact survey lines, bent-line electrode pins \`E1..En\`, and flagged anomalies over high-resolution satellite imagery. Use **Historical Imagery** to inspect past earthworks, buried channels, or terrain changes over previous decades.
2. **QGIS / ArcGIS:** Drag-and-drop the KML directly into Layers to combine ERT surveys with geological maps, Digital Elevation Models (DEM), and borehole databases.

## Chapter 2: Analyzing \`07_Excel_Data_*.csv\`, \`06_Universal_Analysis_*.txt\` & \`.ert.json\`
- **Excel:** Open CSV directly for sorting, statistical filtering, and custom VES/Profile charts.
- **Python (pyGIMLi / ResIPy) & MATLAB:** Read \`07_Excel_Data_*.csv\` with \`pandas.read_csv()\` (the \`06\` text file starts with survey information, then a Tab-separated table, then the targets) for open-source geophysical inversion and academic publication plots.
- **\`08_Project_Backup_*.ert.json\`:** Full portable archive for restoring the project on any ERT PRO AI 4000 console.`);
};
