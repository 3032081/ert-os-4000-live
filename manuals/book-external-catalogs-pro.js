// ================= VOLUME 3B: MODERN EXTERNAL ANALYSIS SOFTWARE CATALOG ENCYCLOPEDIA =================
// Original ERT OS 4000-designed bilingual (AR + EN) catalogs for the major open-source & commercial
// geophysical inversion, 3D visualization, GIS, and quantitative data-lab platforms — each paired
// with its original official manufacturer / repository documentation and download links.
// No proprietary vendor PDFs are copied; all guides are original technical documentation.
window.ERT_BOOKS = window.ERT_BOOKS || {};

// ---------- 1. PyGIMLi / BERT & ResIPy (Open-Source FEM ERT/IP) ----------
window.ERT_BOOKS.pygimliResipyCatalog = function(ctx){
  const { T } = ctx;
  return T(`## كتالوج ERT OS 4000 العصري: PyGIMLi / BERT و ResIPy (العكس مفتوح المصدر)
- **الموقع الرسمي لـ PyGIMLi:** https://www.pygimli.org/
- **المستودع والتوثيق الرسمي لـ BERT:** https://gitlab.com/resistivity-net/bert
- **الموقع الرسمي وواجهة ResIPy:** https://gitlab.com/hkex/resipy
- **الترخيص:** مجاني ومفتوح المصدر — مثالي للجامعات ورسائل الماجستير والدكتوراه والأبحاث المنشورة.

### الفصل 1: بطاقة التعريف الهندسية والملفات المتوافقة
| البند | PyGIMLi / BERT | ResIPy (R2 / cR2 / R3t) |
| المحرك الرياضي | عناصر محدودة غير منتظمة (Unstructured FEM) | عناصر محدودة (R2/R3t) بواجهة رسومية |
| الأبعاد المدعومة | 2D / 3D / Time-lapse (4D) | 2D / 3D + IP (Time-Domain & Frequency) |
| لغة التشغيل | Python 3 (مكتبة برمجية مرنة) | تطبيق سطح مكتب + واجهة Python API |
| أنسب ملف من حزمة ERT OS 4000 | \`02_RES2DINV_*.dat\` أو \`07_Excel_Data_*.csv\` | \`02_RES2DINV_*.dat\` أو \`07_Excel_Data_*.csv\` |
| جودة النشر الأكاديمي | عالية جداً (SVG / PDF / PNG 600 DPI) | عالية جداً (جاهزة للتقارير والأبحاث) |

### الفصل 2: خطوات التثبيت والتشغيل الموصى بها في الجامعات
1. **تثبيت بيئة Python (Conda / Miniforge):**
   - أنشئ بيئة نظيفة: \`conda create -n ert python=3.11\` ثم \`conda activate ert\`.
   - ثبّت PyGIMLi: \`conda install -c gimli -c conda-forge pygimli\`.
2. **تشغيل ResIPy بواجهة رسومية:**
   - حمّل النسخة الرسمية المناسبة لنظام Windows 64-bit من مستودع GitLab الرسمي.
   - افتح المشروع واختر **Import Data → Syscal / RES2DINV / Custom CSV**.
3. **إدخال ملفاتنا من حزمة التصدير:**
   - مرّر \`02_RES2DINV_*.dat\` أو \`07_Excel_Data_*.csv\` (مع التحقق من وسم \`SIMULATION\` عند عدم اتصال عتاد حقيقي).

### الفصل 3: ضبط معاملات العكس (Inversion Tuning Matrix)
| المعامل | القيمة الابتدائية | متى نزيده؟ | متى نقلّله؟ |
| التخميد \`lam\` (λ) | \`15–20\` | ضوضاء حقلية عالية / تشويش حضري | أهداف ضيقة واضحة وإشارة عالية SNR |
| نسبة الخطأ \`err\` | \`3% + 0.005 Ω\` | مواقع جافة / \`Rc\` مرتفع | مسوحات معايرة بقياسات متبادلة دقيقة |
| تنعيم رأسي \`zWeight\` | \`1.0\` (متماثل) | طبقات أفقية مائية أو رسوبية (\`0.2–0.5\`) | كهوف أو فوالق رأسية (\`1.0–1.5\`) |
| قيد النموذج \`robustData\` | مفعّل عند وجود شواذ | بيانات متفرقة ذات أخطاء متطرفة | بيانات نظيفة فائقة التجانس |

### الفصل 4: نموذج كود Python مختصر للقراءة والفحص
\`\`\`python
import pandas as pd
df = pd.read_csv("07_Excel_Data_survey.csv")
print("Total rows:", len(df))
print(df[["Rho_Ohm_m", "Depth_Z_m"]].describe())
valid = df[df["Rho_Ohm_m"] > 0].copy()
\`\`\`
+ **قاعدة ذهبية للأبحاث:** أرفق دائماً **خريطة الخطأ النسبي (χ² و rRMS)** و**منطقة الحساسية (Coverage / DOI)** مع كل مقطع معكوس تنشره في ورقة علمية.`,

`## ERT OS 4000 Modern Catalog: PyGIMLi / BERT & ResIPy (Open-Source Inversion)
- **Official PyGIMLi Site:** https://www.pygimli.org/
- **Official BERT Repository:** https://gitlab.com/resistivity-net/bert
- **Official ResIPy Repository:** https://gitlab.com/hkex/resipy
- **License:** Free & Open-Source — ideal for university teaching, theses, and peer-reviewed publications.

### Chapter 1: Engineering Profile & Compatible Bundle Files
| Field | PyGIMLi / BERT | ResIPy (R2 / cR2 / R3t) |
| Solver Engine | Unstructured Finite Elements (FEM) | Finite Elements (R2/R3t) with GUI |
| Dimensions | 2D / 3D / Time-lapse (4D) | 2D / 3D + IP (TD & FD) |
| Runtime | Python 3 programmable API | Desktop GUI + Python API |
| Best ERT OS 4000 File | \`02_RES2DINV_*.dat\` or \`07_Excel_Data_*.csv\` | \`02_RES2DINV_*.dat\` or \`07_Excel_Data_*.csv\` |
| Publication Quality | 600 DPI Vector SVG/PDF/PNG | High-res report & thesis ready |

### Chapter 2: Recommended University Setup & Import Workflow
1. Create a clean Conda environment: \`conda create -n ert python=3.11\` → \`conda activate ert\` → \`conda install -c gimli -c conda-forge pygimli\`.
2. For GUI-based workflows, download **ResIPy** from its official GitLab releases and select **Import Data → RES2DINV / Custom CSV**.
3. Load \`02_RES2DINV_*.dat\` or \`07_Excel_Data_*.csv\` (always preserving the \`SIMULATION\` provenance label when no physical hardware was connected).

### Chapter 3: Inversion Tuning Matrix
| Parameter | Starting Value | Increase When | Decrease When |
| Regularization \`lam\` (λ) | \`15–20\` | High urban/cultural noise | High-SNR compact targets |
| Relative Error \`err\` | \`3% + 0.005 Ω\` | Dry high-\`Rc\` soils | Calibrated low-error reciprocal surveys |
| Vertical Weight \`zWeight\` | \`1.0\` | Flat sedimentary/aquifer layers (\`0.2–0.5\`) | Steep cavities/faults (\`1.0–1.5\`) |
| \`robustData\` | Enabled for outliers | Heavy spiky noise | Ultra-clean Gaussian data |

+ **Publication Best Practice:** Always report **χ²**, **rRMS%**, and **Coverage/DOI sensitivity masks** alongside every inverted model.`);
};

