// ================= VOLUME 5: WORLD CLASSICS & AUTHORITATIVE TEXTBOOKS IN ELECTRICAL GEOPHYSICS =================
// Original ERT OS 4000-designed bilingual (AR + EN) academic study guides / structured summaries
// for 14 landmark global textbooks & international standards in ERT, IP, and Applied Geophysics.
// Each entry includes its official publisher / open-access link (no copyrighted book text is copied).
window.ERT_BOOKS = window.ERT_BOOKS || {};

window.ERT_BOOKS.worldClassicsBook = function(ctx){
  const { T } = ctx;
  const CARDS = [
    ['1. Binley & Slater (2020)', 'Resistivity and Induced Polarization: Theory and Applications to the Near-Surface Earth', 'Cambridge University Press', 'https://www.cambridge.org/core/books/resistivity-and-induced-polarization/8C434F5B69A0028024001B0E81C67E8A',
     'المرجع الحديث الأهم عالمياً في التصوير الكهربائي (ERT) والاستقطاب المستحث (IP). يغطي فيزياء التوصيل، الأخطاء المتبادلة (Reciprocal Error)، العكس الزمني، والشحنية.',
     'The modern gold-standard textbook for ERT and IP: conduction physics, reciprocal error analysis, inversion, time-lapse monitoring, and field design.'],
    ['2. Loke, M. H. (2022–2024)', 'Tutorial: 2-D and 3-D Electrical Imaging Surveys', 'Geotomo / Seequent (Free Official Tutorial)', 'https://www.seequent.com/products-solutions/res2dinv/',
     'الكتيب المرجعي المجاني الأشهر عملياً لفهم مصفوفات 2D/3D، الحساسية، فرق L1 Robust مقابل L2 Smooth، الطبوغرافيا، واستخدام RES2DINV/RES3DINV.',
     'The world’s most cited practical tutorial covering 2D/3D arrays, sensitivity, L1 Robust vs. L2 Smooth inversion, topography, and RES2DINV/RES3DINV workflows.'],
    ['3. Reynolds, J. M. (2011)', 'An Introduction to Applied and Environmental Geophysics (2nd Ed.)', 'Wiley-Blackwell', 'https://www.wiley.com/en-us/An+Introduction+to+Applied+and+Environmental+Geophysics%2C+2nd+Edition-p-9780471485353',
     'مرجع جامعي شامل للبيئة والهندسة المدنية؛ يربط الطرق الكهربائية بالمغناطيسية والرادار الأرضي GPR والسيزمي بأمثلة حقيقية.',
     'Essential undergraduate/graduate textbook linking ERT/VES/IP/SP with GPR, magnetics, EM, and seismic methods for engineering and environmental surveys.'],
    ['4. Telford, Geldart & Sheriff (1990)', 'Applied Geophysics (2nd Ed.)', 'Cambridge University Press', 'https://www.cambridge.org/core/books/applied-geophysics/2C0B84D8E7015E240240E8A0D81D4635',
     'الكلاسيكية الخالدة في الجيوفيزياء التطبيقية؛ اشتقاقات رياضية دقيقة لمعادلة لابلاس، العوامل الهندسية، والاستكشاف المعدني والمائي.',
     'The enduring classic in applied geophysics featuring rigorous derivations of Laplace’s equation, geometric factors, and mineral/groundwater prospecting.'],
    ['5. Keller & Frischknecht (1966)', 'Electrical Methods in Geophysical Prospecting', 'Pergamon Press / Elsevier', 'https://www.elsevier.com/',
     'حجر الأساس التاريخي في نظرية المقاومية الكهربائية والطبقات والتأريض والقياسات الكهرومغناطيسية.',
     'Foundational monograph establishing classical electrical prospecting theory, layered-earth solutions, and resistivity curves.'],
    ['6. Everett, M. E. (2013)', 'Near-Surface Applied Geophysics', 'Cambridge University Press', 'https://www.cambridge.org/core/books/near-surface-applied-geophysics/1F7B58B1F2334733B6B4F430C3577F13',
     'كتاب حديث متميز للاستكشاف الضحل (المياه، الآثار، الكهوف، البيئة) مع معالجة واضحة للحل العكسي وتقليل عدم اليقين.',
     'Modern near-surface textbook focused on groundwater, archaeology, voids, and environmental imaging with clear inversion and uncertainty analysis.'],
    ['7. Kearey, Brooks & Hill (2002)', 'An Introduction to Geophysical Exploration (3rd Ed.)', 'Wiley-Blackwell', 'https://www.wiley.com/en-us/An+Introduction+to+Geophysical+Exploration%2C+3rd+Edition-p-9780632049295',
     'مدخل أكاديمي سلس ومصوّر يدرّس في أغلب كليات العلوم والهندسة عالمياً للمقارنة بين جميع طرق الاستكشاف الجيوفيزيائي.',
     'Widely taught university introductory text offering clear comparisons across all major geophysical exploration methods.'],
    ['8. Lowrie & Fichtner (2020)', 'Fundamentals of Geophysics (3rd Ed.)', 'Cambridge University Press', 'https://www.cambridge.org/core/books/fundamentals-of-geophysics/68B44B10955E7FA0C8503F1B9D6D0052',
     'أسس الفيزياء الأرضية العامة وتكامل المجالات الكهربائية والمغناطيسية والجاذبية مع أمثلة وتدريبات جامعية.',
     'Comprehensive physics-first textbook uniting gravity, magnetics, electricity, and seismology with rigorous student exercises.'],
    ['9. Sharma, P. V. (1997)', 'Environmental and Engineering Geophysics', 'Cambridge University Press', 'https://www.cambridge.org/core/books/environmental-and-engineering-geophysics/D18E98AC627967FB54261E4F4C86C91B',
     'يركّز على التطبيقات الهندسية للأنفاق والكهوف والسدود ومراقبة التلوث باستخدام الطرق الكهربائية والبيئية.',
     'Focused directly on engineering applications including tunnels, karst cavities, dams, and contaminant plume mapping.'],
    ['10. Zhdanov, M. S. (2015)', 'Inverse Theory and Regularization Problems', 'Elsevier', 'https://shop.elsevier.com/',
     'مرجع متقدم للدراسات العليا حول تنظيم تيكهونوف (Tikhonov Regularization)، الفرز الشامل، والعكس ثلاثي الأبعاد.',
     'Graduate-level treatise on Tikhonov regularization, stabilizers, focusing inversion, and large-scale 3D geophysical imaging.'],
    ['11. Aster, Borchers & Thurber (2018)', 'Parameter Estimation and Inverse Problems (3rd Ed.)', 'Academic Press / Elsevier', 'https://www.elsevier.com/books/parameter-estimation-and-inverse-problems/aster/978-0-12-804651-7',
     'أفضل كتاب رياضي عملي لتقدير المعاملات، مصفوفة ياكوبيان، التحليل التفردي SVD، ومنحنى L-Curve لاختيار معامل التخميد λ.',
     'Premier quantitative reference on Jacobian sensitivity, SVD resolution, L-curve damping selection, and uncertainty quantification.'],
    ['12. Menke, W. (2018)', 'Geophysical Data Analysis: Discrete Inverse Theory (4th Ed.)', 'Academic Press / Elsevier', 'https://www.elsevier.com/books/geophysical-data-analysis-discrete-inverse-theory/menke/978-0-12-813555-6',
     'يُعد المرجع الكلاسيكي للحل العكسي المنفصل (Discrete Inverse Theory) مع أمثلة MATLAB/Python جاهزة.',
     'Classic discrete inverse theory textbook with worked MATLAB/Python examples for geophysical model estimation.'],
    ['13. Koefoed, O. (1979)', 'Geosounding Principles 1: Resistivity Sounding Measurements', 'Elsevier', 'https://www.elsevier.com/',
     'المرجع الكلاسيكي التخصصي لتحليل منحنيات السبر الكهربائي الرأسي (VES) والمرشحات الخطية (Linear Filters).',
     'Classic authoritative volume on Vertical Electrical Sounding (VES) curve analysis and linear filter theory.'],
    ['14. Standards & Landmark Papers', 'Edwards (1977) • ASTM G57 • ASTM D6431 • IEEE 80/81 • BS 7430', 'SEG / ASTM / IEEE / BSI', 'https://www.astm.org/g0057-20.html',
     'الورقة المرجعية لعمق التحري الوسيط Edwards (1977) + المعايير الدولية لقياس مقاومية التربة للتأريض والاستكشاف الهندسي.',
     'Landmark Edwards (1977) median depth paper plus international standards for soil resistivity, earthing, and ERT field surveys.']
  ];

  const rows = CARDS.map(([a, t, pub, url, arD, enD]) =>
    `| **${a}** | *${t}* | ${pub} | ${T(arD, enD)} | ${url} |`
  ).join('\n');

  return T(`## موسوعة مجلدات العالم في الجيوفيزياء الكهربائية والتصوير المقطعي (ERT / IP)
يجمع هذا المجلد **أشهر 14 مرجعاً وكتاباً دولياً ومعياراً عالمياً** يُدرّس في الجامعات حول العالم، مع **ملخص تعريفي موحّد بتصميم ERT OS 4000** و**رابط الموقع الرسمي الأصلي لكل كتاب/معيار** لسهولة الاقتناء أو الاطلاع الأكاديمي:

| المرجع / المؤلف | عنوان الكتاب | دار النشر / الجهة | أبرز ما يقدمه لمشروعنا والباحثين | الموقع الرسمي الأصلي |
${rows}

@@PAGEBREAK@@
## كيف تستخدم هذه الموسوعة في رسالتك أو تقريرك الجامعي؟
1. **للتعريف النظري والمعادلات الأساسية:** ارجع إلى **Telford et al. (1990)** و**Binley & Slater (2020)**.
2. **للتصميم العملي للمصفوفات والعكس (L1/L2):** ارجع إلى **Loke (2022–2024)** و**Edwards (1977)**.
3. **للكهوف والفراغات والهندسة المدنية:** ارجع إلى **Reynolds (2011)** و**Sharma (1997)** و**Everett (2013)**.
4. **للعكس الرياضي المتقدم وبحث الماجستير/الدكتوراه:** ارجع إلى **Aster et al. (2018)** و**Menke (2018)** و**Zhdanov (2015)**.
5. **لمقاومية التربة والتأريض:** ارجع إلى **ASTM G57 / ASTM D6431 / IEEE 80 & 81 / BS 7430**.

+ **ملاحظة حقوق الملكية الفكرية والأمانة العلمية:** جميع البطاقات هنا مكتوبة بأسلوب **ERT OS 4000 الأصلي** دون نسخ أي نصوص محمية بحقوق نشر؛ وهي مزوّدة بالروابط الرسمية الأصلية للناشرين للاقتناء القانوني والمصادر المعتمدة.`,

`## World Classics & Authoritative Textbooks in Electrical Geophysics (ERT / IP)
This curated academic digest presents the **14 most authoritative global textbooks, tutorials, and international standards** taught in universities worldwide — paired with **original ERT OS 4000 study summaries** and **official publisher links**:

| Author / Year | Title | Publisher / Body | Relevance to ERT OS 4000 & Research | Official Original Link |
${rows}

@@PAGEBREAK@@
## How to Cite & Use These Volumes in Theses or Engineering Reports
1. **Core Theory & Equations:** Cite **Telford et al. (1990)** and **Binley & Slater (2020)**.
2. **Practical Array Design & L1/L2 Inversion:** Cite **Loke (2022–2024)** and **Edwards (1977)**.
3. **Karst Voids, Civil Engineering & Archaeology:** Cite **Reynolds (2011)**, **Sharma (1997)**, and **Everett (2013)**.
4. **Inverse Theory & Graduate Research:** Cite **Aster et al. (2018)**, **Menke (2018)**, and **Zhdanov (2015)**.
5. **Soil Resistivity & Earthing Standards:** Reference **ASTM G57 / D6431 / IEEE 80 & 81 / BS 7430**.

+ **Intellectual Property Note:** All study cards are original summaries designed for ERT OS 4000 (no copyrighted textbook prose copied) and link directly to the official publisher pages.`);
};
