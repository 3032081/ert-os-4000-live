// ================= VOLUME 4: COMPLETE MAINTENANCE, FAULT DIAGNOSIS, SAFETY, HARDWARE, COMMS, AI VOICE & GLOSSARY =================
// Strictly aligned with docs/hardware-spec.md (24V battery, output up to 120V draft) & read-only MCU policy.
window.ERT_BOOKS = window.ERT_BOOKS || {};

window.ERT_BOOKS.maintenanceFull = function(ctx){
  const { T } = ctx;
  return T(`## الفصل 1: برنامج الصيانة الوقائية الشامل (يومي / أسبوعي / شهري / ربع سنوي / سنوي)
الحفاظ على دقة جهاز التصوير الجيوفيزيائي يعتمد على الصيانة الدورية المنضبطة للأقطاب والكابلات والبطارية والمعايرة.

| المكوّن | الدورية | إجراء الصيانة القياسي | المعيار المقبول للنجاح
| الأوتاد المعدنية (Stainless Steel) | بعد كل يوم عمل | غسل بالماء العذب لإزالة الأملاح والطين، تجفيف كامل، وفحص الاستقامة والسن المدبب | خالية من الصدأ والانحناء؛ مقاومة طرفية < 0.2 Ω
| مشابك الأقطاب (Take-out Clips) | بعد كل يوم عمل | تنظيف فكوك النحاس/الفولاذ بفرشاة سلك ناعمة ومنظف تلامس جاف وفحص قوة النابض | تماس محكم بلا اهتزاز أو أكسدة خضراء
| كابلات الأقطاب متعددة القلوب | أسبوعياً | فحص العزل الخارجي ضد الشقوق/القطع، قياس الاستمرارية لكل قلب، وقياس العزل بين القلوب | استمرارية < 2 Ω • عزل > 100 MΩ عند 250V DC — يقيسه فني كهرباء مؤهل والكابل مفصول عن الجهاز والأقطاب ولا يلمسه أحد، ثم يُفرّغ
| موصلات الشاسيه والمنافذ | شهرياً | نفخ غبار بهواء جاف، مسح بمنظف إلكترونيات غير موصل، وفحص أغطية الحماية المطاطية (IP) | منافذ نظيفة جافة خالية من الرمل والرطوبة
| البطارية (مسودة: LiFePO4 24V / 10Ah) | قبل وبعد كل رحلة | شحن بشاحن LiFePO4 معتمد (8S)، عدم التفريغ تحت 20%، وتخزينها عند 50–60% شحن في مكان معتدل | حرارة طبيعية أثناء الشحن وتوازن خلايا سليم
| الحاسوب الميداني وذاكرة التخزين | شهرياً | تصدير نسخة احتياطية كاملة \`.ert.json\`، تنظيف الملفات المؤقتة القديمة، والتأكد من تحديث النسخة الأوفلاين | مساحة تخزين متاحة > 30% + نسختان احتياطيتان
| فحص المعايرة الدورية (Dummy Load) | كل 3 أشهر | توصيل صندوق مقاومات معيارية دقيقة (100 Ω و1 kΩ بدقة 0.1%) ومقارنة القراءة والقياس المتبادل | خطأ قراءة < 1% وخطأ Reciprocal < 0.5%

@@PAGEBREAK@@
## الفصل 2: دليل تشخيص الأعطال الميدانية والبرمجية (20 عرضاً وحلاً فورياً)
| # | العطل / العرض | السبب الجذري المحتمل | إجراء الإصلاح والتحقق الفوري
| 1 | أقطاب حمراء (>5 kΩ) منتشرة على الخط | تربة رملية/صخرية شديدة الجفاف أو غرس سطحي | اغرس 25–35 سم + ماء مملح/بنتونيت + انتظر 5 دقائق ثم أعد فحص الأقطاب ⚡
| 2 | قطب واحد أحمر أو مفتوح الدائرة بينما جيرانه خضر | مشبك مفكوك، كابل تالف عند المأخذ، أو وتد فوق صخرة | استبدل المشبك، انقل الوتد 20 سم، وافحص استمرارية قلب الكابل بالأفوميتر
| 3 | ارتفاع مفاجئ في خطأ التوافق (RMS > 10%) | تداخل كهرباء 50/60Hz أو قطب تلامسه متذبذب | اضبط \`T_on = 1000 ms\`، ارفع التكديس \`×4\` أو \`×8\`، وافحص \`Reciprocal QC\`
| 4 | ظهور قفل العطل \`FAULT_LATCHED\` | رصد قصر خرج (DESAT) أو تسرب عزل (IMD) | افصل العتاد وافحص العزل والكابلات أولاً ثم نفّذ التصفير اليدوي بالـ 3 خطوات والرقم السري
| 5 | عدم فك القفل رغم إعادة تشغيل البرنامج | سلوك أمان مقصود: القفل محفوظ في \`ert_os_fault_v1\` | لا يُمسح تلقائياً أبداً؛ افتح نافذة الأمان ونفّذ الخطوات الثلاث بالرقم السري
| 6 | نسيان الرقم السري للأمان أو تسجيل الدخول | تغيير الرقم المحلي على الجهاز | استخدم رقم المصنع المعتمد من المالك لفتح القفل أو تعيين رقم سري جديد
| 7 | تعذر تغيير المصفوفة أو العمق أو تحريك الخط | قفل المسح الجاري (\`scanLocked\` / \`lineLocked\`) نشط | احفظ المسح الحالي أولاً أو اضغط \`↺ إعادة المسح\` إذا كنت تريد التصفير
| 8 | زر GPS يبقى باللون الأحمر أو الأصفر | داخل مبنى أو لم يُمنح إذن الموقع للمتصفح | امنح إذن Location واخرج لمكان مفتوح (يعمل البحث الداخلي تلقائياً) أو اربط GPS خارجي
| 9 | الخريطة لا تظهر في الصحراء بدون إنترنت | لم تُحفظ بلاطات المنطقة مسبقاً قبل التحرك | اغلق زر الخريطة للعمل فوراً على الشاشة السوداء المقسمة (تعمل 100% أوفلاين)
| 10 | رسالة «مساحة التخزين ممتلئة» عند الحفظ | امتلاء سعة \`localStorage\` بالمسوحات القديمة | صدّر نسخة احتياطية كاملة \`.ert.json\` ثم احذف المسوحات القديمة من الأرشيف
| 11 | عدم إنتاج ملف \`03_RES3DINV.dat\` في حزمة ZIP | المسح خط واحد فقط أو أقل من خطين محفوظين في المربع | احفظ خطين متوازيين على الأقل داخل وضع المربع 3D ثم أعد التصدير
| 12 | نافذة الاتصالات لا ترسل أوامر حقن | وضع الحماية الإلزامي \`READ_ONLY\` مفعّل | مقصود أمنياً: لا أوامر حقن قبل اعتماد مهندس السلامة الكهربائية
| 13 | المتحدث الذكي لا يستقبل الصوت (الميكروفون) | المتصفح لا يدعم Web Speech API أو الإذن مرفوض | استخدم Chrome أو Edge واسمح بإذن الميكروفون، أو استخدم الكتابة الفورية
| 14 | صوت المتحدث سريع جداً أو غير مناسب النبرة | إعدادات استوديو الصوت الافتراضية | افتح (الإعدادات ← 🎙️ صوت المتحدث AI) واختر ذكر/أنثى ورفيع/تخين والسرعة ونمط iOS/Android
| 15 | بطء طفيف مع 128 قطباً × 33 خطاً | حجم بيانات ضخم (>200,000 قراءة) مع حركة عالية | من (الإعدادات ← الشاشة والجودة) خفّض الحركة لمتوسطة أثناء المسح ثم أعدها للتقرير
| 16 | مربع التحكم أو المهام كبير أو صغير أكثر من اللازم | تم حفظ حجم مخصّص بالسحب من 3 جهات | انقر نقراً مزدوجاً على أي حافة ذهبية أو اضغط \`↺ حجم تلقائي\`
| 17 | خط الواجهة صغير أو باهت تحت الشمس القوية | سطوع الشمس المباشرة على الشاشة | من (الإعدادات ← 🌐 اللغة والخطوط) اضغط \`☀️ وضع الشمس الميداني\` وارفع الحجم إلى 115–125%
| 18 | ظهور شذوذات غريبة على حواف المقطع في Surfer | استقراء Surfer في المثلثين السفليين غير المقاسين | طبّق Assign NoData (Blanking) لشبه المنحرف في Surfer كما في كتالوج Surfer
| 19 | تشوه عمق أو مقاومة خط منحني | استخدام معادلات خط مستقيم في برنامج خارجي | صدّر إحداثيات \`CSV/KML\` الحقيقية واستفد من حساب \`distanceLL\` المدمج في البرنامج
| 20 | فشل فتح ملف CSV حقيقي داخل المحاكاة | خلط بين ملف المحاكاة وملف القياسات الخارجية | استخدم نافذة «عارض CSV الحقيقي» المعزولة لقراءة ملفات الأجهزة الخارجية

@@PAGEBREAK@@
## الفصل 3: بروتوكول فحص المعايرة بصندوق المقاومات القياسية (Dummy Load Verification)
1. صمّم أو استخدم صندوق مقاومات غير حثية (Precision Metal Film 0.1%) بقيمتين مرجعيتين (\`R₁ = 100 Ω\` و\`R₂ = 1,000 Ω\`).
2. افحص الاستقرار الحراري وسجّل القراءة الأمامية \`R_N\` والمتبادلة \`R_R\`.
3. احسب خطأ الدقة \`E_acc = |R_meas − R_ref| / R_ref × 100%\` وخطأ التبادل \`E_rec = 200·|R_N − R_R|/(R_N + R_R)\`.
4. يُعتمد العتاد للموسم الميداني فقط إذا كان \`E_acc < 1.0%\` و\`E_rec < 0.5%\` في جميع القنوات.`,
`## Chapter 1: Complete Preventive Maintenance Schedule
| Subsystem | Interval | Required Maintenance | Acceptance Criterion
| Stainless Steel Stakes | Daily (post-survey) | Wash off salt/mud with fresh water, dry completely, check straightness | Rust-free, tip intact, terminal R < 0.2 Ω
| Take-out Clips | Daily | Clean jaws with fine wire brush & dry contact cleaner, check spring tension | Firm grip, no green oxidation
| Multi-core Electrode Cables | Weekly | Inspect jacket for cuts, test conductor continuity and inter-core insulation | Continuity < 2 Ω • Insulation > 100 MΩ at 250 V DC — by a qualified electrician, cable disconnected from instrument and stakes, nobody touching it, then discharged
| Chassis Ports & Seals | Monthly | Blow dust with dry air, wipe with non-conductive cleaner, verify IP seals | Dry, sand-free connectors
| Battery (Draft: LiFePO4 24V/10Ah) | Every trip | Charge with approved 8S LiFePO4 charger, avoid <20% DoD, store at 50–60% | Normal temperature & balanced cells
| Field PC & Archive | Monthly | Export full \`.ert.json\` backup, verify offline PWA/HTML copy | >30% free storage + 2 independent backups
| Dummy Load Calibration Check | Quarterly | Verify against 0.1% non-inductive 100 Ω & 1 kΩ resistors + Reciprocal | Accuracy error < 1% • Reciprocal < 0.5%

@@PAGEBREAK@@
## Chapter 2: Rapid Field & Software Fault Diagnosis Matrix (20 Scenarios)
1. **Widespread Red Stakes (>5 kΩ):** Dry sand/rock → drive 25–35 cm + brine/bentonite slurry + wait 5 min + recheck ⚡.
2. **Single Red Stake:** Loose clip, broken take-out, or stake on cobble → swap clip, shift 20 cm, check continuity.
3. **High RMS Misfit (>10%):** Powerline 50/60 Hz pickup → set \`T_on = 1000 ms\`, stack \`4×–8×\`, verify with \`Reciprocal QC\`.
4. **Persistent \`FAULT_LATCHED\`:** Never auto-clears across reloads → inspect cables/insulation first, then run 3-step manual PIN unlock in Safety.
5. **Controls Dimmed / Locked:** Active or unsaved survey lock (\`scanLocked\`/\`lineLocked\`) → Save or Reset survey first.
6. **GPS Red/Yellow:** Indoors or permission denied → allow Location, move to open sky (auto-retry active) or plug external USB GNSS.
7. **Offline Desert Without Tiles:** Toggle Map Off to switch instantly to the Split Black Field Screen (100% offline).
8. **Storage Full Warning:** Export full \`.ert.json\` backup then delete older archived sessions.
9. **No \`03_RES3DINV.dat\` in ZIP:** Requires ≥ 2 saved lines in 3D Square Survey mode.
10. **MCU Refuses Output Commands:** Mandatory \`READ_ONLY\` safety posture until formal electrical safety approval.
11. **Voice Speed/Gender Needs Adjustment:** Open Settings → 🎙️ AI Spokesperson Voice (iPhone iOS & Android studio).
12. **Sunlight Readability:** Open Settings → 🌐 Language & Fonts → tap \`☀️ Sunlight Field Mode\`.`);
};

