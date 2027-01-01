// ================= VOLUME 4: UNIVERSITY LABS, FAULT ATLAS & LEARNING PATHS =================
// Bilingual (AR + EN) academic supplement for ERT OS 4000 covering:
//  - Worked University Case Studies & Practical Exam Problems (#1)
//  - Illustrated Anomaly & Field Fault Atlas with inline SVG plates (#4)
//  - Guided Learning Paths by Skill Level (#5)
// Strictly aligned with hardware safety limits (24V battery, ≤120V draft cap — NO 1200V commands)
// and explicit simulation provenance notice.
window.ERT_BOOKS = window.ERT_BOOKS || {};

// ---------- Suggestion #1: Worked Case Studies & University Labs ----------
window.ERT_BOOKS.universityLabsBook = function(ctx){
  const { T } = ctx;
  const base = T(`## 1. مجلد المشاريع والتجارب المحلولة للجامعات (Worked Case Studies & Labs)
يضم هذا المجلد **6 دراسات حالة تطبيقية كاملة** مع الحسابات الرقمية التفصيلية و**أسئلة امتحان عملي محلولة**، لتدريب طلاب الجيوفيزياء والهندسة الجيوتقنية.

### الدراسة 1: كشف كهف / فراغ هوائي تحت سطح الحجر الجيري
- **الهدف:** فراغ عرضه \`4 م\` عند عمق مركز \`6 م\` داخل حجر جيري (\`ρ = 400 Ω·m\`).
- **اختيار المصفوفة والخط:** **Dipole-Dipole** (أعلى دقة جانبية) أو **Full Matrix**، \`N = 32\` قطبًا، تباعد \`a = 2 م\` (يحقق شرط Nyquist: \`a ≤ عرض الهدف / 1.5 = 2.67 م\`). طول الخط: \`L = (32 - 1) × 2 = 62 م\`.
- **حساب المعامل الهندسي والجهد المتوقع (مثال \`n = 2\`):**
  \`K = π n (n+1)(n+2) a = π × 2 × 3 × 4 × 2 = 150.8 م\`
  عند حقن \`I = 40 mA\` و\`ρa ≈ 400 Ω·m\`: \`ΔV = ρa × I / K = 400 × 0.04 / 150.8 = 106.1 mV\`.
- **إعداد العكس الموصى به:** **L1 Robust (Blocky)** في \`RES2DINV\` أو \`PyGIMLi\` لإبراز الحواف الحادة للفراغ (\`> 1,500 Ω·m\`).

### الدراسة 2: استكشاف خزان مياه جوفية رملي
- **الهدف:** طبقة رملية مشبعة بالمياه (\`ρ = 25–45 Ω·m\`) أسفل طين سطحي ورمال جافة.
- **اختيار المصفوفة:** **Wenner-Alpha** أو **Wenner-Schlumberger** (أعلى نسبة إشارة لضوضاء SNR وحساسية ممتازة للطبقات الأفقية).
- **تطبيق قانون أرتشي (Archie):** لمسامية \`φ = 0.25\`، تشبع \`S_w = 1.0\`، \`a = 1\`، \`m = 2\`، \`n = 2\`، وماء \`ρ_w = 2 Ω·m\`:
  \`ρ_rock = a · φ^-m · S_w^-n · ρ_w = 1 × (0.25)^-2 × 1 × 2 = 32 Ω·m\`.
- **إعداد العكس:** **L2 Smooth (Occam)** مع \`zWeight = 0.3–0.5\` لإظهار الاستمرارية الأفقية للطبقات.

### الدراسة 3: مراقبة تسرب مياه زمنيًا (Time-Lapse 4D)
- **الإجراء:** خط أساس قبل الحقن/الاختبار، ثم تكرار بنفس الإحداثيات ونفس المصفوفة تمامًا.
- **المؤشر:** فرق النسبة المئوية \`Δρ% = (ρ_t − ρ_0) / ρ_0 × 100\`. عند ثبات النموذج يكون الفرق \`0%\`.

### الدراسة 4: مقاومة التربة لتصميم التأريض (ASTM G57 — Wenner 4-Pin)
- **الحساب:** عند تباعد \`a = 3 م\` ومقاومة مقاسة \`R = 4.2 Ω\`:
  \`ρ = 2 π a R = 2 × π × 3 × 4.2 = 79.17 Ω·m\`.
- **تنبيه:** لا يُقرّر مطابقة شبكة التأريض من قراءة المحاكاة وحدها، بل يجب إجراء قياس حقلي معتمد وفق \`ASTM G57 / IEEE 81\`.

### الدراسة 5: كشف جدار أثري مدفون قليل العمق
- **الخط:** \`a = 0.5 م\` أو \`1.0 م\` بمصفوفة **Dipole-Dipole** أو **Square**، مع **L1 Robust** ومقارنة موقع الخط بصور **Google Earth Pro Historical Imagery**.

### الدراسة 6: مسح مربع ثلاثي الأبعاد (3D Square Survey)
- **التصميم:** 5 إلى 9 خطوط متوازية بمسافة بينية \`dy ≤ 1.5 × a\` لإنتاج ملف \`03_RES3DINV_*.dat\` و\`04_Surfer_*.dat\` لاستخراج مجسمات **Isosurfaces** ثلاثية الأبعاد.

@@PAGEBREAK@@
## 2. أسئلة امتحان عملي محلولة للجامعات
| السؤال | الحل النموذجي المختصر |
| **س1:** احسب \`K\` لمصفوفة \`Wenner-Alpha\` بتباعد \`a = 5 م\` و\`ρa\` إذا كان \`ΔV = 50 mV\` و\`I = 25 mA\`. | \`K = 2πa = 31.42 م\` ← \`ρa = K · (0.05 / 0.025) = 62.83 Ω·m\`. |
| **س2:** إذا كان \`R_A = 1200 Ω\` و\`R_B = 800 Ω\` والجهد المطبّق \`60 V\`، كم شدة التيار المتاحة؟ | \`I = 60 / (1200 + 800) = 0.03 A = 30 mA\`. |
| **س3:** قراءة أمامية \`R_fwd = 10.0 Ω\` ومتبادلة \`R_rec = 10.4 Ω\`. هل تُقبل؟ | خطأ التبادل \`= |10−10.4|/10.2 × 100 = 3.92%\` (مقبولة \`< 5%\`). |
| **س4:** لماذا يُفضّل عكس \`L1\` للفراغات و\`L2\` للمياه الجوفية؟ | \`L1\` يحافظ على الحدود الحادة للكهوف، بينما \`L2\` يعكس التدرجات الناعمة للطبقات المائية. |
| **س5:** كم تكرارًا (\`Stacking\`) يلزم لخفض الضوضاء العشوائية إلى الربع؟ | لأن \`σ ∝ 1/√N\` نحتاج \`N = 16\` تكرارًا (\`√16 = 4\`). |`,

`## 1. Worked University Case Studies & Practical Labs
This volume provides **6 complete worked case studies** with numerical derivations and **solved university exam problems** for geophysics and geotechnical engineering courses.

### Case 1: Limestone Cave / Air-Filled Void Detection
- **Target:** \`4 m\` wide void at \`6 m\` center depth in limestone (\`ρ = 400 Ω·m\`).
- **Array & Spread:** **Dipole-Dipole** (or **Full Matrix**), \`N = 32\`, \`a = 2 m\` (satisfies Nyquist: \`a ≤ 4/1.5 = 2.67 m\`), total length \`L = 62 m\`.
- **Sample Calculation (\`n = 2\`):** \`K = π·2·3·4·2 = 150.8 m\`; at \`I = 40 mA\`, \`ΔV = 400 × 0.04 / 150.8 = 106.1 mV\`.
- **Inversion Choice:** **L1 Robust (Blocky)** in \`RES2DINV\` or \`PyGIMLi\` to preserve sharp void walls (\`>1,500 Ω·m\`).

### Case 2: Saturated Sand Aquifer Exploration
- **Array:** **Wenner-Alpha** or **Wenner-Schlumberger** (highest SNR & strong horizontal-layer sensitivity).
- **Archie's Law Check (\`φ=0.25, S_w=1, a=1, m=2, n=2, ρ_w=2 Ω·m\`):** \`ρ_rock = 1 × 0.25^-2 × 1 × 2 = 32 Ω·m\`.
- **Inversion Choice:** **L2 Smooth (Occam)** with \`zWeight = 0.3–0.5\`.

### Case 3: Time-Lapse Seepage Monitoring (4D)
- Repeat identical coordinates & array geometry; compute \`Δρ% = (ρ_t − ρ_0)/ρ_0 × 100\` (\`0%\` if unchanged).

### Case 4: Earthing Soil Resistivity (\`ASTM G57\`, Wenner 4-Pin)
- At \`a = 3 m\`, \`R = 4.2 Ω\`: \`ρ = 2πaR = 79.17 Ω·m\`. Compliance certification requires physical field testing per \`ASTM G57 / IEEE 81\`.

### Case 5: Shallow Buried Archaeological Wall
- Fine spacing \`a = 0.5–1.0 m\` with **Dipole-Dipole** / **Square** + **L1 Robust** + **Google Earth Pro Historical Imagery**.

### Case 6: 3D Square Volumetric Survey
- 5–9 parallel lines spaced \`dy ≤ 1.5 × a\` exporting \`03_RES3DINV_*.dat\` and \`04_Surfer_*.dat\` for **Isosurface** extraction.

@@PAGEBREAK@@
## 2. Solved University Practical Exam Problems
| Problem | Model Solution |
| **Q1:** Find \`K\` for Wenner-Alpha (\`a=5 m\`) and \`ρa\` if \`ΔV=50 mV\`, \`I=25 mA\`. | \`K = 2πa = 31.42 m\` → \`ρa = 62.83 Ω·m\`. |
| **Q2:** Given \`R_A=1200 Ω\`, \`R_B=800 Ω\`, \`V=60 V\`, find \`I\`. | \`I = 60 / 2000 = 30 mA\`. |
| **Q3:** \`R_fwd=10.0 Ω\`, \`R_rec=10.4 Ω\`. Acceptable? | Reciprocal error \`= 3.92%\` (acceptable \`< 5%\`). |
| **Q4:** Why \`L1\` for voids and \`L2\` for aquifers? | \`L1\` preserves sharp boundaries; \`L2\` models smooth gradual strata. |
| **Q5:** Stacks required to cut random noise by 4×? | \`N = 16\` (\`1/√16 = 1/4\`). |`);
  const QZ = [
    ['ما هو المعامل الهندسي K لمصفوفة Wenner-Alpha بتباعد a؟', 'What is the geometric factor K for Wenner-Alpha with spacing a?', ['πa', '2πa', '4πa', 'πa/2'], 1, 'K = 2πa'],
    ['أي عكس رياضي يُفضّل لكشف الكهوف والفراغات الحادة؟', 'Which inversion constraint is preferred for sharp caves/voids?', ['L2 Smooth', 'L1 Robust (Blocky)', 'IDW', 'Linear'], 1, 'L1 preserves sharp resistivity boundaries.'],
    ['كم مرة يجب تكرار القياس (Stacking) لخفض الضوضاء العشوائية للنصف؟', 'How many stacks cut random noise in half?', ['2', '4', '8', '16'], 1, 'σ ∝ 1/√N → √4 = 2.'],
    ['ما هو الحد المقبول عادةً لخطأ المعاملة بالمثل Reciprocal %؟', 'What reciprocal error threshold is normally acceptable?', ['< 5%', '< 25%', '< 50%', '< 80%'], 0, '< 2% excellent, < 5% acceptable.'],
    ['أي مصفوفة تعطي أعلى نسبة إشارة إلى ضوضاء (SNR) للطبقات الأفقية؟', 'Which array offers the highest SNR for flat strata?', ['Dipole-Dipole', 'Wenner-Alpha', 'Pole-Dipole', 'Cross-hole'], 1, 'Wenner-Alpha has the slowest signal decay.'],
    ['ما هي مقاومة الإنهاء القياسية على طرفي خط RS-485؟', 'Standard end termination resistor on RS-485?', ['50 Ω', '75 Ω', '120 Ω', '1000 Ω'], 2, '120 Ω at both ends of the bus.'],
    ['ما هو زمن دورة شبكة الكهرباء 50Hz لتقليل التشويش المنتظم؟', 'Period of a 50 Hz mains cycle for noise rejection?', ['10 ms', '16.7 ms', '20 ms', '50 ms'], 2, '1 / 50 Hz = 20 ms.'],
    ['في وضع Pole-Pole كم يجب أن يكون بُعد القطب البعيد تقريبًا؟', 'Recommended remote electrode distance in Pole-Pole?', ['2×', '5×', '20–30×', '1×'], 2, '20× ≈ 7.5% error; 30× ≈ 5% error.'],
    ['متى تُعتبر قناة الاتصال متصلة فعليًا في نافذة الاتصالات؟', 'When is a comms channel marked truly live?', ['At port open', 'After genuine RX bytes', 'After timeout', 'Always'], 1, 'Only after real received bytes (gotRx).'],
    ['هل يُمسح قفل العطل FAULT_LATCHED تلقائيًا بعد إعادة التشغيل؟', 'Does FAULT_LATCHED auto-clear after reboot?', ['Yes', 'No — manual PIN reset required', 'After 5 min', 'In simulation'], 1, 'Never auto-cleared; requires manual 3-step PIN reset.']
  ];
  window._ertQuizGrade = () => {
    let ok = 0;
    QZ.forEach((q, i) => {
      const sel = document.querySelector(`input[name="ertq_${i}"]:checked`);
      const fb = document.getElementById(`ertqf_${i}`);
      if(!fb) return;
      if(!sel){ fb.textContent = '—'; fb.style.color = '#94a3b8'; return; }
      if(+sel.value === q[3]){ ok++; fb.textContent = '✅ ' + q[4]; fb.style.color = '#4ade80'; }
      else { fb.textContent = '❌ ' + q[4]; fb.style.color = '#f87171'; }
    });
    const out = document.getElementById('ertQuizScore');
    if(out){ out.textContent = `${T('النتيجة:', 'Score:')} ${ok} / ${QZ.length} (${Math.round(ok / QZ.length * 100)}%)`; out.style.color = ok >= 8 ? '#4ade80' : ok >= 5 ? '#fde047' : '#f87171'; }
  };
  const qHtml = QZ.map((q, i) => `<div style="margin:6px 0;padding:8px;border:1px solid rgba(56,189,248,.3);border-radius:8px;background:#050b18"><b>${i+1}. ${T(q[0], q[1])}</b><div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:5px">${q[2].map((o, j) => `<label style="cursor:pointer;font-size:12px"><input type="radio" name="ertq_${i}" value="${j}"> ${o}</label>`).join('')}</div><div id="ertqf_${i}" style="font-size:11.5px;margin-top:4px;font-weight:700"></div></div>`).join('');
  return base + `\n\n## ${T('3. الاختبار التفاعلي الذاتي (10 أسئلة اختيار من متعدد)', '3. Interactive Self-Assessment Quiz (10 MCQs)')}\n@<div id="ertQuizWrap">${qHtml}<div style="display:flex;align-items:center;gap:12px;margin-top:10px"><button type="button" class="btn btn-gold" onclick="window._ertQuizGrade()">${T('✅ تصحيح الاختبار وإظهار النتيجة', '✅ Grade Quiz')}</button><b id="ertQuizScore" class="mono" style="font-size:14px"></b></div></div>`;
};