// ---------- 2. SimPEG & E4D (Multi-Physics & HPC 4D Time-Lapse) ----------
window.ERT_BOOKS.simpegE4dCatalog = function(ctx){
  const { T } = ctx;
  return T(`## كتالوج ERT OS 4000 العصري: SimPEG و E4D (العكس متعدد الفيزياء و4D)
- **الموقع الرسمي لـ SimPEG:** https://simpeg.xyz/
- **التوثيق الرسمي لـ SimPEG:** https://docs.simpeg.xyz/
- **الموقع الرسمي لـ E4D (مختبر PNNL):** https://www.pnnl.gov/projects/e4d
- **الاستخدام الأكاديمي:** مثالي للمشاريع البحثية الكبرى، والعكس المشترك بين الجيوفيزياء الكهربائية والكهرومغناطيسية، والمراقبة الزمنية (Time-Lapse 4D).

### الفصل 1: مقارنة المزايا الأساسية
| المعيار | SimPEG | E4D (PNNL) |
| نقاط القوة | عكس مشترك متعدد الفيزياء (ERT + IP + EM + Gravity + Magnetics) | حوسبة متوازية فائقة (MPI/HPC) لملايين العناصر |
| نوع الشبكات | TreeMesh (Octree) / TensorMesh / Cylindrical | شبكات رباعية الأسطح غير منتظمة (TetGen) |
| المراقبة الزمنية | مدعومة برمجياً | مصمّم خصيصاً للـ 4D Time-Lapse |
| أفضل ملف إدخال | \`07_Excel_Data_*.csv\` + \`06_Universal_Analysis_*.txt\` | \`07_Excel_Data_*.csv\` |

### الفصل 2: سير العمل المنهجي للباحثين
1. **توحيد الإحداثيات (CRS):** تأكد من تحويل مواقع الأقطاب \`E1..En\` إلى نظام متري موحد (مثل UTM Zone 36N لمصر \`EPSG:32636\`).
2. **فحص الجودة الإحصائية:** استخدم \`Reciprocal QC\` أو انحراف التكرارات لتعيين أوزان الخطأ لكل قراءة قبل بناء مصفوفة التباين \`W_d\`.
3. **التنظيم المكاني (Regularization):** جرّب \`L2\` لاستكشاف الخزانات المائية، ثم قارن بـ \`Sparse / Iteratively Reweighted Least Squares (IRLS)\` لعزل الأجسام الحادة والفراغات.
4. **التوثيق الكامل:** احفظ ملف السكربت مع نسخة من \`08_Project_Backup_*.ert.json\` لضمان قابلية إعادة إنتاج النتائج (Reproducibility) في المحكمات العلمية.`,

`## ERT OS 4000 Modern Catalog: SimPEG & E4D (Multi-Physics & HPC 4D)
- **Official SimPEG Site:** https://simpeg.xyz/
- **Official SimPEG Docs:** https://docs.simpeg.xyz/
- **Official E4D Project (PNNL):** https://www.pnnl.gov/projects/e4d
- **Academic Focus:** Joint multi-physics inversion (ERT/IP/EM/Gravity/Magnetics) and massively parallel 3D/4D time-lapse monitoring.

### Chapter 1: Core Comparison Matrix
| Criterion | SimPEG | E4D (PNNL) |
| Core Strength | Joint multi-physics framework in Python | Parallel MPI/HPC for million-cell meshes |
| Mesh Types | TreeMesh (Octree), TensorMesh, Cylindrical | Unstructured tetrahedral (TetGen) |
| Time-Lapse | Scriptable 4D workflows | Purpose-built for 4D monitoring |
| Best Input File | \`07_Excel_Data_*.csv\` & \`06_*.txt\` | \`07_Excel_Data_*.csv\` |

### Chapter 2: Research Workflow Checklist
1. Reproject electrode coordinates \`E1..En\` into a local metric CRS (e.g., UTM Zone 36N \`EPSG:32636\`).
2. Assign data uncertainty weights \`W_d\` from reciprocal checks or stacking standard deviation.
3. Compare smooth \`L2\` inversion (layered aquifers) with sparse \`IRLS\` norms (sharp cavities/ore bodies).
4. Archive scripts alongside \`08_Project_Backup_*.ert.json\` for full scientific reproducibility.`);
};

