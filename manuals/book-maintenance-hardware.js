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
| 12 | نافذة الميكروكنترولر لا ترسل أوامر حقن | وضع الحماية الإلزامي \`READ_ONLY\` مفعّل | مقصود أمنياً: لا أوامر حقن قبل اعتماد مهندس السلامة الكهربائية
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
  return T(`## 1. سياسة الحماية: نافذة الميكروكنترولر للقراءة فقط (\`READ_ONLY\`)
تعرض نافذة الميكروكنترولر (\`openModal("mcu")\`) قنوات الاتصال التسع وتدعم قراءة الهوية (\`IDENT\`) وفحص النبض (\`PING\`) فقط. لا تُعتبر القناة متصلة فعلياً (\`isLive = true\`) إلا بعد استلام رد حقيقي (\`gotRx\`)، ويُرفض أي أمر يطلب حقناً أو تشغيل ريليه أو شحن.

## 2. دليل قنوات الاتصال التسع والمعايير الفنية
| القناة | البروتوكول / الواجهة | السرعة القياسية | الملاحظة الهندسية
| USB Serial | Web Serial (CH340 / CP2102 / FT232 / STM32 VCP / ESP32) | 115200 bps (8N1) | يعمل مباشرة في Chrome/Edge؛ يتوفر مولّد \`.bat\` مساعد للتعريفات على Windows
| RS232 | منفذ COM صناعي مباشر | 9600–115200 bps | للكابلات القصيرة (<15 م) داخل محطات القياس
| RS485 | تفاضلي نصف مزدوج (Modbus RTU / CRC-16) | 9600–115200 bps | مقاوم للتشويش حتى 1200 م مع مقاومة إنهاء 120 Ω
| CAN / CAN-FD | وضع الاستماع فقط (Listen-Only) | 250k / 500k bps | قراءة إطارات التشخيص دون إرسال أوامر تشغيل
| Fiber Optic | وصلة ألياف ضوئية تسلسلية | 115200 bps | العزل يعتمد على المحوّل والكابل ويجب قياسه؛ البرنامج لا يفحصه
| Bluetooth | Web Bluetooth BLE / SPP | — | قراءة لاسلكية قريبة المدى
| Wi-Fi | WebSocket / TCP محلي | LAN / AP | مراقبة لاسلكية على الشبكة المحلية
| Ethernet LAN | TCP/IP Telemetry | 100/1000 Mbps | للربط المختبري الثابت
| Remote Link | WebSocket مشفر (\`wss://\` فقط) | — | يُرسل رمز الوصول المؤقت من الذاكرة فقط عبر اتصال مشفر`,
`## 1. Strict \`READ_ONLY\` Safety Posture
The Microcontroller Center (\`openModal("mcu")\`) surveys all 9 communication channels and permits read-only \`IDENT\` and \`PING\` diagnostics only. A port is marked connected (\`isLive = true\`) only after genuine received bytes (\`gotRx\`), and every HV, relay, or charge command is blocked.

## 2. Reference Specification of All 9 Communication Channels
| Channel | Interface / Chipset | Standard Rate | Engineering Note
| USB Serial | Web Serial (CH340 / CP2102 / FT232 / STM32 / ESP32) | 115200 bps (8N1) | Native in Chrome/Edge + sanitized Windows \`.bat\` driver helper
| RS232 | Industrial COM port | 9600–115200 bps | Short links (<15 m)
| RS485 | Half-duplex differential (Modbus RTU / CRC-16) | 9600–115200 bps | Long noise-immune runs up to 1200 m with 120 Ω termination
| CAN / CAN-FD | Listen-Only diagnostic mode | 250k / 500k bps | Passive telemetry inspection only
| Fiber Optic | Optical serial link | 115200 bps | Isolation depends on the adapter and cable and must be measured; the program does not check it
| Bluetooth | Web Bluetooth BLE / SPP | — | Short-range wireless read-only link
| Wi-Fi | Local WebSocket / TCP | LAN / AP | Local wireless monitoring
| Ethernet LAN | TCP/IP Telemetry | 100/1000 Mbps | Fixed bench/station link
| Remote Link | Encrypted \`wss://\` only | — | Ephemeral in-memory token over TLS only`);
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