// ---------- Suggestion #4: Illustrated Anomaly & Field Fault Atlas ----------
window.ERT_BOOKS.fieldFaultAtlasBook = function(ctx){
  const { T } = ctx;
  const svgCard = (title, desc, healthyPath, faultPath, note) =>
    `@<div style="margin:10px 0;padding:10px;border:1px solid rgba(56,189,248,.4);border-radius:10px;background:#050b18">` +
    `<div style="font-weight:900;color:#fde047;margin-bottom:4px">${title}</div>` +
    `<svg class="lib-svg ert-plate-svg" data-raw="1" viewBox="0 0 600 130" style="width:100%;height:auto;background:#020612;border-radius:8px;border:1px solid rgba(148,163,184,.25)">` +
    `<line x1="25" y1="108" x2="575" y2="108" stroke="#334155" stroke-width="1"/>` +
    `<line x1="25" y1="20" x2="25" y2="108" stroke="#334155" stroke-width="1"/>` +
    `<path d="${healthyPath}" fill="none" stroke="#4ade80" stroke-width="2.6" stroke-dasharray="6,4"/>` +
    `<path d="${faultPath}" fill="none" stroke="#f87171" stroke-width="2.8"/>` +
    `<text x="35" y="16" fill="#4ade80" font-size="11" font-weight="bold">● Normal</text>` +
    `<text x="105" y="16" fill="#f87171" font-size="11" font-weight="bold">● Fault / Artifact</text>` +
    `<text x="565" y="123" text-anchor="end" fill="#94a3b8" font-size="10">${note}</text>` +
    `</svg><div style="font-size:12px;color:#cbd5e1;margin-top:6px">${desc}</div></div>`;

  const p1 = svgCard(
    T('1. ارتفاع مقاومة تلامس وتد (High Contact Resistance Rc)', '1. High Contact Resistance (Rc) Spike'),
    T('تظهر قفزات حادة متكررة على شكل حرف V/A متمركزة أسفل نفس الوتد المتضرر. الحل: اغرس الوتد أعمق، أضف ماءً مالحًا، أو ثبّت وتدًا إضافيًا متوازيًا.', 'Sharp diagonal/V-shaped spikes anchored beneath one dry/loose stake. Fix: drive deeper, add brine, or parallel a second stake.'),
    'M30,72 Q180,68 300,66 T570,64',
    'M30,72 L220,68 L265,24 L300,66 L335,26 L380,66 L570,64',
    'Diagonal "pant-leg" artifact'
  );
  const p2 = svgCard(
    T('2. تشويش شبكة الكهرباء (50Hz / 60Hz Mains Noise)', '2. Power-Line Mains Interference (50/60 Hz)'),
    T('ذبذبة عشوائية عالية السعة عبر جميع المستويات العميقة. الحل: اختر زمن حقن عددًا صحيحًا من الدورات (20ms لـ 50Hz)، وارفع التكرار (Stacking).', 'Oscillatory high-variance jitter across deep levels. Fix: use integer mains-cycle integration (20 ms for 50 Hz) and increase stacking.'),
    'M30,70 Q180,64 300,66 T570,65',
    'M30,70 L65,50 L100,88 L140,42 L180,92 L225,38 L270,94 L315,44 L360,90 L405,40 L450,86 L495,48 L540,82 L570,60',
    'High stacking STD%'
  );
  const p3 = svgCard(
    T('3. أنبوب معدني أو كابل مدفون (Metallic Utility Artifact)', '3. Buried Metallic Pipe / Cable Artifact'),
    T('هبوط مقاومة حاد جداً وموضعي (\`< 10 Ω·m\`) مصحوب أحيانًا بقفزات عكسية على الجوانب. الحل: تحقّق من خرائط المرافق قبل الحفر.', 'Extreme localized low-resistivity trough (\`< 10 Ω·m\`) often flanked by overshoot wings. Fix: cross-check utility maps before digging.'),
    'M30,62 Q180,60 300,60 T570,60',
    'M30,62 L240,60 L268,42 L298,102 L328,42 L355,60 L570,60',
    'Conductive anomaly'
  );
  const p4 = svgCard(
    T('4. تبديل قطبية M/N (Swapped Polarity → Negative ρa)', '4. Swapped M/N Polarity (Negative ρa)'),
    T('ينقلب فرق الجهد إلى سالب فتظهر مقاومة ظاهرية سالبة مستحيلة فيزيائيًا. الحل: راجع توصيل الأسلاك وافحص المعاملة بالمثل (Reciprocal QC).', 'Measured ΔV flips sign producing unphysical negative apparent resistivity. Fix: check M/N leads and run Reciprocal QC.'),
    'M30,66 Q180,64 300,62 T570,64',
    'M30,66 L190,64 L210,104 L360,104 L380,62 L570,64',
    'ρa < 0 check'
  );

  return T(`## أطلس أعطال الميدان والشذوذ المصوّر (Illustrated Fault Atlas)
يساعدك هذا الأطلس المصوّر على **التفريق فورًا بين الشذوذ الجيولوجي الحقيقي وأخطاء القياس الميدانية** قبل تشغيل العكس الرياضي:`,
`## Illustrated Field Fault & Anomaly Atlas
Use these visual reference curves to **immediately distinguish true subsurface anomalies from field acquisition faults** before running inversion:`) + '\n\n' + [p1, p2, p3, p4].join('\n\n') +
    T(`\n\n### ملخص سريع لأخطاء إضافية
- **قصر كابل أو رطوبة بالموصل:** هبوط عام ومفاجئ للمقاومة على كل القنوات المرتبطة بنفس الموصل — جفّف الموصلات وافحص العزل.
- **قرب القطب البعيد (Pole-Dipole / Pole-Pole):** انحراف منهجي في القيم العميقة. القاعدة: أبعد القطب البعيد \`≥ 5×\` أطول مسافة \`A–M\` في \`Pole-Dipole\` و\`20–30×\` في \`Pole-Pole\`.`,
      `\n\n### Quick Notes on Additional Field Faults
- **Shorted / Wet Connector:** Sudden drop across all channels sharing that connector — dry connectors and test insulation.
- **Remote Electrode Too Close:** Systematic distortion at depth — keep remote stake \`≥ 5×\` max \`A–M\` for \`Pole-Dipole\` and \`20–30×\` for \`Pole-Pole\`.`);
};