// ---------- 3. AGI EarthImager 2D/3D & Aarhus Workbench / Inv ----------
window.ERT_BOOKS.earthImagerAarhusCatalog = function(ctx){
  const { T } = ctx;
  return T(`## كتالوج ERT OS 4000 العصري: AGI EarthImager 2D/3D و Aarhus Workbench
- **AGI EarthImager 2D:** https://www.agiusa.com/earthimager-2d
- **AGI EarthImager 3D:** https://www.agiusa.com/earthimager-3d
- **Aarhus Workbench / AarhusInv:** https://www.aarhusgeosoftware.dk/aarhus-workbench
- **ملاحظة:** هذه المنصات تجارية معتمدة لدى الشركات الاستشارية والجامعات؛ راجع المواقع الرسمية للترخيص والإصدارات المحدّثة.

### الفصل 1: أهم الاستخدامات الهندسية
| البرنامج | أفضل استخدام هندسي | نقطة التميز |
| **EarthImager 2D** | المسوحات الميدانية السريعة والتحقق من الأعطال | تقرير إحصائي مدمج لتحليل الأخطاء وRMS وL2 Norm |
| **EarthImager 3D** | الشبكات ثلاثية الأبعاد والآبار والمقابر الأثرية | عكس سريع للبيانات الكبيرة وعرض مقاطع متقاطعة |
| **Aarhus Workbench** | الخرائط الهيدروجيولوجية الإقليمية والمشاريع الحكومية | قيود مكانية وجانبية (**SCI / LCI**) لربط عدة خطوط معاً |

### الفصل 2: خطوات التحضير قبل الاستيراد
1. صدّر \`07_Excel_Data_*.csv\` أو \`06_Universal_Analysis_*.txt\` من **ERT OS 4000**.
2. راجع الأعمدة: \`A, B, M, N, X, Y, Z, Rho_Ohm_m\`.
3. احذف أي قراءة سالبة أو غير منطقية مع توثيق السبب (اتصال وتد ضعيف \`Rc\` أو تشويش كهربائي).
4. فعّل **Terrain / Topography** إذا تجاوز ميل الأرض **10%**.`,

`## ERT OS 4000 Modern Catalog: AGI EarthImager 2D/3D & Aarhus Workbench
- **AGI EarthImager 2D:** https://www.agiusa.com/earthimager-2d
- **AGI EarthImager 3D:** https://www.agiusa.com/earthimager-3d
- **Aarhus Workbench / AarhusInv:** https://www.aarhusgeosoftware.dk/aarhus-workbench
- **Note:** Commercial software widely adopted by consulting firms and universities; check official links for current licensing and manuals.

### Chapter 1: Core Engineering Strengths
| Platform | Primary Use Case | Standout Feature |
| **EarthImager 2D** | Fast field QA & troubleshooting | Integrated RMS/L2 error histograms & data misfit audit |
| **EarthImager 3D** | 3D grids, boreholes & archaeological surveys | Cross-section slicing & volumetric rendering |
| **Aarhus Workbench** | Regional hydrogeology & basin studies | Spatially & laterally constrained inversion (**SCI / LCI**) |

### Chapter 2: Pre-Import Preparation
1. Export \`07_Excel_Data_*.csv\` or \`06_Universal_Analysis_*.txt\` from **ERT OS 4000**.
2. Verify column mapping: \`A, B, M, N, X, Y, Z, Rho_Ohm_m\`.
3. Flag negative or outlier values with documented causes (high \`Rc\`, noise spikes).
4. Enable **Topography** whenever surface slope exceeds **10%**.`);
};

