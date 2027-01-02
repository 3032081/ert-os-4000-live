# مقاومية التربة للتأريض | Soil resistivity for earthing

## العربية

اختر `earthing` في مخطط المسح. يبدأ النموذج بطبقة على عمق 5 م ويثبّت مصفوفة Wenner. العمق الافتراضي قيمة للتخطيط، ولا يحدد طول قضيب التأريض المطلوب.

1. اتفق مع مهندس السلامة الكهربائية على منطقة قياس مأمونة بعد تحديد الكابلات والأنابيب وشبكات التأريض القائمة. لا تفصل أي موصل حماية ولا تربط جهاز المسح بمنظومة عاملة.
2. حدّد مركز القياس وسجّل اتجاه الخط. لكل قراءة رتّب أربعة أقطاب على استقامة واحدة بفواصل متساوية، مع قطبي التيار في الطرفين وقطبي الجهد في الداخل. يحتاج تباعد 2 م إلى امتداد 6 م بين الطرفين.
3. كرر القياس عند تباعدات متزايدة مع الحفاظ على المركز ما أمكن. سجّل عمق غرس الأقطاب ورطوبة السطح والتلامس. افصل التغذية قبل تحريك الأقطاب وأعد أي قراءة غير مستقرة.
4. أعد السلسلة في اتجاه متعامد حول المركز نفسه. إذا اختلف المنحنيان فراجع مسارات المعادن المدفونة وتغير التربة جانبيًا قبل جمع النتائج في متوسط واحد.

سلّم للمهندس منحنى المقاومية الظاهرية (Ω·m) مقابل التباعد (م) لكل اتجاه مع سجل الظروف والقياسات المستبعدة. يتطلب التحقق من مقاومة شبكة التأريض (Ω) وسلامتها اختبارًا مستقلًا.

## English

Select `earthing` in the planner. The model starts with a layer at 5 m and fixes the array to Wenner. The default depth is a planning value. It does not specify the required ground rod length.

1. Agree on a safe measurement area with the electrical safety engineer after locating cables, pipes and existing earth grids. Never disconnect a protective conductor or connect the survey instrument to an operating installation.
2. Mark the measurement center and record the line bearing. For each reading, align four equally spaced electrodes with the current pair outside and the potential pair inside. A spacing of 2 m requires a 6 m span between the outer electrodes.
3. Repeat at increasing spacings, keeping the center fixed where possible. Record insertion depth, surface moisture and contact quality. De-energize before moving electrodes and repeat unstable readings.
4. Repeat the sequence at right angles about the same center. If the curves differ, check for buried metal and lateral soil changes before averaging the results.

Give the engineer a separate curve of apparent resistivity (Ω·m) against spacing (m) for each direction, along with site conditions and excluded readings. Verifying earth grid resistance (Ω) and safety requires separate testing.

## المصادر | Sources consulted

- [إعداد المسح | Survey preset](https://github.com/3032081/ert-os-4000-live/blob/174d2e7c662d12ddbb08a8cd4395dac616664135/index.html#L16493)
- [ترتيب الأوتاد | Probe layout](https://github.com/3032081/ert-os-4000-live/blob/174d2e7c662d12ddbb08a8cd4395dac616664135/index.html#L22080)
- [عامل المصفوفة والعمق | Array factor and depth](../science/k-depth.md)
- [جودة القراءات | Reading quality](../science/quality.md)