window.ERT_BOOKS.safetyFull = function(ctx){
  const { T } = ctx;
  return T(`## 1. حدود الجهد ومواصفات السلامة المعتمدة في المسودة (\`docs/hardware-spec.md\`)
! تنبيه قانوني وهندسي حرج: هذا الإصدار البرمجي للمحاكاة والتخطيط فقط، ولا يرسل أي أوامر تشغيل أو حقن كهربائي إلى عتاد خارجي. جميع أرقام العتاد التالية مسودة تصميم على الورق تنتظر الفحص والاعتماد الكتابي من مهندس سلامة كهربائية مؤهل قبل التصنيع أو التجربة الميدانية.

| بند السلامة | القيمة / السياسة في المسودة | الحالة
| البطارية الأساسية | 24 فولت (مقترح: LiFePO4 ثماني خلايا 25.6V اسمي / 10Ah) | قرار المالك
| أعلى جهد خرج بين A وB | حتى 120 فولت (والوضع العادي المقترح حتى 60 فولت) | قرار المالك — بانتظار مهندس السلامة
| أقصى تشغيل وفصل عتادي | 110 فولت + فصل بالعتاد الصلب قبل تجاوز 120 فولت | مقترح
| تيار الحقن المقترح | 5 إلى 100 مللي أمبير | مقترح
| أوامر التحكم بالخرج في البرنامج | **ممنوعة تماماً** قبل اعتماد مهندس السلامة (نافذة MCU للقراءة فقط) | قاعدة ثابتة في \`AGENTS.md\`

## 2. لماذا يُمنع اعتبار أي خط أقطاب «آمناً تماماً للمس»؟
- حتى عند جهود منخفضة نسبياً (60–120 فولت)، تنخفض مقاومة جسم الإنسان بشدة في الأرض المبللة أو مع العرق والأملاح.
- الجهد الذي يعكس قطبيته ببطء (+I / −I) قد تُعامله بعض المعايير كتيار متردد بحد أمان أدنى (50 فولت أو أقل في الأرض الرطبة).
- لذلك تُطبّق القواعد الصارمة التالية عند العمل على أي جهاز ERT حقيقي:
  1. **إخلاء كامل لمسار الكابل والأقطاب** وتنبيه ضوئي وصوتي واضح أثناء الحقن.
  2. **زر إيقاف طوارئ عتادي (Hardware E-Stop)** يفصل الدائرة كهربائياً وليس بالبرنامج فقط.
  3. **فحص تلامس بجهد منخفض جداً** وفصل فوري عند انقطاع سلك أو تغير مفاجئ بالتيار.
  4. **تفريغ فوري للخرج بعد كل قياس** ومنع الحقن نهائياً أثناء شحن البطارية.

## 3. قفل العطل الدائم (\`FAULT_LATCHED\`) والرقم السري في البرنامج
- عند رصد أي عطل (\`DESAT\` أو \`IMD\`) ينتقل النظام إلى \`FAULT_LATCHED\` ويُحفظ القفل في \`ert_os_fault_v1\` بحيث **يبقى مقفولاً حتى بعد إعادة التشغيل**.
- لا يُفك القفل إلا يدوياً بـ 3 خطوات متعمدة في نافذة الأمان: (1) مسح العطل ← (2) تأكيد الفحص الميداني ← (3) إدخال الرقم السري للجهاز (يمكن تغييره من نافذة الأمان).`,
`## 1. Voltage Limits & Draft Safety Architecture (\`docs/hardware-spec.md\`)
! Critical Engineering Notice: This software release is a simulator and planner only; it transmits zero injection commands to external hardware. All hardware values below are paper design drafts awaiting written approval by a qualified electrical safety engineer prior to manufacture or field testing.

| Safety Parameter | Draft Value / Policy | Status
| Battery Pack | 24 V (proposed: 8S LiFePO4 25.6 V nominal / 10 Ah) | Owner decision
| Maximum Output A–B | Up to 120 V (proposed normal mode up to 60 V) | Owner decision — pending safety engineer
| Operating Cap & Hardware Trip | 110 V + hardware cutoff below 120 V | Proposed
| Proposed Output Current | 5 to 100 mA | Proposed
| Software Output Commands | **Strictly forbidden** prior to safety review (MCU is \`READ_ONLY\`) | Fixed rule in \`AGENTS.md\`

## 2. Mandatory Electrical Field Safety Rules
- Never assume any connected survey line is "safe to touch": wet soil, sweat, and slow polarity reversal lower safe touch-voltage thresholds significantly.
- Required hardware protections in the draft design: physical hardware Emergency Stop, ultra-low-voltage pre-check, open-wire instant trip, audible/visual injection warning, post-pulse active discharge, and charging interlock.

## 3. Persistent \`FAULT_LATCHED\` & Manual 3-Step PIN Unlock
- Any latched fault persists in \`ert_os_fault_v1\` across reloads and reboots and never clears automatically.
- Recovery requires 3 deliberate manual steps inside Safety: (1) Clear → (2) Confirm physical check → (3) Local Safety PIN (it can be changed in the safety window).`);
};

