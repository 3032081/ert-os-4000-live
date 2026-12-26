# G3 — مراجعة الجدول الفرنسي

26 ديسمبر 2026 · [index.html، أساس المراجعة 01773e9](https://github.com/3032081/ert-os-4000-live/blob/01773e9/index.html#L13568-L15627)

فُحصت بنية 2057 زوجًا في `L10N / OTHER.fr`، من السطر 13569 إلى 15627. المفاتيح فريدة والقيم غير فارغة. تطابق عدد مواضع `{}` في العبارات الـ226 التي تحتويها. هذه مراجعة دلالية انتقائية للمصطلحات والحقول، ولا تشمل اختبار القص البصري أو جميع جمل المساعد أو الكتب. لم تُعدّل الترجمة.

| السطر | المفتاح | الحالي | المقترح | السبب | المصدر |
|---|---|---|---|---|---|
| 13863 | Max depth: 28.8m | Profondeur max. : 28.8m | Profondeur max. : 28,8 m | إضافة مسافة غير قابلة للكسر قبل رمز المتر. الفاصلة العشرية اختيار تحريري فرنسي يخص العرض فقط. | [5] |
| 14480 | Stacks | Sommations | Nombre de répétitions | عدد الدورات المكررة الذي يضرب فيه زمن الدورة، بينما النص الحالي يصف عملية جمع. | [4] |
| 14663 | ⚠️ Imported readings, not verified — an apparent section, not a final interpretation | ⚠️ Mesures importées, non vérifiées — pseudo-section apparente, pas une interprétation finale | ⚠️ Mesures importées non vérifiées — pseudo-section de résistivité apparente, sans interprétation définitive | صفة «ظاهرة» تخص المقاومية، لا المقطع. يبقى تحذير عدم التحقق ظاهرًا. | [1] |
| 15000 | 🧭 Offline — destination: {}, {} \| distance: {} m \| bearing: {}° | 🧭 Hors ligne — destination : {}, {} \| distance : {} m \| cap : {}° | 🧭 Hors ligne — destination : {}, {} \| distance : {} m \| azimut vers la destination : {}° | تحسب الدالة اتجاه النقطة من موقع GPS، لا اتجاه حركة الجهاز. يجب إبقاء الفواصل الرأسية الأصلية والمتغيرات الأربعة بترتيبها. | [3] |
| 15278 | Crisp & Pure (No Blur — Default) | Net (par défaut) | Net, sans flou (par défaut) | إعادة خاصية غياب التمويه التي اختفت من وصف إعداد الخط. | مفتاح السطر نفسه |
| 15496 | stacking ×4 | sommation ×4 | 4 répétitions | يتسق مع حقل عدد التكرارات ويزيل التباس الجمع الحسابي. | [4] |
| 15516 | > 1,500 Ω·m (air-filled void, very resistive). | > 1500 Ω·m (vide rempli d’air, très résistant). | > 1 500 Ω·m (cavité remplie d’air, de très forte résistivité). | الوحدة تخص المقاومية. لفظ «résistant» قد يفهم كمقاومة ميكانيكية. الرقم من النص الأصلي ولم يُعتمد كحد تشخيصي. | [2] |

## المراجع

1. [BRGM، تقرير RP-64467-FR، ص 72](https://infoterre.brgm.fr/rapports/RP-64467-FR.pdf#page=72) لتعريف المقطع الزائف للمقاومية الظاهرية.
2. [BRGM، تقرير 73-SGN-380-AME، ص 9](https://infoterre.brgm.fr/rapports/73-SGN-380-AME.pdf#page=9) للتمييز بين المقاومة والمقاومية.
3. [الحساب الفعلي للدالة bearingLL](https://github.com/3032081/ert-os-4000-live/blob/01773e9/index.html#L2865-L2869).
4. [عدد الدورات وزمن القراءة](https://github.com/3032081/ert-os-4000-live/blob/01773e9/index.html#L3842-L3845) وصياغة المتوسط في السطر 15096.
5. [BIPM، كتيب النظام الدولي للوحدات، الطبعة التاسعة، §5.4.3](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9-FR.pdf/bb7be5ff-4b2f-3834-f46a-5b4af3669870#page=36).

عند اعتماد التعديلات، راجع عرض الكلمات في نافذة الاستيراد وملخص القياس والملاحة دون اتصال. حافظ على المفاتيح والقيم الرقمية في الملفات المصدَّرة.