// ---------- 4. Voxler & ParaView (3D Volumetric / Isosurfaces) ----------
window.ERT_BOOKS.voxlerParaViewCatalog = function(ctx){
  const { T } = ctx;
  return T(`## كتالوج ERT OS 4000 العصري: Golden Software Voxler و ParaView (المجسمات 3D)
- **الموقع الرسمي لـ Voxler:** https://www.goldensoftware.com/products/voxler
- **الموقع الرسمي لتحميل ParaView (مجاني):** https://www.paraview.org/download/
- **التوثيق الرسمي لـ ParaView:** https://docs.paraview.org/

### الفصل 1: بناء مجسم 3D احترافي من مسح المربع (Square Survey)
| الخطوة | في Voxler | في ParaView (مفتوح المصدر) |
| 1. الاستيراد | **File → Import** ← \`04_Surfer_*.dat\` (أو \`.xyz\`) | **File → Open** ← ملف \`.vtk\` أو \`.csv\` |
| 2. بناء الشبكة الحجمية | إضافة **Gridder** (Kriging / IDW على \`X, Y, Elev_rel_surface\`) | تطبيق **Delaunay 3D** أو **Table To Points** |
| 3. عزل الفراغات / المياه | **Isosurface** (\`>1500 Ω·m\` فراغات، \`<40 Ω·m\` مياه) | فلتر **Contour** على نفس القيم الحرجة |
| 4. التقطيع الداخلي | **OrthoSlice** و **ObliqueSlice** | فلتر **Slice** مع تحريك مستوى القص |
| 5. التصدير للتقرير | صورة عالية الدقة **PNG 300–600 DPI** أو فيديو دوران | **Save Screenshot / Save Animation** |

+ **تلميح بصري للعرض التنفيذي:** اعرض دائمًا **شريط الألوان (Colorbar)** بوحدة \`Ω·m\`، وسهم الشمال، ومقياس العمق، مع إخفاء الأجزاء غير المقاسة في زوايا المقطع.`,

`## ERT OS 4000 Modern Catalog: Golden Software Voxler & ParaView (3D Volumes)
- **Official Voxler Page:** https://www.goldensoftware.com/products/voxler
- **Official ParaView Download (Free):** https://www.paraview.org/download/
- **Official ParaView Docs:** https://docs.paraview.org/

### Chapter 1: Step-by-Step 3D Volumetric Visualization
| Step | Voxler | ParaView (Open-Source) |
| 1. Import | **File → Import** \`04_Surfer_*.dat\` (or \`.xyz\`) | **File → Open** \`.vtk\` or \`.csv\` |
| 2. Volumetric Grid | Add **Gridder** (Kriging / IDW on \`X, Y, Elev_rel_surface\`) | **Table To Points** → **Delaunay 3D** |
| 3. Isolate Targets | **Isosurface** (\`>1500 Ω·m\` voids, \`<40 Ω·m\` water) | **Contour** filter at target thresholds |
| 4. Interior Slicing | **OrthoSlice** & **ObliqueSlice** | Interactive **Slice** plane |
| 5. Export | **300–600 DPI PNG** or turntable video | **Save Screenshot / Save Animation** |

+ **Executive Report Rule:** Always show the **\`Ω·m\` colorbar**, north arrow, depth axis, and mask unmeasured sensitivity corners.`);
};