window.ERT_BOOKS.hardwareFull = function(ctx){
  const { T } = ctx;
  return T(`## مواصفات العتاد المرجعية — مسودة التصميم الكاملة (\`docs/hardware-spec.md\`)
! جميع الأرقام التالية تصميم هندسي على الورق ولم يُختبر عتادياً بعد، ولا تُستخدم للتصنيع قبل اعتماد مهندس سلامة كهربائية.

| البند الهندسي | القيمة / المكوّن | الحالة
| البطارية | 24 فولت (مقترح: LiFePO4 8S — 25.6V اسمي، 10Ah) | قرار (24V) / مقترح (النوع والسعة)
| أعلى جهد للخرج بين A وB | 120 فولت (أقصى تشغيل مقترح 110 فولت، الوضع العادي حتى 60 فولت) | قرار (120V) — بانتظار اعتماد مهندس السلامة
| تيار الحقن | 5 إلى 100 مللي أمبير | مقترح
| العمق المستهدف التصميمي | 30 متراً (وقابل للتوسع حسب طول الخط والمصفوفة) | مقترح
| المحول الرقمي التماثلي للقياس (ADC) | AD7124-4 (دقة 24-bit Sigma-Delta منخفض الضوضاء) | مرشح للمراجعة
| المتحكم الدقيق (MCU) | عائلة STM32L4 منخفضة الاستهلاك | مرشح للمراجعة
| مكبر الدخل التفاضلي (INA) | AD8220 أو INA333 (معاوقة دخل فائقة لقياس M–N) | مرشح للمراجعة
| عدد الأقطاب ولوحة التبديل والكابلات والعلبة | تُحدد وتُعتمد مع المالك ومهندس السلامة | غير محدد بعد

### ما أُلغي نهائياً من التصميم القديم (REV228)
أُلغيت بطارية 48V ومسار 600V ثم 1200V وتيار 3A وكل المكونات المبنية عليها (C3M0030170K وUCC21750 ومحول 2:32). تُعاد مراجعة جميع مكونات اللوحة على الجهد المنخفض الجديد (24V / حتى 120V).`,
`## Reference Hardware Specification — Complete Design Draft (\`docs/hardware-spec.md\`)
! All values below are paper design targets, untested in physical hardware, and must not be manufactured prior to formal electrical safety engineer sign-off.

| Engineering Item | Value / Candidate Component | Status
| Battery Pack | 24 V (proposed: 8S LiFePO4 25.6 V nominal, 10 Ah) | Decided (24 V) / Proposed (chemistry)
| Maximum Output A–B | 120 V (proposed 110 V cap; normal mode up to 60 V) | Decided (120 V) — pending safety engineer
| Output Current | 5 to 100 mA | Proposed
| Design Target Depth | 30 m (scalable with spread length & array) | Proposed
| Measurement ADC | AD7124-4 (low-noise 24-bit Sigma-Delta) | Candidate
| Microcontroller | STM32L4 low-power family | Candidate
| Instrumentation Amplifier | AD8220 or INA333 (high input impedance for M–N) | Candidate
| Switching Matrix, Cables & Enclosure | Pending joint selection & safety sign-off | Unspecified

### Cancelled Legacy Architecture (REV228)
The legacy 48 V battery, 600 V / 1200 V high-voltage path, 3 A stage, and associated parts (C3M0030170K, UCC21750, 2:32 transformer) are permanently cancelled in favor of the lower-voltage architecture.`);
};