// ---------- Suggestion #5: Guided Learning Paths Roadmap ----------
window.ERT_BOOKS.learningPathsBook = function(ctx){
  const { T } = ctx;
  return T(`## خرائط القراءة الموصى بها حسب المستوى (Learning Paths)
اختر المسار المناسب لدورك للوصول لأفضل فهم عملي وعلمي بأسرع وقت:

### المسار 1: مشغّل ميداني (مبتدئ — 3 ساعات)
| الخطوة | الكتاب الموصى به | الهدف العملي |
| 1 | كتاب التشغيل المصوّر (\`operation\`) | إتقان الشريط العلوي، شريط التشغيل والتايمر، وشاشة المنحنيات |
| 2 | دليل الاتصالات (\`comms\`) | توصيل USB/GPS وفحص \`PING/IDENT\` دون أخطاء |
| 3 | أطلس الأعطال الميدانية (\`fault_atlas\`) | كشف أخطاء الأوتاد والكابلات والتشويش في الميدان |
| 4 | الحاسبات الهندسية التفاعلية (\`calc_lab\`) | حساب \`Rc\` و\`I\` و\`K\` قبل التشغيل |

### المسار 2: مهندس استكشاف وتفسير (متوسط — 6 ساعات)
| الخطوة | الكتاب الموصى به | الهدف العملي |
| 1 | طرق القياس والمصفوفات (\`arrays\`) | اختيار أنسب مصفوفة لكل هدف وجيولوجيا |
| 2 | كتالوجات \`Surfer\` و\`RES2DINV\` و\`RES3DINV\` | تحويل ملفات التصدير إلى مقاطع ومجسمات معكوسة \`L1/L2\` |
| 3 | كتالوج \`QGIS\` و\`Google Earth Pro\` | دمج الخطوط مع الصور التاريخية و\`DEM\` و\`UTM\` |
| 4 | دراسات الحالة المحلولة (\`uni_labs\`) | التدريب على 6 سيناريوهات حقيقية كاملة |

### المسار 3: باحث وطالب جامعة (متقدم — 10 ساعات)
| الخطوة | الكتاب الموصى به | الهدف العملي |
| 1 | القوانين والحسابات (\`laws\`) والموسوعة الأكاديمية | اشتقاقات \`K\`، \`Edwards (1977)\`، \`Fréchet\`، و\`IP\` |
| 2 | كتالوج \`PyGIMLi / BERT\` و\`ResIPy\` | العكس الرياضي المفتوح المصدر وإنتاج رسومات \`600 DPI\` |
| 3 | كتالوج \`SimPEG\` و\`E4D\` ومعمل البيانات | العكس متعدد الفيزياء والمراقبة الزمنية \`4D\` |
| 4 | كتيب المراجع المحكّمة (\`references\`) | توثيق الأبحاث والرسائل العلمية بالمصادر الأصلية |`,

`## Guided Library Learning Paths by Skill Level
Choose the track that matches your role for structured mastery:

### Track 1: Field Operator (Beginner — 3 hrs)
1. **Illustrated Operations Manual (\`operation\`):** Master header bar, run bar, timer, and curves screen.
2. **Communications Manual (\`comms\`):** USB/GPS setup, \`PING/IDENT\`, and \`READ_ONLY\` safety.
3. **Field Fault Atlas (\`fault_atlas\`):** Spot high \`Rc\`, noise, and polarity errors immediately.
4. **Interactive Calculators (\`calc_lab\`):** Verify \`Rc\`, \`I\`, and \`K\` before acquisition.

### Track 2: Exploration Engineer (Intermediate — 6 hrs)
1. **Measurement Methods & Arrays (\`arrays\`):** Match the right array to each subsurface target.
2. **Surfer / RES2DINV / RES3DINV Catalogs:** Produce \`L1/L2\` inverted 2D/3D sections & voxels.
3. **QGIS & Google Earth Pro Catalog:** Combine survey lines with historical imagery, DEMs, and UTM.
4. **Worked University Case Studies (\`uni_labs\`):** Walk through 6 complete field scenarios.

### Track 3: University Researcher (Advanced — 10 hrs)
1. **Laws & Academic Arrays:** Full \`K\`, Edwards (1977), Fréchet sensitivity, and IP derivations.
2. **PyGIMLi / BERT & ResIPy Catalog:** Open-source FEM inversion & 600 DPI publication plots.
3. **SimPEG / E4D & Data Lab:** Multi-physics joint inversion & 4D time-lapse workflows.
4. **Peer-Reviewed References (\`references\`):** Academic citations and international standards.`);
};