// ---------- 5. QGIS & Google Earth Pro (Professional GIS Cartography) ----------
window.ERT_BOOKS.qgisEarthCatalog = function(ctx){
  const { T } = ctx;
  return T(`## كتالوج ERT OS 4000 العصري: QGIS و Google Earth Pro (الخرائط وGIS)
- **الموقع الرسمي لتحميل QGIS (مجاني):** https://qgis.org/download/
- **التوثيق الرسمي لـ QGIS:** https://docs.qgis.org/
- **الموقع الرسمي لـ Google Earth Pro (مجاني):** https://www.google.com/earth/about/versions/#earth-pro

### الفصل 1: إنشاء خريطة موقع أكاديمية متكاملة من \`05_GoogleMaps_Earth_*.kml\`
1. **الإدراج المباشر في QGIS:** اسحب \`05_GoogleMaps_Earth_*.kml\` إلى لوحة **Layers** لتظهر الخطوط والأقطاب \`E1..En\` ودبابيس الشذوذ.
2. **ضبط الإسقاط الجغرافي المترِي (CRS):**
   - الإحداثيات الخام من GPS هي \`EPSG:4326 (WGS 84)\` بالدرجات.
   - لقياس الأطوال والمساحات بدقة، استخدم إسقاط المنطقة (في مصر مثلاً: \`WGS 84 / UTM zone 36N — EPSG:32636\`).
3. **إضافة خريطة الأساس والارتفاعات (DEM):**
   - أضف طبقة الأقمار الصناعية عبر **QuickMapServices** وطبقة الارتفاعات الرقمية **SRTM / Copernicus DEM** لاستخراج خطوط الكونتور وميل السطح.
4. **مقارنة الصور التاريخية في Google Earth Pro:**
   - افتح نفس ملف KML في **Google Earth Pro** واضغط رمز الساعة (**Historical Imagery**) لاكتشاف الردم القديم أو مجاري السيول أو المنشآت المزالة قبل الحفر.
5. **إخراج خريطة طباعة رسمية (Print Layout):**
   - أضف شبكة الإحداثيات، مقياس الرسم الخطي، سهم الشمال، مفتاح الخريطة، ومصدر البيانات، وصدّرها **PDF أو PNG 300–600 DPI**.`,

`## ERT OS 4000 Modern Catalog: QGIS & Google Earth Pro (GIS & Historical Imagery)
- **Official QGIS Download (Free):** https://qgis.org/download/
- **Official QGIS Docs:** https://docs.qgis.org/
- **Official Google Earth Pro (Free):** https://www.google.com/earth/about/versions/#earth-pro

### Chapter 1: Building a Publication-Grade Site Map from \`05_GoogleMaps_Earth_*.kml\`
1. Drag-and-drop \`05_GoogleMaps_Earth_*.kml\` into **QGIS Layers** to display lines, \`E1..En\` stakes, and anomaly pins.
2. Reproject from geographic \`EPSG:4326\` to a local metric CRS (e.g., **\`EPSG:32636\` — UTM Zone 36N** for Egypt) for accurate distance and area measurements.
3. Combine with satellite basemaps and **SRTM / Copernicus DEM** elevation contours.
4. In **Google Earth Pro**, enable **Historical Imagery** to reveal buried channels, past excavation, or fill before drilling.
5. Export from **QGIS Print Layout** with coordinate grid, scale bar, north arrow, legend, and attribution at **300–600 DPI**.`);
};