window.ERT_BOOKS.commsFull = function(ctx){
  const { T } = ctx;
  return T(`## 1. سياسة الحماية والموثوقية: نافذة الاتصالات للقراءة فقط (\`READ_ONLY\`)
تُعد نافذة الاتصالات (\`openModal("mcu")\`) مركز تشخيص وربط شامل بين البرنامج والعتاد الميداني. لضمان السلامة الكهربائية الكاملة أثناء التطوير والاختبار الميداني، تعمل هذه النافذة وفق **ثلاث قواعد صارمة غير قابلة للتعطيل**:
1. **وضع القراءة فقط (\`READ_ONLY\`):** يُسمح فقط بأوامر التشخيص الآمنة مثل قراءة الهوية (\`IDENT\`) وفحص النبض (\`PING\`) ومراقبة سجل البيانات (\`TX/RX\`). يُرفض ويُحظر تلقائياً أي أمر يطلب حقن تيار، أو تفعيل ريليه، أو شحن مكثفات، أو تعديل الجهد.
2. **إثبات الاتصال الحقيقي (\`gotRx\`):** فتح المنفذ وحده لا يعني اتصال الجهاز. لا تتحول حالة القناة إلى **متصل حيّ (\`isLive = true\`)** إلا بعد استلام بايتات فعلية من الطرف الآخر عبر \`RX\`.
3. **إشعار المحاكاة الدائم:** عند عدم اتصال عتاد حقيقي، يبقى البرنامج في وضع المحاكاة مع إظهار الإشعار بوضوح، ولا تُنسب أي قراءات محاكية إلى جهاز مادي.

## 2. مصفوفة المقارنة الشاملة بين قنوات الاتصال التسع
| القناة | المعيار / الطبقة الفيزيائية | أقصى مدى تقريبي | السرعة القياسية | مقاومة التشويش | أنسب استخدام ميداني |
| **USB Serial (VCP)** | USB 2.0 / CDC / UART TTL | 3–5 م (أو كابل نشط) | \`115200 bps (8N1)\` | متوسطة | الربط المباشر بالحاسوب أو اللاب توب وأجهزة GPS المكتبية |
| **RS-232** | TIA/EIA-232-F (أحادي الطرف ±12V) | حتى 15 م | \`9600–115200 bps\` | متوسطة | الأجهزة الصناعية القديمة والكونسول الميداني القصير |
| **RS-485** | TIA/EIA-485-A (تفاضلي نصف مزدوج) | حتى 1200 م | \`9600–115200 bps\` | **عالية جداً** | خطوط المسح الطويلة والبيئات ذات التشويش الكهرومغناطيسي |
| **CAN / CAN-FD** | ISO 11898 (تفاضلي متعدد العقد) | 40 م–1 كم (حسب السرعة) | \`250k / 500k bps\` | **عالية جداً** | تشخيص الوحدات بوضع الاستماع فقط (Listen-Only) |
| **Fiber Optic** | ألياف ضوئية تسلسلية (MMF/SMF) | 100 م–كم (حسب المحوّل) | \`115200 bps\` | **ممتازة** | العزل الكهرومغناطيسي الكامل (يُقاس العزل خارجياً) |
| **Bluetooth** | BLE GATT / SPP (2.4 GHz) | 10–30 م مفتوح | متغيرة | متوسطة | قراءة لاسلكية قريبة المدى من الهاتف أو التابلت |
| **Wi-Fi** | IEEE 802.11 (TCP / WebSocket) | 30–100 م | LAN / AP | متوسطة | مراقبة لاسلكية محلية داخل الموقع أو المعمل |
| **Ethernet LAN** | IEEE 802.3 (100/1000BASE-T) | 100 م (Cat5e/Cat6) | 100/1000 Mbps | عالية | المحطات الثابتة والمختبرات الجامعية |
| **Remote Link** | TLS 1.3 + WebSocket (\`wss://\`) | عبر الإنترنت | متغيرة | عالية (مشفر) | المراقبة الآمنة عن بُعد برمز وصول مؤقت في الذاكرة فقط |

## 3. الشرح الهندسي الوافي لكل طريقة اتصال

### 3.1 الاتصال عبر \`USB Serial\` (Web Serial API / Virtual COM Port)
أكثر الطرق شيوعاً للربط المباشر مع المتحكمات الحديثة (ESP32، STM32، Arduino) ومحولات USB-UART.
- **الشرائح الشائعة وتعريفاتها (Windows 32-bit و64-bit):**
  - **FTDI (FT232RL / FT232H):** الأعلى استقراراً في البيئات الصناعية — تعريف VCP الرسمي من FTDI.
  - **WCH (CH340 / CH341):** شائع في اللوحات الاقتصادية — تعريف \`CH341SER\`.
  - **Silicon Labs (CP2102 / CP2104):** مستقر جداً مع ESP32 — تعريف \`CP210x VCP\`.
  - **STM32 Native USB CDC:** يستخدم تعريف \`STSW-STM32102\` أو تعريف Windows القياسي (WinUSB/usbser).
  - **ESP32-S3 Native USB:** يظهر مباشرة كمنفذ تسلسلي افتراضي (CDC-ACM) بدون محوّل خارجي.
- **إعداد الإطار القياسي:** \`115200 bps\`، \`8\` بت بيانات، \`N\` بدون بت تكافؤ (Parity)، \`1\` بت إيقاف (\`8N1\`).
- **التوافق:** يعمل مباشرة عبر \`Web Serial API\` في **Chrome / Edge / Electron (Windows)**، ويحتاج على أندرويد إلى **USB-OTG** مع صلاحية الوصول للجهاز التسلسلي.

### 3.2 الاتصال التسلسلي \`RS-232\` (DB9)
معيار صناعي كلاسيكي يعتمد على مستويات جهد سالبة وموجبة (\`+5..+15V\` للمنطق 0، و\`−5..−15V\` للمنطق 1) مما يمنحه مناعة أفضل من TTL لكن لمسافات قصيرة (**أقل من 15 متراً**).
- **توصيل DB9 الأساسي (3 أسلاك):** الطرف \`2 (RX)\` ← يستقبل، الطرف \`3 (TX)\` ← يرسل، الطرف \`5 (GND)\` ← أرضي مشترك.
- **خطأ شائع:** يجب تبديل \`TX ↔ RX\` (كابل Null-Modem) بين جهازين متماثلين (DTE-to-DTE).
- **فحص سريع:** عند عدم وضوح الاستجابة، اختبر قصر \`TX\` مع \`RX\` (Loopback) للتأكد من سلامة المنفذ والكابل.

### 3.3 ناقل \`RS-485\` وبروتوكول \`Modbus RTU\`
المعيار الذهبي في الأنظمة الميدانية والصناعية لمسافات تصل إلى **1200 متر**. يعمل بنقل **تفاضلي (Differential)** على سلكين مجدولين محميين (\`A+\` و\`B−\`) مما يلغي معظم التشويش الكهرومغناطيسي المشترك (Common-Mode Noise).
- **قواعد التوصيل الأساسية:**
  1. **مقاومات الإنهاء (\`120 Ω\`):** تُركّب على طرفي الخط فقط (البداية والنهاية) لمنع انعكاس الإشارة.
  2. **طوبولوجيا الخط (Daisy-Chain):** تجنب التفرعات الطويلة (Stubs) أو توصيل النجمة.
  3. **الأرضي المرجعي (\`COM/SHIELD\`):** يُؤرّض الغلاف المعدني من **طرف واحد فقط** لتفادي الحلقات الأرضية (Ground Loops).
- **إطار \`Modbus RTU\` للقراءة التشخيصية فقط:**
  \`[عنوان العبد 1 بايت] | [كود الوظيفة 03/04] | [عنوان البداية 2 بايت] | [عدد السجلات 2 بايت] | [CRC-16 2 بايت]\`
  يُستخدم هذا الوضع لقراءة سجلات الحالة والقياسات فقط، ولا تُرسل أوامر كتابة (\`FC05/FC06/FC15/FC16\`) للخرج عالي الجهد.

### 3.4 ناقل \`CAN / CAN-FD\` (وضع الاستماع فقط — \`Listen-Only\`)
بروتوكول متين متعدد العقد مصمم أصلًا للسيارات والمعدات الثقيلة:
- يعمل بخطين تفاضليين (\`CAN_H\` و\`CAN_L\`) مع مقاومة إنهاء \`120 Ω\` في طرفي الناقل.
- **في ERT OS 4000:** يتم التفعيل بوضع **الاستماع فقط (\`Listen-Only\`)**، أي أن المحوّل (مثل CANable) يستقبل إطارات التشخيص ولا يرسل أي نبضة ACK أو أوامر تشغيل حتى لا يتدخل في عمل الناقل إطلاقاً.

### 3.5 وصلة الألياف الضوئية (\`Fiber Optic Serial\`)
تُستخدم عندما يكون الموقع مجاوراً لمحطات جهد عالٍ أو أجهزة بث أو عندما يلزم فصل كهربائي تام بين وحدة القياس والحاسوب:
- تنقل البيانات على شكل نبضات ضوئية غير متأثرة بالمجالات الكهرومغناطيسية.
- ! **ملاحظة سلامة:** درجة العزل الكهربائي الفعلية تعتمد بالكامل على المحوّل الضوئي والكابل المستخدمَين ويجب قياسها واعتمادها خارجياً؛ البرنامج لا يختبر العزل الفيزيائي.

### 3.6 الاتصال عبر \`Bluetooth\` (BLE / SPP)
مناسب للمسح الميداني السريع بدون كابلات عند قرب المشغل من الوحدة (مدى عملي \`10–30 م\` في الفضاء المفتوح):
- يعمل بتردد \`2.4 GHz\` (يتأثر بالجدران المعدنية والرطوبة الكثيفة والزحام اللاسلكي).
- في المتصفح يتوفر \`Web Bluetooth\` فقط لنمط **BLE GATT** عبر \`HTTPS\` أو \`localhost\`، ولا يدعم كل المتصفحات \`Bluetooth Classic SPP\`.

### 3.7 الاتصال عبر \`Wi-Fi\` (شبكة محلية LAN / نقطة وصول AP)
يوفر عرضاً لاسلكياً فورياً لقراءات التشخيص على الأجهزة اللوحية أو الحواسيب المحمولة ضمن نفس الشبكة:
- يُفضّل **نطاق \`2.4 GHz\`** للمدى الأوسع في الميدان المفتوح، و**\`5 GHz\`** للسرعة الأعلى داخل المعامل.
- يجب حماية نقطة الوصول بكلمة مرور قوية \`WPA2/WPA3\` وتخصيص عنوان IP ثابت عند الربط المستمر.

### 3.8 شبكة \`Ethernet LAN\` (RJ45)
الخيار الأكثر ثباتاً وموثوقية في **الجامعات والمختبرات الثابتة**:
- كابل Cat5e أو Cat6 بطول أقصى **100 متر** بين الجهاز والسويتش/الراوتر.
- صفر تداخل لاسلكي وزمن استجابة شبه ثابت (Low Jitter).

### 3.9 الرابط البعيد المشفر (\`Remote WSS\` فقط)
عند الحاجة لمراقبة التشخيص عن بُعد عبر الإنترنت:
- يُلزم البرنامج باستخدام بروتوكول **\`wss://\` المشفر (TLS)** فقط ويرفض \`ws://\` غير المشفر للمضيفات الخارجية.
- يُحفظ رمز الجلسة المؤقت **في الذاكرة فقط** (لا يُكتب على القرص أو \`localStorage\`) ويُلغى فور إغلاق الجلسة.

## 4. توصيل أجهزة تحديد الموقع \`GPS / GNSS\` (معيار \`NMEA 0183\`)
يتعامل البرنامج مع موقعين للموقع الجغرافي:
1. **مستقبل GPS خارجي عبر USB/COM (بروتوكول \`NMEA 0183\`):**
   - السرعة القياسية: \`4800\` أو \`9600\` أو \`115200 bps\` (\`8N1\`).
   - الجمل الأساسية: **\`$GNGGA / $GPGGA\`** (خط العرض، خط الطول، الارتفاع، عدد الأقمار، جودة الإشارة HDOP) و**\`$GPRMC / $GNRMC\`** (السرعة، الاتجاه، التاريخ، حالة القفل \`A=صحيح / V=تحذير\`).
2. **تحديد الموقع داخل نسخة الويندوز (Windows \`GeoCoordinateWatcher\`):**
   - تعتمد نسخة Electron المكتبية على خدمة الموقع الأصلية للويندوز كبديل احتياطي مباشر عندما لا يتوفر مفتاح خدمة Google السحابية، مما يتيح التقاط الموقع فوراً مثل المتصفح بشرط تفعيل **«خدمات الموقع»** في إعدادات Windows.

## 5. فحص \`PING\` و\`IDENT\` وتفسير سجل \`TX/RX\`
- **\`PING\`:** يتحقق من حياة الطرف المقابل وزمن الاستجابة بالملي ثانية (RTT).
- **\`IDENT\`:** يقرأ سلسلة التعريف والإصدار لتأكيد نوع الوحدة قبل أي تحليل.
- **مؤشرات السجل الحي:**
  - **رموز مشوّهة / مربعات غير مفهومة:** عدم تطابق سرعة \`Baud Rate\` أو إعداد \`8N1\`.
  - **\`TX\` يومض و\`RX\` صامت:** عكس أسلاك \`TX/RX\` أو منفذ COM خاطئ أو كابل شحن فقط (لا ينقل بيانات).
  - **انقطاع متكرر:** كابل USB رديء أو هبوط جهد التغذية أو تداخل كهرومغناطيسي قوي.

## 6. دليل استكشاف الأعطال الميداني السريع
| العرض / المشكلة | السبب الأكثر احتمالاً | الحل العملي |
| لا يظهر منفذ COM في Windows | تعريف الشريحة غير مثبّت أو كابل شحن فقط | شغّل \`drivers/check-drivers.bat\` أو معالج \`AUTORUN_WIZARD.ps1\` وجرّب كابل بيانات |
| علامة تعجب صفراء في إدارة الأجهزة | عدم توافق تعريف 32/64-bit | ثبّت تعريف CH340/CP2102/FTDI المطابق لنواة الويندوز |
| تم الفتح ولكن الحالة غير متصل | لم تصل بايتات \`RX\` حقيقية بعد | اضغط \`PING\` ثم راجع سرعة \`Baud\` والتوصيل |
| ضوضاء عالية على RS-485 | غياب مقاومات الإنهاء أو طول التفرع | أضف \`120 Ω\` عند طرفي الخط واستخدم كابل مجدول محمي |
| لا يتعرف المتصفح على USB | متصفح لا يدعم Web Serial أو فتح بـ HTTP | استخدم Chrome/Edge عبر \`HTTPS\` أو \`localhost\` أو تطبيق الويندوز |
| GPS عالق على «جاري البحث» | الموقع داخل مبنى أو خدمة موقع الويندوز متوقفة | فعّل **خدمات الموقع** في Windows أو اخرج للسماء المكشوفة / اربط GPS خارجي |
| خطأ CRC في Modbus RTU | انعكاس إشارة أو سرعة خاطئة أو تشويش | خفّض السرعة إلى \`9600 bps\` وافحص إنهاء الخط \`120 Ω\` |`,

`## 1. Strict \`READ_ONLY\` Safety & Live Verification Posture
The Communications window (\`openModal("mcu")\`) is the unified hardware diagnostics and link hub. To guarantee absolute electrical safety during field and lab work, it enforces **three non-negotiable rules**:
1. **Strict \`READ_ONLY\` Mode:** Only passive diagnostics (\`IDENT\`, \`PING\`, and \`TX/RX\` monitoring) are permitted. Any command attempting to trigger current injection, relays, capacitor charging, or HV changes is blocked automatically.
2. **True Live Verification (\`gotRx\`):** Opening a port does not prove a device is connected. A channel is marked **Live (\`isLive = true\`)** only after genuine response bytes arrive on \`RX\`.
3. **Permanent Simulation Notice:** When no physical hardware responds, the app clearly remains in simulation mode and never attributes simulated readings to real equipment.

## 2. Comprehensive Comparison Matrix of All 9 Channels
| Channel | Standard / Physical Layer | Typical Max Range | Standard Rate | Noise Immunity | Best Field Use Case |
| **USB Serial (VCP)** | USB 2.0 / CDC / UART | 3–5 m (longer active) | \`115200 bps (8N1)\` | Moderate | Direct laptop/PC link & desktop GPS receivers |
| **RS-232** | TIA/EIA-232-F (±12V single-ended) | Up to 15 m | \`9600–115200 bps\` | Moderate | Legacy industrial consoles & short bench links |
| **RS-485** | TIA/EIA-485-A (half-duplex diff.) | Up to 1200 m | \`9600–115200 bps\` | **Very High** | Long survey runs & high-EMI environments |
| **CAN / CAN-FD** | ISO 11898 (multi-node diff.) | 40 m–1 km (rate-dep.) | \`250k / 500k bps\` | **Very High** | Listen-only module diagnostics without bus impact |
| **Fiber Optic** | Optical serial (MMF/SMF) | 100 m–km (per trans.) | \`115200 bps\` | **Excellent** | Electrical isolation (verify physically) |
| **Bluetooth** | BLE GATT / SPP (2.4 GHz) | 10–30 m open | Variable | Moderate | Short-range wireless readout on phone/tablet |
| **Wi-Fi** | IEEE 802.11 (TCP / WebSocket) | 30–100 m | LAN / AP | Moderate | Local wireless monitoring in field or lab |
| **Ethernet LAN** | IEEE 802.3 (100/1000BASE-T) | 100 m (Cat5e/Cat6) | 100/1000 Mbps | High | Fixed university lab & monitoring stations |
| **Remote Link** | TLS 1.3 + WebSocket (\`wss://\`) | Internet | Variable | High (encrypted) | Remote monitoring via in-memory ephemeral token |

## 3. Deep Engineering Guide to Every Communication Method

### 3.1 \`USB Serial\` (Web Serial API / Virtual COM Port)
The most common direct link for modern microcontrollers (ESP32, STM32, Arduino) and USB-UART bridges.
- **Common Bridge Chipsets & Drivers (Windows 32-bit & 64-bit):**
  - **FTDI (FT232RL / FT232H):** Highest industrial stability — official FTDI VCP driver.
  - **WCH (CH340 / CH341):** Common on budget boards — \`CH341SER\` driver.
  - **Silicon Labs (CP2102 / CP2104):** Widely used with ESP32 — \`CP210x VCP\` driver.
  - **STM32 Native USB CDC:** \`STSW-STM32102\` or standard Windows \`usbser\` driver.
  - **ESP32-S3 Native USB:** Enumerates directly as a CDC-ACM virtual COM port.
- **Standard Framing:** \`115200 bps\`, \`8\` data bits, \`N\` no parity, \`1\` stop bit (\`8N1\`).
- **Platform Support:** Native \`Web Serial API\` in **Chrome / Edge / Electron (Windows)**; Android requires **USB-OTG** with serial permission.

### 3.2 \`RS-232\` (DB9 Industrial Serial)
Classic point-to-point standard using bipolar levels (\`+5..+15V\` / \`−5..−15V\`) for better noise margin than raw TTL over short links (**<15 m**).
- **Minimal DB9 Pinout:** Pin \`2 (RX)\`, Pin \`3 (TX)\`, Pin \`5 (GND)\`.
- **Common Pitfall:** DTE-to-DTE links require a crossover (**Null-Modem**) cable swapping \`TX ↔ RX\`.
- **Quick Test:** Short \`TX\` to \`RX\` (**Loopback**) to verify the port and cable independently.

### 3.3 \`RS-485\` & \`Modbus RTU\`
The gold standard for rugged field telemetry up to **1200 m**, using differential signaling over shielded twisted pair (\`A+\` / \`B−\`) to reject common-mode noise.
- **Wiring Rules:**
  1. Place **\`120 Ω\` termination resistors** strictly at both ends of the bus.
  2. Wire as a linear **daisy-chain** — avoid star topology or long stubs.
  3. Ground the cable shield at **one end only** to prevent ground loops.
- **Read-Only \`Modbus RTU\` Frame:**
  \`[Slave Addr 1B] | [Func 03/04] | [Start Reg 2B] | [Qty 2B] | [CRC-16 2B]\`
  Diagnostic reads only — write functions (\`FC05/FC06/FC15/FC16\`) are never sent to HV outputs.

### 3.4 \`CAN / CAN-FD\` (\`Listen-Only\` Mode)
Robust multi-node differential bus (\`CAN_H / CAN_L\`, \`120 Ω\` dual termination):
- **In ERT OS 4000:** Runs strictly in **\`Listen-Only\`** mode so adapters (e.g., CANable) passively inspect diagnostic frames without injecting ACKs or altering bus timing.

### 3.5 \`Fiber Optic Serial\`
Ideal near high-voltage substations or high-EMI sites:
- Carries optical pulses immune to electromagnetic interference.
- ! **Safety Note:** Actual dielectric isolation depends solely on the external optical transceiver and cable and must be verified with appropriate instruments; the software does not test physical isolation.

### 3.6 \`Bluetooth\` (BLE / SPP)
Cable-free short-range telemetry (\`10–30 m\` line-of-sight on \`2.4 GHz\`):
- Browser \`Web Bluetooth\` supports **BLE GATT** over \`HTTPS\`/\`localhost\` only; \`Bluetooth Classic SPP\` requires native apps or desktop bridges.

### 3.7 \`Wi-Fi\` (Local LAN / SoftAP)
Wireless local monitoring across tablets and laptops:
- Prefer **\`2.4 GHz\`** for open-field range and **\`5 GHz\`** for lab throughput; secure APs with \`WPA2/WPA3\` and static IPs for continuous monitoring.

### 3.8 \`Ethernet LAN\` (IEEE 802.3)
Most deterministic choice for **university labs and fixed stations** (Cat5e/Cat6 up to **100 m**, zero RF interference, low jitter).

### 3.9 Encrypted Remote Link (\`wss://\` Only)
For remote diagnostics over the internet:
- Strictly enforces **TLS-encrypted \`wss://\`** (blocking unencrypted \`ws://\` to external hosts).
- Uses an **ephemeral in-memory token only** (never persisted to disk or \`localStorage\`).

## 4. External \`GPS / GNSS\` (\`NMEA 0183\`) & Native Windows Location
1. **External USB/COM GPS Receiver (\`NMEA 0183\`):**
   - Typical baud rates: \`4800\`, \`9600\`, or \`115200 bps\` (\`8N1\`).
   - Key sentences: **\`$GNGGA / $GPGGA\`** (lat/lon, altitude, satellites, HDOP) and **\`$GPRMC / $GNRMC\`** (speed, heading, date, fix status \`A=valid / V=warning\`).
2. **Windows Desktop Native Location (\`GeoCoordinateWatcher\`):**
   - Electron uses Windows' native location stack as an automatic fallback when no private Google Geolocation API key is present, matching browser behavior once **Windows Location Services** are enabled.

## 5. \`PING\`, \`IDENT\`, & Reading the \`TX/RX\` Console
- **\`PING\`:** Verifies live responsiveness and round-trip latency (ms).
- **\`IDENT\`:** Queries device identity and firmware version before analysis.
- **Quick Diagnosis:** Garbled characters = baud/\`8N1\` mismatch; blinking \`TX\` with silent \`RX\` = swapped wires, wrong COM port, or charge-only USB cable; frequent drops = poor cable, brownout, or EMI.

## 6. Field Troubleshooting Playbook
| Symptom | Most Likely Cause | Practical Fix |
| No COM port in Windows | Missing driver or charge-only cable | Run \`drivers/check-drivers.bat\` or \`AUTORUN_WIZARD.ps1\` and try a data cable |
| Yellow \`!\` in Device Manager | 32/64-bit driver mismatch | Install matching CH340/CP2102/FTDI driver for your OS architecture |
| Port opens but status stays offline | No genuine \`RX\` bytes received | Send \`PING\`, check baud rate, and inspect wiring |
| Heavy noise on RS-485 | Missing termination or long stubs | Add \`120 Ω\` resistors at both ends and use shielded twisted pair |
| Browser cannot see USB | Unsupported browser or plain HTTP | Use Chrome/Edge over \`HTTPS\`/\`localhost\` or the Windows desktop app |
| GPS stuck on Searching | Indoors or Windows Location disabled | Enable **Windows Location Services**, move outdoors, or connect external USB GPS |
| Modbus CRC errors | Signal reflection, EMI, or wrong baud | Lower rate to \`9600 bps\` and verify \`120 Ω\` end termination |`);
};

window.ERT_BOOKS.aiAssistantFull = function(ctx){
  const { T } = ctx;
  return T(`## 1. المتحدث الذكي الشامل (TerraMind AI) — الكتابة، الإملاء، والاتصال الصوتي
يوفر المتحدث الذكي (\`openModal("ai_voice")\`) إجابات فورية مستندة إلى جميع الكتب الـ 17 وإلى قراءات المسح الحالي:
- **الكتابة المباشرة والأزرار السريعة:** تعمل 100% محلياً بدون إنترنت.
- **الإملاء الصوتي (\`🎤 فويس يكتب\`):** يحوّل كلامك لنص قابل للتعديل والإرسال.
- **الاتصال الصوتي المباشر (\`📞 اتصال صوتي مباشر\`):** جلسة حوار صوتي مستمرة مع مؤشر نبض حي وقراءة صوتية للردود.
- **ملاحظة الخصوصية:** عند تفعيل الميكروفون قد يرسل المتصفح الصوت لخدمة التعرف الصوتي عبر الإنترنت.

## 2. استوديو صوت المتحدث AI في الإعدادات (نمط آيفون iOS + نمط أندرويد Android)
من **الإعدادات ← 🎙️ صوت المتحدث AI** (أو عبر زر \`⚙️ إعدادات الصوت\` داخل نافذة المتحدث) تتحكم بالكامل في:
- **الجنس:** تلقائي / 👩 أنثى (Female) / 👨 ذكر (Male) مع مطابقة ذكية لأصوات النظام وتعويض طبقة الصوت تلقائياً.
- **سُمك ونبرة الصوت:** 5 درجات جاهزة (**رفيع حاد** ← **رفيع ناعم** ← **طبيعي** ← **متوسط تخين** ← **تخين جهوري**) + منزلق ضبط دقيق للـ Pitch (\`0.50 – 1.80\`).
- **سرعة الكلام ومستوى الصوت:** منزلق آيفون البصري (\`🐢 بطيء ↔ 🐇 سريع\`) من \`0.50×\` حتى \`2.00×\` + 5 سرعات سريعة + مستوى الصوت (\`10%–100%\`) + اختيار أي صوت مثبّت في جهازك.
- **🍎 إعدادات آيفون (iOS / Siri & Spoken Content):** جودة الصوت (Standard / Enhanced / Premium)، التوقف الطبيعي بين الجمل (0–500 ms)، النطق التلقائي، النطق عند النقر على أي رسالة (Speak Selection)، وخفض أصوات التطبيق أثناء الحديث (Audio Ducking).
- **🤖 إعدادات أندرويد (Google TTS):** اختيار المحرك المفضل (تلقائي / Google Speech / Neural)، أسلوب النبرة (طبيعي / رسمي علمي / ميداني بطيء واضح)، تضخيم صوت الميدان (Amplify)، تفضيل الأصوات المحلية بدون إنترنت، ونطق الوحدات الهندسية كاملاً (\`Ω·m\` → «أوم متر»).

## 3. مخطط الاستكشاف العلمي وتخصيص الخطوط وتحجيم النوافذ
- **مخطط الاستكشاف الذكي:** يحسب المصفوفة المثلى وطول الخط وأقصى عمق متوسط فعلي من \`arrayQuads().reach\` وفحص Nyquist وشروط الأقطاب البعيدة، ويحترم زر تطبيقه قفل \`scanLocked()\` بالكامل.
- **الخطوط والوضوح (الإعدادات ← 🌐 اللغة والخطوط):** 10 خطوط، حجم 85–140%، سماكة 400–900، ووضع الشمس الميداني.
- **تحجيم التحكم والمهام من 3 جهات:** اسحب الحافة اليمنى أو اليسرى أو السفلية أو الزاويتين، أو انقر مرتين / اضغط \`↺ حجم تلقائي\`.`,
`## 1. TerraMind AI Voice Assistant — Chat, Dictation & Live Voice Call
TerraMind AI (\`openModal("ai_voice")\`) searches all 17 library books and inspects live session telemetry:
- **Text Chat & Quick Chips:** Runs 100% locally offline.
- **Voice Dictation:** Transcribes speech straight into the input box for review before sending.
- **Live Voice Call:** Hands-free back-and-forth voice conversation with animated status orb and spoken answers.
- **Privacy Notice:** Using microphone dictation or voice calls may transmit audio to your browser's online speech recognition service.

## 2. iPhone (iOS) & Android AI Voice Settings Studio
Open **Settings → 🎙️ AI Spokesperson Voice** (or press \`⚙️ Voice Settings\` inside AI Voice) to customize:
- **Gender:** Auto / Female / Male with intelligent OS voice matching and automatic pitch compensation.
- **Voice Thickness & Pitch:** 5 timbre presets (High/Thin, Light/Soft, Natural, Warm/Full, Deep/Bass) plus fine Pitch slider (\`0.50–1.80\`).
- **Speaking Rate & Volume:** Visual 🐢 ↔ 🐇 rate slider (\`0.50×–2.00×\`), 5 quick presets, Volume (\`10–100%\`), and installed OS voice selector.
- **🍎 iPhone (iOS / Siri) Controls:** Voice Quality (Standard/Enhanced/Premium), Natural Sentence Pause (0–500 ms), Auto-Speak, Speak Selection (tap any reply), and Audio Ducking.
- **🤖 Android (Google TTS) Controls:** Preferred Engine (System/Google/Neural), Intonation (Natural/Formal/Slow Field), Amplify Speech Volume, Local Offline Voice Priority, and Full Spoken Engineering Units.

## 3. Scientific Survey Planner, Typography & 3-Sided Resizable Panels
- **Target Planner:** Computes optimal array, exact \`arrayQuads().reach\` median depth, Nyquist spacing check, and remote electrode placement while strictly respecting \`scanLocked()\`.
- **Fonts & 3-Sided Resize:** Configure 10 fonts and sunlight contrast in Language & Fonts; resize Control and Tasks panels from left, right, bottom, and lower corners with Auto Size reset.`);
};