// ---------- 6. Excel, LibreOffice, Python & MATLAB Quantitative Lab ----------
window.ERT_BOOKS.dataLabCatalog = function(ctx){
  const { T } = ctx;
  return T(`## كتالوج ERT OS 4000 العصري: معمل البيانات (Excel / LibreOffice / Python / MATLAB)
- **LibreOffice Calc (مجاني):** https://www.libreoffice.org/download/
- **Python الرسمي (مجاني):** https://www.python.org/downloads/
- **Anaconda / Miniforge:** https://www.anaconda.com/download
- **MATLAB (MathWorks):** https://www.mathworks.com/products/matlab.html

### الفصل 1: قائمة التحقق الكمية السريعة (Data Quality Lab)
| الفحص | المعادلة / الخطوة | معيار القبول المرجعي |
| القيم الموجبة | \`COUNTIF(Rho, "<=0")\` | **0** قراءات سالبة أو صفرية |
| نسبة خطأ التكرار (Reciprocal %) | \`|R_fwd - R_rec| / mean(R) × 100\` | ممتاز \`< 2%\` • مقبول \`< 5%\` |
| انحراف التكديس (Stacking STD) | \`STDEV.S / AVERAGE × 100\` | يفضّل \`< 3%\` |
| مطابقة قانون Edwards (1977) | مقارنة \`z_e\` مع الجدول المرجعي | فرق الحساب العددي \`< 0.5%\` |
| التحقق من \`K\` الهندسي | \`2π / (1/AM − 1/BM − 1/AN + 1/BN)\` | تطابق تام مع مواقع الأقطاب |

### الفصل 2: أمثلة كود جاهزة للمحاضرات والمعامل
- **في Python (\`pandas\`):**
  \`df = pd.read_csv("07_Excel_Data_survey.csv")\`
  \`summary = df.groupby("Array")["Rho_Ohm_m"].agg(["count","min","median","max"])\`
- **في MATLAB:**
  \`T = readtable("07_Excel_Data_survey.csv"); histogram(log10(T.Rho_Ohm_m));\`
- **في Excel / LibreOffice:** ارسم مخطط **Scatter (Logarithmic Y)** لعرض توزيع المقاومية الظاهرية وكشف الشواذ فوراً.
- **حماية الأرشيف (3-2-1):** احتفظ بنسخة من \`08_Project_Backup_*.ert.json\` على الجهاز، وفلاشة USB، ونسخة سحابية آمنة.`,

`## ERT OS 4000 Modern Catalog: Quantitative Data Lab (Excel / LibreOffice / Python / MATLAB)
- **LibreOffice Calc (Free):** https://www.libreoffice.org/download/
- **Python Official (Free):** https://www.python.org/downloads/
- **Anaconda Distribution:** https://www.anaconda.com/download
- **MATLAB (MathWorks):** https://www.mathworks.com/products/matlab.html

### Chapter 1: Quantitative QC Lab Checklist
| Check | Formula / Method | Reference Threshold |
| Positive Resistivity | \`COUNTIF(Rho, "<=0")\` | **0** negative/zero readings |
| Reciprocal Error (%) | \`|R_fwd - R_rec| / mean(R) × 100\` | Excellent \`< 2%\` • Acceptable \`< 5%\` |
| Stacking Repeatability | \`STDEV.S / AVERAGE × 100\` | Target \`< 3%\` |
| Edwards (1977) \`z_e\` | Verify numerical median depth | \`< 0.5%\` deviation vs. table |
| Geometric Factor \`K\` | \`2π / (1/AM − 1/BM − 1/AN + 1/BN)\` | Exact match to stake geometry |

### Chapter 2: Ready-to-Run Lab Snippets
- **Python (\`pandas\`):** \`df = pd.read_csv("07_Excel_Data_survey.csv"); print(df.describe())\`
- **MATLAB:** \`T = readtable("07_Excel_Data_survey.csv"); histogram(log10(T.Rho_Ohm_m));\`
- **Excel / LibreOffice:** Plot **Scatter (Log Y-axis)** to spot outliers immediately.
- **Archive Safety (3-2-1 Rule):** Keep \`08_Project_Backup_*.ert.json\` on device, USB drive, and encrypted cloud storage.`);
};