window.ERT_BOOKS.glossaryFull = function(ctx){
  const { T } = ctx;
  const TERMS = [
    ['A, B', 'قطبا حقن التيار الكهربائي (+I و−I)', 'Current injection electrodes (+I and −I)'],
    ['M, N', 'قطبا قياس فرق الجهد (ΔV)', 'Potential measurement electrodes (ΔV)'],
    ['a', 'أصغر مسافة أساسية بين قطبين متجاورين (متر أو سم)', 'Unit electrode spacing between adjacent stakes (m or cm)'],
    ['n', 'معامل الفصل / مستوى العمق (عدد مضاعفات المسافة a)', 'Dipole separation index / depth level (multiple of a)'],
    ['L', 'الطول الكلي لخط الأقطاب L = (N − 1) × a', 'Total spread length L = (N − 1) × a'],
    ['I', 'شدة تيار الحقن المقاس بالأمبير أو المللي أمبير (mA)', 'Injected current amplitude in amperes or milliamps (mA)'],
    ['ΔV', 'فرق الجهد المقاس بين القطبين M وN بالمللي فولت (mV)', 'Measured potential difference between M and N in millivolts (mV)'],
    ['R', 'المقاومة الانتقالية المقاسة R = ΔV / I (أوم Ω)', 'Transfer resistance R = ΔV / I (ohms Ω)'],
    ['K', 'المعامل الهندسي للمصفوفة بالمتر (يعتمد على مواقع الأقطاب فقط)', 'Array geometric factor in metres (depends strictly on electrode geometry)'],
    ['ρ (Rho)', 'المقاومة الكهربية الحقيقية للصخر أو التربة (Ω·m)', 'True electrical resistivity of earth material (Ω·m)'],
    ['ρa', 'المقاومة الظاهرية المحسوبة ρa = K · (ΔV / I) في وسط غير متجانس', 'Apparent resistivity ρa = K · (ΔV / I) over heterogeneous earth'],
    ['σ (Sigma)', 'التوصيلية الكهربية وتساوي مقلوب المقاومة (S/m)', 'Electrical conductivity, reciprocal of resistivity (S/m)'],
    ['Rc', 'مقاومة تلامس الوتد المعدني مع التربة (كيلو أوم kΩ)', 'Electrode-to-ground contact resistance (kΩ)'],
    ['z_e', 'العمق الوسيط للتحري (Edwards 1977): نصف الإشارة فوقه ونصفها تحته', 'Median depth of investigation (Edwards 1977): half of sensitivity lies above, half below'],
    ['ERT', 'التصوير المقطعي بالمقاومة الكهربية ثنائي أو ثلاثي الأبعاد', 'Electrical Resistivity Tomography (2D or 3D)'],
    ['VES', 'السبر الكهربائي الرأسي لقياس تغير الطبقات مع العمق', 'Vertical Electrical Sounding measuring vertical stratification'],
    ['IP / M', 'الاستقطاب المستحث / قابلية الشحن (Chargeability) بالملي ثانية', 'Induced Polarization / Chargeability M measured in milliseconds'],
    ['SP', 'جهد الاستقطاب الذاتي الطبيعي للأرض دون حقن تيار', 'Natural ground Self-Potential voltage without current injection'],
    ['T_on', 'مدة نبضة الحقن الموجبة أو السالبة (عادة 500–2000 ms)', 'Duration of positive or negative injection pulse (typically 500–2000 ms)'],
    ['Stacking', 'تكرار القياس وأخذ المتوسط لخفض الضوضاء بمقدار 1/√N', 'Repeating measurements and averaging to reduce random noise by 1/√N'],
    ['RMS / Abs Error', 'متوسط الخطأ النسبي أو المطلق بين المقاس والمحسوب (%)', 'Root-Mean-Square or Absolute misfit between observed and calculated data (%)'],
    ['Pseudosection', 'شبه المقطع: رسم المقاومة الظاهرية قبل العكس الرياضي', 'Pseudosection: apparent resistivity plotted prior to mathematical inversion'],
    ['Inversion (L1/L2)', 'العكس الرياضي لاستنتاج المقاومة الحقيقية (L1 حاد / L2 سلس)', 'Mathematical inversion solving true resistivity (L1 blocky vs. L2 smooth)'],
    ['DOI', 'مؤشر عمق التحري وحساسية النموذج المعكوس (Oldenburg & Li)', 'Depth of Investigation & sensitivity reliability index (Oldenburg & Li)'],
    ['Archie Law', 'قانون أرتشي لربط مقاومة الصخر بالمسامية والتشبع والملوحة', 'Archie Law relating rock resistivity to porosity, saturation, and salinity'],
    ['Equivalence', 'مبدأ التكافؤ: تعدد نماذج الطبقات الرقيقة المفسرة لنفس المنحنى', 'Equivalence: multiple thin-layer combinations producing identical curves'],
    ['Reciprocal QC', 'القياس المتبادل بتبديل (A,B) مع (M,N) لقياس الضوضاء الحقيقية', 'Reciprocal check swapping (A,B) and (M,N) to quantify real field noise'],
    ['Remote Electrode', 'قطب بعيد جداً (5 أمثال أطول مسافة A–M أو أكثر في Pole-Dipole. في Pole-Pole: 20 مثلًا لخطأ نحو 7.5%، و30 لنحو 5%)', 'Remote electrode (5 times the longest A–M distance or more for Pole-Dipole. Pole-Pole: 20 times for an error of about 7.5%, 30 times for about 5%)'],
    ['Anisotropy (λ)', 'التباين الاتجاهي للمقاومة نتيجة الشقوق الصخرية الموجهة', 'Directional resistivity variation caused by oriented rock fractures'],
    ['Nyquist Limit', 'معيار أخذ العينات المكاني: المسافة a ≤ عرض الهدف / 1.5', 'Spatial Nyquist sampling rule: spacing a ≤ target width / 1.5'],
    ['Kriging', 'خوارزمية استيفاء جيوإحصائية مثلى في Golden Software Surfer', 'Optimal geostatistical gridding algorithm in Golden Software Surfer'],
    ['Isosurface', 'سطح ثلاثي الأبعاد يعزل قيمة مقاومة محددة في RES3DINV/Surfer 3D', '3D contour shell isolating a threshold resistivity in RES3DINV/Surfer 3D'],
    ['Blanking (.bln)', 'قص وإخفاء المناطق غير المقاسة في زوايا مقطع Surfer', 'Masking unmeasured trapezoid corners in Golden Software Surfer'],
    ['FAULT_LATCHED', 'قفل عطل دائم لا يُمسح تلقائياً حتى بعد إعادة التشغيل', 'Persistent safety fault latch requiring deliberate manual PIN reset'],
    ['READ_ONLY MCU', 'وضع قراءة فقط للميكروكنترولر يمنع أي أمر تشغيل خرج أو ريليه', 'Read-only microcontroller mode blocking all HV/relay output commands']
  ];
  return `## ${T('قاموس المصطلحات والرموز الجيوفيزيائية والهندسية الشامل', 'Comprehensive Geophysical & Instrumentation Glossary')}
| ${T('الرمز / المصطلح', 'Symbol / Term')} | ${T('التعريف العلمي والتشغيلي', 'Scientific & Operational Definition')}
${TERMS.map(([k, a, e]) => `| **${k}** | ${T(a, e)}`).join('\n')}`;
};
