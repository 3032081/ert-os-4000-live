// ================= VOLUME 2: ACADEMIC ERT ARRAYS, MATHEMATICAL PHYSICS, INTERPRETATION & FIELD ENGINEERING =================
// Graduate-level bilingual (AR + EN) academic reference for ERT PRO AI 4000 (NORTH NAVIGER P).
window.ERT_BOOKS = window.ERT_BOOKS || {};

window.ERT_BOOKS.arraysAcademic = function(ctx){
  const { T, isAr, S, spM, f, withRoles, arrayQuads, arrTerms, medianOf, ARR, OFF, nameOf, depthTable, sensMap, sensLegend, guideBlock, sigTable, sigLive, stakeTable, pickTable, pickNoise, fwdTable, invTable, findTable, invFig, ipTable, ipSignal, qcTable, qcInv, usgsTable } = ctx;
  const ar = isAr();
  const N = S.count, a = spM(), I = 0.03, rho = 100;

  // Academic enrichment per array (rigorous physics, SNR scaling, resolution lobes, field rules)
  const ACAD = {
    full_matrix: [
      'يجمع مصفوفات Wenner-Alpha وDipole-Dipole وWenner-Schlumberger وMulti-Gradient في مصفوفة قياس واحدة مع إزالة أي رباعية مكررة (A,B,M,N). رياضياً يرفع هذا الدمج رتبة مصفوفة ياكوبيان الحساسية (Jacobian Sensitivity Matrix J) مما يقلل غموض الحل العكسي (Non-uniqueness) في كل من الاتجاهين الأفقي والرأسي معاً.',
      'Combines Wenner-Alpha, Dipole-Dipole, Wenner-Schlumberger, and Multi-Gradient into a deduplicated quad sequence. Mathematically, this increases the singular-value rank of the Jacobian sensitivity matrix J, reducing inversion non-uniqueness in both lateral and vertical directions simultaneously.'
    ],
    wenner: [
      'أربعة أقطاب متساوية التباعد (AM = MN = NB = na). باشتقاق دالة الجهد في نصف فضاء متجانس: ΔV = (Iρ/2π)[1/na − 1/2na − 1/2na + 1/na] = Iρ/(2πna) ← ومنها K = 2πna. تتميز دالة حساسية فريشيه (Fréchet Sensitivity) لفينر ألفا بخطوط تساوي حساسية أفقية تقريباً أسفل المركز، ما يمنحها أعلى حساسية للطبقات الأفقية وأضعف تدهور في نسبة الإشارة للضوضاء (SNR ∝ 1/n فقط).',
      'Four equally spaced collinear electrodes (AM = MN = NB = na). From half-space potential superposition: ΔV = (Iρ/2π)[1/na − 1/2na − 1/2na + 1/na] = Iρ/(2πna), giving K = 2πna. Its Fréchet sensitivity contours are predominantly horizontal beneath the midpoint, delivering superior vertical resolution of flat strata and the slowest signal decay (SNR ∝ 1/n).'
    ],
    wenner_beta: [
      'تمثل الحالة الخاصة من Dipole-Dipole عند معامل فصل n = 1 مع تكبير المسافة الأساسية (BA = AM = MN = na). بالتعويض في قانون التراكب: 1/rAM − 1/rBM − 1/rAN + 1/rBN = 1/na − 1/2na − 1/2na + 1/3na = 1/(3na) ← ومنها K = 6πna. تزداد حساسية المصفوفة للتغيرات الجانبية الحادة مع انخفاض الإشارة إلى ثلث Wenner-Alpha والعمق الوسيط إلى 0.416na.',
      'Special case of Dipole-Dipole with separation index n = 1 and expanding dipole length (BA = AM = MN = na). Substituting into the superposition law yields 1/na − 1/2na − 1/2na + 1/3na = 1/(3na), so K = 6πna. Sensitivity lobes tilt steeply, boosting lateral contrast at one-third the signal amplitude of Wenner-Alpha and a median depth of 0.416 na.'
    ],
    wenner_gamma: [
      'تتناوب فيها أقطاب التيار والجهد (A–M–B–N بمسافات متساوية na). بالتعويض: 1/na − 1/na − 1/3na + 1/na = 2/(3na) ← ومنها K = 3πna. تحقق عمق تحرٍّ وسيطاً (0.594na) أكبر بـ 14.4% من Wenner-Alpha بنفس طول الانتشار. علاوة على ذلك يربط قانون التطابق الجبري بين المصفوفات الثلاث: ΔV_α = ΔV_β + ΔV_γ، وهو فحص جبري شهير لجودة القياس الحقلي (Carpenter & Habberjam 1956).',
      'Interleaved current and potential electrodes (A–M–B–N, equal spacing na). Superposition gives 1/na − 1/na − 1/3na + 1/na = 2/(3na), hence K = 3πna. Its median depth (0.594 na) exceeds Wenner-Alpha by 14.4% for the same spread. Moreover, the classic algebraic identity ΔV_α = ΔV_β + ΔV_γ provides an independent field-quality consistency check (Carpenter & Habberjam 1956).'
    ],
    schlum: [
      'يظل ثنائي الجهد M–N قصيراً في المركز (a) بينما يتباعد قطبا التيار A–B بمسافة na على الجانبين (إجمالي الطول (2n+1)a). ينتج المعامل الهندسي الدقيق K = π·n(n+1)·a. تتناقص الإشارة تقريباً مع 1/n² (أقوى بكثير من Dipole-Dipole)، وتحقق دالة حساسيتها توازناً ممتازاً بين الطبقات الأفقية والحدود الجانبية؛ لذا تُعد المعيار العالمي الأول للسبر الرأسي VES والمسح الهيدروجيولوجي.',
      'The inner potential dipole M–N remains fixed at spacing a while current electrodes A and B expand outward by na on each side (total spread (2n+1)a), giving K = π·n(n+1)·a. Signal decays roughly as 1/n² (much stronger than Dipole-Dipole), and its balanced Fréchet sensitivity resolves both flat aquifers and moderate lateral structures, making it the global standard for VES and hydrogeology.'
    ],
    dipole: [
      'ثنائي تيار (B–A) طوله a منفصل عن ثنائي جهد (M–N) طوله a بمسافة na. يعطي التراكب الدقيق K = π·n(n+1)(n+2)·a. تتمركز فصوص الحساسية بشكل شبه رأسي أسفل الزوجين، وتضعف تحت منتصف الفجوة عندما يكبر n، ما يمنحها أعلى دقة أفقية بين جميع المصفوفات الخطية لرصد الجدران والكهوف والعروق الرأسية. لكن الجهد المقاس يتضاءل مع مكعب المستوى (ΔV ∝ 1/n³)، لذا ينهار SNR سريعاً فوق n = 6..8 ما لم يُرفع التكديس وتُخفّض مقاومة التلامس.',
      'A current dipole (B–A) of length a separated by na from a potential dipole (M–N) of length a yields K = π·n(n+1)(n+2)·a. Sensitivity lobes stand nearly vertical beneath the dipoles, giving the highest lateral resolution of any collinear array for walls, cavities, and vertical veins. However, ΔV decays as 1/n³, causing rapid SNR drop beyond n = 6..8 without high stacking and low contact resistance.'
    ],
    gradient: [
      'يثبّت قطبي التيار A–B على امتداد واسع s·a ويقيس الجهد عبر أزواج M–N متعددة تتحرك داخل المسافة بينهما. يُحسب المعامل الهندسي والعمق الوسيط بدقة لكل موقع لـ M–N عبر الصيغة العامة لأن العمق يتغير مع موضع الزوج (أعمق في المنتصف وأضحَل قرب A وB). مثالية للأجهزة متعددة القنوات لإنتاج كثافة بيانات فائقة بسرعة عالية مع نسبة إشارة/ضوضاء متفوقة على Dipole-Dipole.',
      'Fixes current electrodes A–B across a wide span s·a while recording multiple M–N potential dipoles moving between them. Both K and median depth are evaluated individually for every quad because sensitivity depth peaks at the center and shallows near A and B. Ideal for multi-channel instruments delivering rapid, high-density coverage with superior SNR over Dipole-Dipole.'
    ],
    pole_dipole: [
      'تُبعد القطب الثاني للتيار B إلى مسافة كبيرة جداً (r_BM, r_BN ≫ na) فتؤول حدوده إلى الصفر ويبقى K = 2π·n(n+1)·a. لأن التركيب غير متماثل هندسياً، تسبب القراءة الأمامية وحدها انحرافاً ظاهرياً في ميل الشذوذات؛ ولذلك يجمع البرنامج تلقائياً القياس الأمامي (PDF: A–M–N) مع العكسي (PDR: M–N–A) لإلغاء عدم التماثل بالكامل. خطأ المسافة المحدودة للقطب البعيد يتناسب مع مربع النسبة (r_AM / r_BM)²، لذا يُبعد B مسافة ≥ 5 × أطول مسافة A–M في المسح، ويفضل عموديًا على الخط (Loke 2001، القسم 2.5.8).',
      'Places current electrode B at effective remote distance (r_BM, r_BN ≫ na) so its potential terms vanish, leaving K = 2π·n(n+1)·a. Because single-sided pole-dipole is asymmetric and skews dipping anomalies, this software automatically pairs Forward (PDF: A–M–N) and Reverse (PDR: M–N–A) sweeps to cancel geometric bias. The finite remote-electrode error scales with the square of the ratio, (r_AM / r_BM)², so B goes to ≥ 5× the longest A–M distance of the survey, best at right angles to the line (Loke 2001, section 2.5.8).'
    ],
    pole_pole: [
      'أبسط المصفوفات هندسياً: قطب تيار واحد A وقطب جهد واحد M على الخط بمسافة r_AM = na، بينما يوضع B وN بعيدين جداً في جهتين متعاكستين، فيصبح K = 2π·na والعمق الوسيط z_e = 0.867·na (الأكبر على الإطلاق لنفس طول الخط!). يثبت التحليل الرياضي أن خطأ البعد المحدود هو ε ≈ r_AM/r_BM + r_AM/r_AN − r_AM/r_BN، أي نحو 7.5% لأطول قراءة إذا كان B وN في جهتين متعاكستين على 20·a_max، ونحو 5% على 30·a_max. ويزول هذا الخطأ إذا حُسب K من الموقعين الفعليين للقطبين B وN.',
      'Geometrically simplest array: one current electrode A and one potential electrode M on the line separated by r_AM = na, with remote B and N placed far away in opposite directions, yielding K = 2π·na and the greatest median depth of any collinear array (z_e = 0.867·na). Finite-distance error scales as ε ≈ r_AM/r_BM + r_AM/r_AN − r_AM/r_BN, that is about 7.5% for the longest reading with B and N on opposite sides at 20·a_max, and about 5% at 30·a_max. The error disappears when K is worked out from the real positions of B and N.'
    ],
    reciprocal: [
      'تعتمد على نظرية التبادل لهلمهولتز (Helmholtz Reciprocity Theorem): في أي وسط خطي أومي مهما كان تعقيده ثلاثي الأبعاد، فإن المقاومة الانتقالية المقاسة بتبديل زوجي التيار والجهد متطابقة تماماً R(AB;MN) ≡ R(MN;AB) ولهما نفس دالة الحساسية ونفس العمق الوسيط. بالتالي فإن الفرق المئوي e_rec = 200·|R_N − R_R|/(R_N + R_R) يقيس التشويش العشوائي وفرق التلامس بين الزوجين، ومنه تُبنى أوزان الخطأ للمعالجة العكسية. ولا يكشف وتدًا في غير مكانه ولا خطأ المعامل K (انظر «جودة القراءة»).',
      'Grounded in Helmholtz Reciprocity: in any linear ohmic 3D heterogeneous earth, swapping current and potential electrode pairs yields identical transfer resistance R(AB;MN) ≡ R(MN;AB) and identical sensitivity depth. Thus the reciprocal discrepancy e_rec = 200·|R_N − R_R|/(R_N + R_R) measures random noise and the difference in contact between the two pairs, and gives data weights for the inversion. It does not show a stake out of its place or a wrong K (see "Quality of a reading").'
    ]
  };

  // What the calculated map of each array shows; tests/sensitivity.py checks these statements
  const SEE = {
    full_matrix:['لا خريطة واحدة لها: كل قراءة تأخذ خريطة مصفوفتها، ومجموعها يغطي ما تضعف فيه كل مصفوفة وحدها.', 'It has no single map: each reading has the map of its own array, and together they cover what each array alone sees weakly.'],
    wenner:['الخريطة عند n = 1. تحت الوسط تتغير الحساسية مع العمق أكثر من تغيرها على امتداد الخط، لذلك تناسب الطبقات الأفقية. قرب السطح توجد منطقة سالبة بين A وM وأخرى بين N وB.', 'Map at n = 1. Under the middle the sensitivity changes more with depth than along the line, which suits flat layers. Near the surface there is a negative zone between A and M and another between N and B.'],
    wenner_beta:['الخريطة عند n = 1. أقوى تأثير قرب السطح بين قطبي كل زوج، وبين الزوجين منطقة سالبة سطحية.', 'Map at n = 1. The strongest effect is near the surface between the two electrodes of each pair, with a shallow negative zone between the pairs.'],
    wenner_gamma:['الخريطة عند n = 1. في الأعماق الأكبر تكون الحساسية تحت القطبين الطرفيين A وN أكبر منها تحت الوسط.', 'Map at n = 1. At larger depths the sensitivity is greater under the outer electrodes A and N than under the middle.'],
    schlum:['الخريطة عند n = 4. أقوى تأثير موجب تحت زوج الجهد M–N، وعلى جانبيه منطقتان سالبتان قرب السطح.', 'Map at n = 4. The strongest positive effect is under the voltage pair M–N, with a shallow negative zone on each side of it.'],
    dipole:['الخريطة عند n = 4. التأثير الموجب مركز تحت الزوجين، والمنطقة بينهما سالبة قرب السطح. لذلك تتأثر بالحدود الرأسية أكثر من الطبقات الأفقية.', 'Map at n = 4. The positive effect is concentrated under the two pairs, and the zone between them is negative near the surface. It therefore reacts to vertical boundaries more than to flat layers.'],
    gradient:['الخريطة لزوج جهد قريب من A (عند 2a و3a، والطول 11a). التأثير كله تقريبًا قرب A وM وN وضحل. عندما يكون الزوج في الوسط تصبح القراءة Wenner-Schlumberger.', 'Map for a voltage pair near A (at 2a and 3a, length 11a). Almost all of the effect is near A, M and N, and shallow. With the pair in the middle the reading becomes a Wenner-Schlumberger.'],
    pole_dipole:['الخريطة عند n = 4 للقياس الأمامي. أقوى تأثير تحت زوج الجهد، والمنطقة بين A وM سالبة قرب السطح. الخريطة غير متماثلة، ولذلك يقاس الخط في الاتجاهين.', 'Map at n = 4 for the forward reading. The strongest effect is under the voltage pair, and the zone between A and M is negative near the surface. The map is not symmetrical, which is why the line is measured both ways.'],
    pole_pole:['الرسم هنا بنصف مقياس الخرائط الأخرى ليظهر عمقه. الخريطة تتسع وتتعمق أكثر من غيرها، وخطوطها متباعدة، لذلك تفصل الأهداف المتجاورة بصعوبة. بين A وM منطقة سالبة قرب السطح.', 'Drawn at half the scale of the other maps, to show its depth. The map is wider and deeper than the others and changes slowly, so neighbouring targets are hard to separate. Between A and M there is a shallow negative zone.'],
    reciprocal:['تبديل زوجي التيار والجهد لا يغير الخريطة، فخريطة القراءتين واحدة: خريطة Wenner-Alpha أو Dipole-Dipole.', 'Exchanging the current and voltage pairs does not change the map, so both readings share one map: that of Wenner-Alpha or of Dipole-Dipole.']
  };

  const parts = [];
  parts.push(T(`## 1. الأساس النظري والرياضي لتصوير المقاومة الكهربية (ERT Theory)
تنطلق جميع معادلات المصفوفات في الاستكشاف الجيوفيزيائي من قانون أوم التفاضلي في وسط متصل ومعادلة الاستمرارية للتيار المستمر (حالة الاستقرار):
= J = σ · E = −(1 / ρ) · ∇V    |    ∇ · J = I · δ(r − r₀)
في نصف فضاء متجانس موصل مقاومته النوعية ρ وحدوده العلوية عازلة (الهواء، حيث المركبة الرأسية للتيار عند السطح z=0 تساوي صفراً)، يكون حل معادلة لابلاس (∇²V = 0) لقطب تيار نقطي وحيد يحقن تياراً I عند السطح:
= V(r) = (I · ρ) / (2π · r)
وبتطبيق مبدأ التراكب الخطي (Superposition Principle) لأربعة أقطاب على السطح — قطبا حقن (+I عند A و−I عند B) وقطبا قياس جهد (M وN) — يكون فرق الجهد المقاس ΔV = V_M − V_N:
= ΔV = (I · ρ / 2π) · [ (1 / r_AM) − (1 / r_BM) − (1 / r_AN) + (1 / r_BN) ]
ومنه يُشتق القانون العام للمقاومة الظاهرية (Apparent Resistivity) والمعامل الهندسي العام K (بالمتر):
= ρₐ = K · (ΔV / I)    |    K = 2π / | (1 / r_AM) − (1 / r_BM) − (1 / r_AN) + (1 / r_BN) |
الخطان الرأسيان يعطيان K دون إشارته، لذلك يؤخذ ΔV بالقطبية الموافقة لترتيب M وN. تبديل M وN يعكس الإشارة فقط. القراءة التي تبقى سالبة مع القطبية الصحيحة تُراجع (التلامس، والكابل، والأرض شديدة التغير)، ولا تُجعل موجبة.

## 2. نظرية عمق التحري الوسيط ودالة حساسية فريشيه (Edwards 1977 & Roy-Apparao 1971)
لا «يرى» تيار الكهرباء حتى عمق حاد ينتهي عنده فجأة؛ بل تسهم كل طبقة رقيقة سمكها dz على عمق z بنصيب من الجهد المقاس يُعبّر عنه بدالة الحساسية الرأسية المتكاملة F(z) (دالة فريشيه التكاملية للوسط المتجانس):
= F(z) = 4z · Σ [ gᵢ / (rᵢ² + 4z²)^(3/2) ] / Σ [ gᵢ / rᵢ ]    حيث gᵢ ∈ {+1, −1}
وقد أثبت **Edwards (1977)** و**Barker (1989)** و**Loke (2004)** أن أدق تمثيل علمي لعمق القراءة هو **العمق الوسيط للتحري (Median Depth of Investigation z_e)** الذي ينصف المساحة تحت منحنى الحساسية:
= ∫[0 → z_e] F(z) dz = ∫[z_e → ∞] F(z) dz = 0.5
بمعنى أن نصف الإشارة المقاسة يأتي من فوق العمق z_e والنصف الآخر من تحته. يحسب برنامج ERT PRO AI 4000 هذا التكامل عددياً لكل قراءة في كل مصفوفة (بما في ذلك الخطوط المنحنية عبر المسافات الجيوديسية الحقيقية \`distanceLL\`)، وهو ما يتحقق منه الاختبار الآلي \`tests/arrays.py\` بدقة أفضل من 2%.

@@PAGEBREAK@@
## 3. جدول مقارنة أكاديمي شامل بين المصفوفات العلمية الـ 10 (بإعداداتك الحالية: ${N} قطباً، a = ${f(a)} م)
| المصفوفة العلمية | المعامل الهندسي K | تدهور SNR | الدقة الأفقية | الدقة الرأسية | عدد القراءات الآن | أقصى عمق متوسط الآن
${Object.keys(ARR).map(k => {
  const q = arrayQuads(k, N);
  const snr = { full_matrix:'مرتفع/متنوع', wenner:'1/n (الأقوى)', wenner_beta:'1/n (ثلث ألفا)', wenner_gamma:'1/n (قوي)', schlum:'1/n² (جيد جداً)', dipole:'1/n³ (الأضعف)', gradient:'قوي قرب A، أضعف في الوسط', pole_dipole:'1/n² (قوي)', pole_pole:'1/n (قوي/ضوضاء تيلورية)', reciprocal:'مضاعف للتحقق' }[k] || '—';
  const hr = { full_matrix:'ممتازة', wenner:'متوسطة', wenner_beta:'عالية', wenner_gamma:'متوسطة', schlum:'جيدة جداً', dipole:'الأعلى', gradient:'عالية', pole_dipole:'عالية جداً', pole_pole:'منخفضة', reciprocal:'مرجعية QC' }[k] || '—';
  const vr = { full_matrix:'ممتازة', wenner:'الأعلى', wenner_beta:'متوسطة', wenner_gamma:'عالية', schlum:'ممتازة', dipole:'متوسطة', gradient:'عالية', pole_dipole:'جيدة جداً', pole_pole:'متوسطة', reciprocal:'مرجعية QC' }[k] || '—';
  return `| ${nameOf(k)} | ${ARR[k].k} | ${snr} | ${hr} | ${vr} | ${q.length} | ${f(q.reach * a, 1)} م`;
}).join('\n')}

### جدول المعامل K والعمق الوسيط لكل مستوى
الأعمدة من n = 1 إلى n = 6 هي العمق الوسيط مقسومًا على a (وعلى s في Square Array). العمود الأخير هو العمق مقسومًا على L عند n = 6، حيث L أكبر مسافة بين الأقطاب، دون القطب البعيد.
| المصفوفة | K | n = 1 | n = 2 | n = 3 | n = 4 | n = 6 | العمق ÷ L
${depthTable()}
في Equatorial Dipole-Dipole تكون R = n a، وفي Square Array يكبر ضلع المربع مع n. في Multi-Gradient لا يوجد رقم واحد: إذا كان الطول من A إلى B يساوي 11a فالعمق من 0.048 من الطول قرب قطب التيار إلى 0.190 في الوسط.
**حدود هذه الأرقام:** هي لأرض متجانسة وسطح مستوٍ وأقطاب صغيرة. طبقة قريبة شديدة التوصيل أو المقاومة تغير العمق الفعلي. وهي ليست أكبر عمق يُرى فيه الهدف.
المصادر: Edwards (1977) عن طريق جدول Loke (2015)، وDahlin وZhou (2006) لمصفوفة Multi-Gradient.

### خرائط الحساسية: أين تنظر كل مصفوفة؟
كل نقطة في الأرض تشارك في القراءة بنصيب. لكل قطب تيار C وقطب جهد P، النصيب في أرض متجانسة هو حاصل ضرب اتجاهي للتيار الخارج من C والتيار الذي كان سيخرج من P:
= s(x, y, z) = (K / 4π²) · Σ ± (r_C · r_P) / (|r_C|³ |r_P|³)
الخرائط التالية هي مجموع هذا النصيب عبر الاتجاه العمودي على الخط، لكل وحدة مساحة من المقطع، مضروبًا في L² (وL المسافة بين القطبين الطرفيين على الخط). مجموع المقطع كله يساوي 1.
@${sensLegend()}
- **الأصفر (موجب):** زيادة المقاومة في هذا المكان ترفع القراءة.
- **الأزرق (سالب):** زيادة المقاومة في هذا المكان تخفض القراءة. لذلك قد يظهر جسم سطحي قريب من الأقطاب بعكس حقيقته.
- **الخط المتقطع:** العمق الوسيط z_e.
! ألوان هذه الخرائط هي مقدار التأثير فقط، وليست مقاومة ولا صورة لما تحت الأرض. وهي لأرض متجانسة؛ في الأرض الحقيقية يتغير مسار التيار فتتغير الخريطة.
المصدر: Loke (2015)، الأقسام 2.4 و2.5.

### قوة الإشارة: هل يمكن قياس هذه القراءة؟
في أرض متجانسة، الجهد المتوقع بين M وN هو:
= ΔV = ρ · I / K
حيث ρ بالأوم·متر، وI بالمللي أمبير، وK بالمتر، فيخرج ΔV بالمللي فولت.
الجداول التالية محسوبة لتيار 30 مللي أمبير وأرض 100 أوم·متر. الجهد يتناسب مع التيار ومع المقاومة: مع 100 مللي أمبير اضرب في 3.33.

**الجهد بالمللي فولت بمسافتك الحالية (a = ${f(a)} م)**
| المصفوفة | n = 1 | n = 2 | n = 3 | n = 4 | n = 6
${sigTable(1)}

**الجهد بالمللي فولت عندما يكون العمق الوسيط 30 مترًا**
هنا تتغير المسافة a لتصل كل مصفوفة إلى العمق نفسه، فتكون المقارنة عادلة.
| المصفوفة | n = 1 | n = 2 | n = 3 | n = 4 | n = 6
${sigTable(2)}
الوصول إلى العمق بمسافة كبيرة ومستوى صغير يعطي إشارة أقوى من مسافة صغيرة ومستوى كبير، لكن التفاصيل تقل. وإذا كبرت المصفوفة كلها بالنسبة نفسها فإن مضاعفة العمق تخفض الجهد إلى النصف.

**أكبر عمق وسيط بالمتر يبقى فيه الجهد 10 مللي فولت أو أكثر**
| المصفوفة | n = 1 | n = 2 | n = 3 | n = 4 | n = 6
${sigTable(3)}
الحد 10 مللي فولت ليس قانونًا: في مسح منشور على رمل جاف كانت معظم الأخطاء الكبيرة في قراءات أقل منه (Zhou وDahlin 2003). في موقع هادئ وتلامس جيد يمكن قياس أقل منه. إذا كان حد موقعك 1 مللي فولت فاضرب العمق في 10، بشرط أن تكبر كل المسافات بالنسبة نفسها وأن تكون الأرض متجانسة. هذا حساب، وليس عمقًا مضمونًا في الموقع.
في Multi-Gradient، إذا كان الطول من A إلى B يساوي 11a، فالجهد عند عمق 30 مترًا نحو 4.3 مللي فولت قرب قطب التيار و2.2 في الوسط.

**قراءات إعدادك الحالي كلها (${N} قطبًا، a = ${f(a)} م)**
| المصفوفة | عدد القراءات | أضعف جهد (مللي فولت) | أقل من 10 مللي فولت | أقل من 1 مللي فولت
${sigLive()}

### التيار الذي يسمح به التلامس
التيار لا يحدده الجهاز وحده، بل تلامس القطبين A وB. الجدول لوتد مغروس 30 سم وقطره 12 مم، في تربة متجانسة:
= R = (ρ / 2πL) (ln(8L / d) − 1)    |    I = V / (R(A) + R(B))
| مقاومة التربة (أوم·متر) | تلامس الوتد (أوم) | التيار عند 60 فولت (مللي أمبير) | التيار عند 120 فولت (مللي أمبير) | جهد Wenner-Alpha عند 10 م و120 فولت (مللي فولت)
${stakeTable()}
في التربة الأعلى من نحو 260 أوم·متر، ومع 120 فولت، يقل التيار بقدر ما تزيد المقاومة، فتتوقف الإشارة عن الزيادة. تحسين التلامس هناك يزيد الإشارة مباشرة.
! هذه أرقام حساب لتصميم على الورق: 120 فولت و5 إلى 100 مللي أمبير لم يعتمدها مهندس السلامة الكهربائية بعد، ولا تُشغَّل من هذا الكتاب.

### التشويش: قِسه في موقعك
لا يوجد رقم واحد للتشويش يصلح لكل موقع. اقرأ الجهد بين M وN عدة مرات دون حقن؛ مقدار تغيره من قراءة إلى أخرى هو تشويش الموقع σ. الخطأ المتوقع بعد N تكرارات:
= e% = 100 · σ / (ΔV · √N)
**مثال:** تشويش 0.2 مللي فولت وإشارة 2 مللي فولت و4 تكرارات: الخطأ 5%.
- الجهد الطبيعي في الأرض يكبر مع المسافة بين M وN. قد تزيد التيارات الطبيعية على 100 مللي فولت لكل كيلومتر، أي 0.1 مللي فولت لكل متر. معظمه بطيء ويلغيه عكس التيار، والباقي تشويش.
- لذلك إشارة Pole-Pole القوية لا تكفي وحدها: القطب N بعيد، فإذا كانت المسافة إلى N تساوي 160 مترًا فقد يصل الجهد الطبيعي إلى نحو 16 مللي فولت.
- التكرار يخفض التشويش العشوائي فقط، ولا يصلح وتدًا سيئ التلامس.
**حدود هذه الأرقام:** أرض متجانسة وسطح مستوٍ. طبقة سطحية موصلة أو جافة تغير الإشارة والتيار كثيرًا.
المصادر: Loke (2015)، الجدول 2.1 (الإشارة بالنسبة إلى Wenner-Alpha)؛ Dahlin وZhou (2006)؛ Zhou وDahlin (2003)؛ USDA RUS Bulletin 1751F-802 (تلامس الوتد)؛ محاضرات Simon Fraser University (الجهد الطبيعي).

### أي مصفوفة لهذا الهدف؟ (بالحساب)
الجداول التالية لا تأتي من قائمة محفوظة، بل يحسبها البرنامج: يأخذ نصيب كل خلية من الأرض في كل قراءة (خرائط الحساسية)، وخطأ كل قراءة من إشارتها، ثم يسأل: لو عولجت القراءات، كم يعود من الهدف في مكانه؟ الباقي يضيع أو ينتشر حوله.
= R = (Jᵀ W J + 1)⁻¹ Jᵀ W J    |    W = 1 / e²    |    e² = 2%² + (σ / ΔV)²
J هي الحساسية، وσ تشويش الموقع. النسبة المكتوبة هي نصيب الهدف نفسه من R. الأعلى أفضل.
الشروط: 16 قطبًا، والمسافة تكفي ليصل أكبر عمق وسيط للمصفوفة إلى منتصف الهدف، وتيار 30 مللي أمبير، وأرض 100 أوم·متر، وتشويش مفترض 0.1 مللي فولت.

**أفضل مصفوفة لكل هدف وعمق**
| الهدف | عمق منتصفه (م) | الأولى دون قطب بعيد | الثانية دون قطب بعيد | Pole-Dipole
${pickTable()}
العرق عرضه خُمس العمق، والفراغ والطبقة نصف العمق.

**كيف يغير التشويش الترتيب؟** فراغ عرضه 7.5 متر على عمق 15 مترًا:
| المصفوفة | تشويش 0.02 مللي فولت | 0.1 مللي فولت | 0.5 مللي فولت | أكبر تغير في القراءة | عدد القراءات
${pickNoise()}

**ماذا نتعلم؟**
- للعرق والفراغ: Dipole-Dipole أولًا في موقع هادئ. مع زيادة العمق أو التشويش تضعف إشارتها، فتلحق بها Wenner-Beta لأن أزواجها أوسع.
- للطبقة الأفقية مثل خزان المياه: Wenner-Schlumberger، ومعها Wenner-Alpha عندما يزيد التشويش أو العمق.
- Pole-Dipole جيدة في كل الحالات تقريبًا، وثمنها قطب بعيد وقراءات أكثر.
- أكبر تغير في القراءة لا يكفي وحده للاختيار: مصفوفتان لهما التغير نفسه تقريبًا قد تختلفان كثيرًا في النسبة.
- مع أقطاب أكثر (32 فأكثر) تتقدم Wenner-Beta على Dipole-Dipole في الأهداف العميقة. والفرق الأقل من 3 نقاط يعني أن المصفوفتين متساويتان عمليًا.
- Full Matrix تجمع عدة مصفوفات، فهي الاختيار الآمن إذا سمح الوقت، ولذلك لم تدخل المقارنة.
**المقارنة بالمنشور:** في نماذج Dahlin وZhou (2004) كانت Pole-Dipole وDipole-Dipole وWenner-Beta من الأفضل في حفر النفايات، وWenner-Gamma وPole-Pole الأضعف. وفي دراسة تجاويف منشورة سنة 2021 كانت Dipole-Dipole الأنسب وPole-Pole الأقل. الحساب هنا يضع الثلاث الأولى نفسها في المقدمة للكتلة، وWenner-Gamma وPole-Pole بعيدًا عنها. والاختلاف في أمرين: لا يوصي Dahlin وZhou بـ Wenner-Beta كاختيار عام، ويوصيان بـ Multi-Gradient، وهي ضعيفة هنا لأن البرنامج يأخذ منها قراءات قليلة مع 16 قطبًا.
! النسبة تقدير للمقارنة بين المصفوفات، وليست وعدًا بأن الهدف سيظهر، ولا دليلًا على مادته. الحساب لأرض متجانسة وتباين صغير وهدف ممتد عموديًا على الخط. والتشويش رقم مفترض: قِس تشويش موقعك.
المصادر: Dahlin وZhou (2004)؛ دراسة التجاويف في Applied Sciences 11(7), 3143 (2021)؛ Loke (2015) للحساسية.

### كم يظهر من الجسم في القراءة نفسها؟
القراءة لا تقيس نقطة واحدة تحتها، بل متوسطًا لكل الأرض التي يمر فيها التيار. لذلك يظهر الجسم في القراءة أضعف كثيرًا من حقيقته. الجدول محسوب بنموذج أمامي: البرنامج يحل معادلة التيار في مقطع الأرض ويحسب ما يقيسه كل وضع للأقطاب.
= ∇ · (σ ∇u) − k² σ u = −(I / 2) · δ(x) δ(z)    |    V = (2 / π) ∫ u dk
σ مقلوب المقاومة، وk عدد الموجة في الاتجاه العمودي على الخط.
**المثال:** 16 قطبًا كل 5 أمتار، وأرض 100 أوم·متر، وأسطوانة قطرها 7.5 متر ومنتصفها على عمق 7.5 متر.
| المصفوفة | أعلى قراءة فوق جسم 10000 أوم·متر | أقل قراءة فوق جسم 10 أوم·متر
${fwdTable()}
- جسم مقاومته 10000 لا يعطي قراءة قريبة من 10000. المقاومة الظاهرية ليست مقاومة الجسم.
- لذلك لا يُحكم على الهدف من رقم القراءة وحده، بل بعد المعالجة العكسية، ومعها معلومة أخرى مثل بئر أو كشف جيولوجي.
! القراءات التجريبية في هذا الإصدار ما زالت تقريبًا أبسط: تأخذ مقاومة الأرض عند نقطة القراءة مباشرة، فيظهر الهدف فيها أوضح كثيرًا مما يظهر في الحقل. لا تأخذ منها توقعًا لقوة الهدف في موقع حقيقي. يختلف ذلك عند تشغيل الحساب من المعادلات (انظر «تجربة ذلك في المسح نفسه»).
حدود الحساب: خط مستقيم وسطح مستوٍ وجسم ممتد عموديًا على الخط. الفراغ الكروي أو القصير أضعف من ذلك.
المصادر: Dey وMorrison (الطريقة ودليل البرنامج RESIS2D، 1976)؛ محاضرات Börner (حل الطبقتين الذي اختُبر عليه الحساب).

### من القراءات إلى المقطع: المعالجة العكسية
القراءات خليط من كل الأرض. المعالجة العكسية تبحث عن مقطع يفسرها: تبدأ بأرض متجانسة، وتحسب ما كانت ستعطيه من قراءات، وتقارنها بالقراءات المقيسة، ثم تعدّل المقطع وتعيد الحساب حتى يصبح الفرق في حدود خطأ القياس.
= (Jᵀ W J + λ F) · m = Jᵀ W · (d − f + J m)
m لوغاريتم مقاومة كل خلية، وd لوغاريتم القراءات المقيسة، وf المحسوبة، وJ تأثير كل خلية في كل قراءة، وW وزن القراءة من خطئها، وF التنعيم بين الخلايا المتجاورة، وλ مقدار التنعيم.
**المثال:** 16 قطبًا كل 5 أمتار، وأرض 100 أوم·متر فيها أسطوانتان قطر كل منهما 7.5 متر ومنتصفها على عمق 7.5 متر: الأولى 5000 والثانية 10 أوم·متر. حُسبت القراءات بالنموذج الأمامي مع خطأ عشوائي 3%، ثم عُولجت دون أن يعرف الحساب شيئًا عن الأرض. الدوائر المتقطعة هي أماكن الجسمين الحقيقية، والألوان بالأوم·متر.
@${invFig()}
| المصفوفة | مدى القراءات | أعلى خلية في المقطع | أقل خلية في المقطع | خطأ المطابقة RMS
${invTable()}
**ماذا نتعلم؟**
- مكان الجسمين يعود بوضوح مع Full Matrix وDipole-Dipole. ومع Wenner-Schlumberger يظهران عريضين وضعيفين، لأن قراءاتها هنا أقل وإحساسها بالتغير الأفقي أضعف.
- قيمة الجسم لا تعود كاملة: جسم 5000 يظهر نحو 440. المعالجة تختار أنعم مقطع يفسر القراءات، فحدود الجسم تتسع وقيمته تقترب من الأرض حوله.
- خطأ مطابقة صغير لا يعني أن المقطع صحيح: المقاطع الثلاثة تطابق قراءاتها بالخطأ نفسه تقريبًا، وهي مختلفة. أكثر من مقطع يفسر القراءات نفسها.
- لا تُنزل الخطأ تحت خطأ القياس الحقيقي: ما ينزل بعد ذلك هو رسم للتشويش.
! المقطع والأهداف والتقرير في هذا الإصدار ما زالت مرسومة من الأرض التجريبية، لا من هذه المعالجة. المثال هنا للشرح فقط. يختلف ذلك عند تشغيل الحساب من المعادلات (انظر «تجربة ذلك في المسح نفسه»).
حدود الحساب: خط مستقيم وسطح مستوٍ وأرض لا تتغير عموديًا على الخط، وخلايا بعرض مسافة قطبين متجاورين. والمقاومة وحدها لا تحدد المادة.
المصادر: Constable وParker وConstable (1987)؛ Loke (2015)، الأقسام 1.4 و4.3 و4.10.

### أي جسم في المقطع نصدقه؟
كل مقطع محسوب فيه بقع. بعضها جسم حقيقي، وبعضها من التشويش أو من التنعيم. هذه القواعد جُرّبت على أراضٍ معروفة:
- **قارن بالأرض المجاورة، لا برقم ثابت.** نقارن كل خلية بالقيمة الوسطى لطبقتها. الفرق الأقل من مرتين لا يُحسب جسمًا، لأن التشويش وحدود الطبقات تصنع في هذه التجارب فروقًا تصل إلى نحو 1.7 مرة، ومرة واحدة 3.2 مع Pole-Pole وتشويش 5%.
- **اترك الركنين السفليين.** لا تصل إليهما القراءات. في أرض من طبقتين دون أي جسم ظهرت فيهما فروق حتى 5 مرات.
- **احذر البقعة الأضعف بجانب جسم قوي**، خاصة إذا كانت بعكس لونه: قد تكون أثرًا جانبيًا له.
- **انتبه إلى Multi-Gradient وحدها:** قراءاتها العميقة في وسط الخط فقط، فتظهر الطبقة كأنها جسم في الوسط.
**كم مرة وُجد الجسم؟** 16 قطبًا كل 5 أمتار، وأرض 100 أوم·متر، وخطأ 3%، وجسم مستدير في ثلاثة أماكن على الخط. الرقم الأول لجسم 1000 أوم·متر، والثاني لجسم 10 أوم·متر، وكل رقم من 3 مرات. ولم يظهر في أي مرة جسم غير موجود.
| عمق المنتصف (م) | القطر (م) | Full Matrix | Dipole-Dipole | Wenner-Schlumberger | Wenner-Alpha
${findTable()}
- عدم ظهور جسم لا يعني أنه غير موجود: جسم قطره 10 أمتار على عمق 15 مترًا لم يظهر بأي مصفوفة، مع أن القراءات تصل إلى هذا العمق.
- الجسم الموصل أسهل ظهورًا من المقاوم.
- عرض الجسم يظهر أكبر من حقيقته غالبًا، وعمق قاعه لا يُعرف من هذا المقطع.
**إلى أي عمق؟** مؤشر عمق التحري (DOI) يقيس هل قيمة الخلية من القراءات أم من نقطة البداية: قرب الصفر من القراءات، وقرب الواحد من البداية. الحد المعتاد 0.1 إلى 0.2. في مقطع يقف بعد أعمق قراءة بقليل بقي المؤشر أقل من 0.1، وارتفع فوقه في مقطع أعمق ثلاث مرات. المؤشر الصغير لا يعني أن الجسم الصغير سيظهر.
! هذه القواعد لم تُجرّب على أرض حقيقية، ويستخدمها البرنامج عند تشغيل «القراءات والمقطع من المعادلات (تجربة)» فقط. والمقاومة وحدها لا تحدد المادة: يُكتب «مقاومة عالية» أو «منخفضة»، لا اسم المادة.
المصادر: Oldenburg وLi (1999)، وMarescot وLoke (GEOFCAN 4) لمؤشر العمق؛ Loke (2015)، القسمان 4.4 و4.7. حد «مرتين» وجدول الظهور من تجاربنا المحسوبة.

### تجربة ذلك في المسح نفسه
من الإعدادات ثم «التحكم»: زر «تشغيل الحساب من المعادلات». هو مغلق حتى تشغّله، وللخط المستقيم من 8 إلى 64 قطبًا.
- **أثناء المسح** يظهر المقطع الظاهري: كل قراءة في مكانها وعند عمقها المتوسط. هو دليل أول فقط، لأن شكله يتبع المصفوفة والأرض معًا.
- **بعد اكتمال المسح** يُحسب المقطع من القراءات، ثم الأهداف ومتوسط الخطأ. إذا ألغيت علامة قراءة في الجدول يُعاد الحساب دونها.
- الأهداف تُكتب «مقاومة أعلى من الجوار» أو «أقل من الجوار»، بلا اسم مادة وبلا نسبة ثقة، لأننا لا نملك طريقة منشورة لحسابها.
- الأهداف أقل مما تعوّدت عليه وقيمها أضعف. هذا هو سلوك الطريقة، وليس عطلًا.
! القراءات محاكاة في الحالتين، وليست نتائج ميدانية.
المصدر: Loke وRucker وChambers وWilkinson وKuras، موسوعة الجيوفيزياء للأرض الصلبة (نسخة BGS).

### الاستقطاب المستحث: ماذا يضيف للتعدين؟
المقاومة تقول كم يمر من التيار. الاستقطاب المستحث IP يقول شيئًا آخر: هل تختزن الأرض شحنة وتعيدها بعد قطع التيار؟ المعادن الموصلة المنتشرة، مثل الكبريتيدات، والطين يفعلان ذلك.
= σ_η = σ · (1 − η)    |    ηₐ = (V_η − V) / V_η
η قابلية الشحن: كسر من 0 إلى أقل من 1، ويُضرب في 1000 ليصبح mV/V. وV_η الجهد قبل قطع التيار مباشرة، وV الجهد نفسه لو كانت الأرض بلا شحن. وηₐ القابلية الظاهرية التي تعطيها القراءة، وهي خليط من كل الأرض مثل المقاومة الظاهرية.
**الوحدات:** الجهاز يجمع مساحة منحنى الهبوط بين زمنين ويقسمها على جهد الحقن، فتكون بالمللي ثانية (ms). القسمة على زمن النافذة تعطي mV/V. الرقمان لا يتساويان إلا في معايرة محددة، فلا تقارن رقمين من جهازين أو زمنين مختلفين.
**قيم منشورة:** الكبريتيدات المنتشرة نحو 100 إلى 200 mV/V، والطين نحو 10 إلى 50. وفي جدول آخر، بتركيز 1% وبالمللي ثانية: البيريت 13.4، والجرافيت 11.2، والكالكوبيريت 9.4، والماجنتيت 2.2، والهيماتيت صفر.
**المثال:** 16 قطبًا كل 5 أمتار، وأرض 100 أوم·متر و5 mV/V، وأسطوانة قطرها 7.5 متر ومنتصفها على عمق 7.5 متر. القراءات محسوبة بالنموذج الأمامي دون خطأ قياس.
| الجسم | مقاومته | شحنه mV/V | مدى المقاومة الظاهرية، Dipole-Dipole | أعلى ηₐ، Dipole-Dipole | أعلى ηₐ، Wenner-Schlumberger | أعلى ηₐ، Wenner-Alpha
${ipTable()}
**ماذا نتعلم؟**
- **كبريتيدات لا تراها المقاومة:** إذا كانت مقاومتها مثل الأرض حولها فلا يظهر شيء في المقاومة، ويظهر الجسم في IP وحده.
- **الطين والكبريتيدات الموصلة:** لهما في المثال قراءات المقاومة نفسها تمامًا، ويفرق بينهما IP.
- **الجسم المقاوم يخفي شحنه:** التيار يدور حوله، فلا يصل من 150 إلا أقل من 10. لذلك ضعف IP فوق كوارتز لا ينفي وجود كبريتيدات فيه.
- قد تظهر بجانب جسم مشحون قيم أقل من الأرض، بل سالبة، وهي من شكل الجسم ومكان الأقطاب لا من عطل. والسالب قد يأتي أيضًا من تداخل الأسلاك.
**كم يبقى من الجهد؟** بعد قطع التيار مباشرة، بالميكروفولت، إذا كانت ηₐ تساوي 10 mV/V، والتيار 30 مللي أمبير، والأرض 100 أوم·متر، والمسافة ${f(spM())} م:
| المصفوفة | n = 1 | n = 3 | n = 6
${ipSignal()}
ثم يهبط بعد ذلك، فما يُقاس داخل النافذة أقل. لهذا يحتاج IP إلى إشارة أقوى كثيرًا من المقاومة: مستويات n صغيرة، وتلامس جيد، وتكرار.
**في الحقل:**
- الأوتاد الفولاذية العادية أعطت في موقعين نتائج قريبة من الأقطاب غير المستقطبة، بعد طرح جهد الأقطاب المقيس دون حقن. لم يُجرّب ذلك في أرض تلامسها أسوأ من 4 كيلو أوم.
- لا تقس الجهد بوتد حُقن فيه التيار قبل ذلك بقليل: يبقى مشحونًا.
- زمن الحقن والتكرار يغيران الرقم المقيس، فاكتبهما مع كل قراءة ولا تغيرهما في الموقع نفسه.
! IP لا يكشف الذهب نفسه. هو يستجيب للكبريتيدات والجرافيت والطين، وقد تكون الكبريتيدات بلا ذهب. الحكم للعينات والحفر. وهذا البرنامج لا يقيس IP ولا يحاكيه في المسح: هذه أرقام محسوبة للشرح، ومنحنى IP في نافذة المنحنيات رسم توضيحي ثابت.
حدود الحساب: شحن منتشر داخل الجسم، ولا يصلح لخام كتلي شديد التوصيل. وخط مستقيم وسطح مستوٍ وجسم ممتد عموديًا على الخط.
المصادر: Oldenburg وLi (1994) للمعادلة نقلًا عن Seigel (1959)؛ Loke (2015)، الفصل 5؛ جامعة British Columbia، مقرر EOSC 350 لجدول المعادن؛ Dahlin وLeroux وNissen (2002) للأقطاب؛ Fiandaca وآخرون (2012) لزمن الحقن.

### جودة القراءة: كيف نعرف خطأ كل قراءة؟
هناك فحصان، ولكل منهما ما يراه وما يفوته:
- **التكرار:** القياس نفسه عدة مرات. يرى التشويش السريع فقط. في مسح منشور كان الخطأ الذي يعطيه أصغر بعشر مرات من خطأ القياس المتبادل، فلا يكفي وحده.
- **القياس المتبادل:** يُقاس الجهد مكان حقن التيار والعكس. النتيجتان متساويتان في أي أرض، فالفرق بينهما خطأ قياس.
= R = ΔV / I    |    e = |R₁ − R₂| / 2    |    e% = 200 |R₁ − R₂| / (R₁ + R₂)
**ماذا يرى كل فحص؟** Dipole-Dipole بمسافة 5 أمتار وn = 3، وأرض 100 أوم·متر، و30 مللي أمبير (الجهد 3.2 مللي فولت). كل الأرقام بالمئة:
| السبب | خطأ القراءة | يظهر في التكرار | يظهر في القياس المتبادل
${qcTable()}
**ماذا نتعلم؟**
- **الفرق الصغير لا يثبت أن القراءة صحيحة.** وتد أزيح نصف متر يعطي هنا خطأ 15%، ولا يراه أي من الفحصين. مع n = 1 يصل الخطأ إلى 25%. قِس أماكن الأوتاد بشريط.
- **التلامس السيئ يخفض الجهد المقيس:** الجهد ينقسم بين الأوتاد ودخل الجهاز. القياس المتبادل يرى الفرق بين الزوجين فقط، فإذا ساء تلامس الأوتاد كلها بالقدر نفسه فلا يظهر شيء.
= V المقيس = V · Z / (Z + R(M) + R(N))    حيث Z مقاومة دخل الجهاز
- التكرار لا يصلح أيًا من الأخطاء الأربعة الأخيرة، مهما زاد.
- دخل جهازنا لم يُحدد بعد، فالرقمان 10 و200 ميجا أوم مثالان من أجهزة منشورة.
**من الأزواج إلى خطأ كل قراءة:**
1. قِس عينة من القراءات بالطريقتين، من القوية والضعيفة معًا. لا تقس المتبادلة بعد أختها مباشرة: الوتد الذي حُقن فيه التيار يبقى مشحونًا ثواني، وأحيانًا دقائق.
2. رتب الأزواج حسب R، وقسمها مجموعات، واحسب متوسط الخطأ (RMS) في كل مجموعة.
3. ارسم خطًا مستقيمًا خلالها:
= الخطأ = a + b · |R|
a خطأ ثابت بالأوم يغلب في القراءات الضعيفة، وb نسبة تغلب في القوية. بهذا يكون لكل قراءة خطؤها، حتى التي لم تُقس مرتين.
**لماذا لا نكتفي برقم واحد؟** جسمان، 1000 و10 أوم·متر، في أرض 100. 16 قطبًا كل 5 أمتار وDipole-Dipole، بتشويش 0.1 مللي فولت و1%، وعشر مرات بتشويش مختلف. في كل مرة تُعطى المعالجة العكسية الخطأ بطريقة أخرى:
| الخطأ المعطى للمعالجة | ظهر الجسم المقاوم | ظهر الجسم الموصل | أجسام غير موجودة، في المرات العشر | بُعد المقطع عن الحقيقة (مرة)
${qcInv()}
- القراءات الضعيفة القليلة ترفع المتوسط الواحد كثيرًا، فتُهمل القراءات الجيدة ويختفي الجسمان.
- نسبة 3% أقل من خطأ القراءات الضعيفة، فرُسم تشويشها أجسامًا غير موجودة.
- عندما كان التشويش نصف ذلك (0.05 مللي فولت) نجحت 3% مثل نموذج الأزواج تقريبًا. فائدة الأزواج أنها تقيس الخطأ بدل أن نخمنه.
**متى تُرفض القراءة؟** لا يوجد حد واحد متفق عليه: في الأبحاث 5% و10% و20%. أعد القياس بعد تحسين التلامس أولًا، ثم استبعد ما بقي مختلفًا، واكتب الحد الذي استخدمته وعدد ما استبعدته.
! هذا القسم حساب للشرح. البرنامج لا يعطي خطأ لكل قراءة في المسح، وقراءاته محاكاة لا يظهر فيها أثر التلامس.
حدود الحساب: أرض متجانسة في الجدول الأول، وتشويش عشوائي منتظم. أرقام التشويش والتلامس أمثلة، ولم يُجرّب شيء على أرض حقيقية.
المصادر: Tso وآخرون (2017)؛ Wilkinson وآخرون (2008) لأخطاء الأماكن؛ Zhou وDahlin (2003)؛ The Groundwater Project، Electrical Imaging for Hydrogeology، الأقسام 3.1 و3.3 و4.3؛ Tomaškovičová وآخرون (2016) لدخل الجهاز؛ Pavoni وآخرون (2022) لحدود الرفض.

### البرنامج أمام قراءات حقيقية منشورة
كل ما سبق حساب أو محاكاة. هنا 70 قراءة حقيقية لثلاث نقط سبر رأسي (Schlumberger) من تقرير هيئة المساحة الجيولوجية الأمريكية USGS عن منطقة Long Beach في كاليفورنيا، ومعها الطبقات التي وجدها برنامجهم. أعطينا القراءات وحدها للمعالجة العكسية عندنا، ثم قارنا.
| النقطة | القراءات | المقاومة الظاهرية (أوم·متر) | أكبر فرق عند تغيير M-N | خطأ مقطعنا RMS | بُعد مقطعنا عن طبقاتهم (مرة) | بُعد رقم واحد للأرض كلها (مرة)
${usgsTable()}
الرقم 1.00 في آخر عمودين يعني تطابقًا تامًا. المقارنة من عمق 3 إلى 27 مترًا.
**ماذا نتعلم؟**
- **الشكل عاد:** المقاومة تهبط مع العمق عندنا كما هبطت عندهم، والفرق المعتاد من 1.3 إلى 1.4 مرة. والمعالجة لم تخترع جسمًا غير موجود.
- **النقط القريبة متشابهة:** النقطتان 2 و3 بينهما نحو 250 مترًا، ومقطعنا للنقطة 3 جاء أقرب قليلًا إلى طبقات النقطة 2. فالمقارنة تؤكد شكل الأرض العام، لا كل رقم.
- **الحقل أصعب من المحاكاة:** المسافة نفسها قيست مرتين بمسافتين مختلفتين بين M وN. نصف الأزواج اختلف نحو 10% أو أكثر، والأكبر 28%. خطأ المحاكاة عندنا نحو 2% فقط. جزء من الفرق سببه طول M-N نفسه، والباقي غالبًا من تغير الأرض قرب الوتدين.
- **المقاومة المنخفضة ليست ماء شرب:** في هذا التقرير، ما هو أقل من 4.5 أوم·متر منسوب إلى ماء شديد الملوحة من مياه البحر، ومن 4.5 إلى 10 ماء مائل للملوحة أو طين.
! هذه ليست قراءات جهازنا ولا موقعنا. وطبقاتهم حساب أيضًا، لا بئر محفورة، فالاتفاق معها لا يثبت حقيقة الأرض. قراءات المسح في البرنامج تبقى محاكاة.
حدود الحساب: السبر ينظر إلى مكان واحد، ففرضنا أن الطبقات مستوية وكررنا القراءات على طول خط من 48 قطبًا كل 3 أمتار، ووصلنا أجزاء المنحنى كما فعل التقرير، وأخذنا القيم بين القراءات بالتقريب. لم نجرب بعد خطًا حقيقيًا كاملًا، ولا موقعًا فيه جسم معروف.
المصدر: Bisdorf وFitterman (2004)، تقرير USGS رقم 2004-1053، الصفحات 21 إلى 23 والجدول 1.`,
`## 1. Theoretical & Mathematical Foundation of ERT
All geophysical array formulas derive from differential Ohm's law in a continuous medium and steady-state current continuity:
= J = σ · E = −(1 / ρ) · ∇V    |    ∇ · J = I · δ(r − r₀)
For a homogeneous conductive half-space of resistivity ρ bounded above by insulating air (zero vertical current density at z = 0), solving Laplace's equation (∇²V = 0) for a single surface point electrode injecting current I gives:
= V(r) = (I · ρ) / (2π · r)
Applying linear superposition to four surface electrodes — current source (+I at A), current sink (−I at B), and potential electrodes (M, N) — yields the measured voltage ΔV = V_M − V_N:
= ΔV = (I · ρ / 2π) · [ (1 / r_AM) − (1 / r_BM) − (1 / r_AN) + (1 / r_BN) ]
Rearranging gives the universal Apparent Resistivity equation and General Geometric Factor K (metres):
= ρₐ = K · (ΔV / I)    |    K = 2π / | (1 / r_AM) − (1 / r_BM) − (1 / r_AN) + (1 / r_BN) |
The bars give K without its sign, so ΔV must be taken with the same polarity as the order of M and N. Swapping M and N only turns the sign round. A reading that stays negative with the right polarity is to be checked (contact, cable, very uneven ground), not made positive.

## 2. Fréchet Sensitivity & Edwards (1977) Median Depth of Investigation
Electrical current does not terminate abruptly at a sharp depth ceiling; each thin horizontal slice dz at depth z contributes to the measured potential according to the integrated vertical Fréchet sensitivity function F(z) (Roy & Apparao 1971):
= F(z) = 4z · Σ [ gᵢ / (rᵢ² + 4z²)^(3/2) ] / Σ [ gᵢ / rᵢ ]    where gᵢ ∈ {+1, −1}
**Edwards (1977)**, **Barker (1989)**, and **Loke (2004)** demonstrated that the most physically faithful pseudodepth is the **Median Depth of Investigation z_e**, dividing the total sensitivity area into two equal halves:
= ∫[0 → z_e] F(z) dz = ∫[z_e → ∞] F(z) dz = 0.5
Exactly half of the measured voltage arises above z_e and half below. ERT PRO AI 4000 evaluates this integral numerically for every single reading in every array — including curved lines via geodesic \`distanceLL\` — verified to within 2% by \`tests/arrays.py\`.

@@PAGEBREAK@@
## 3. Comprehensive Academic Comparison of All 10 Collinear Arrays (Current Setup: ${N} electrodes, a = ${f(a)} m)
| Scientific Array | Geometric Factor K | SNR Scaling | Lateral Resolution | Vertical Resolution | Readings Now | Greatest Median Depth
${Object.keys(ARR).map(k => {
  const q = arrayQuads(k, N);
  const snr = { full_matrix:'High/Hybrid', wenner:'1/n (Strongest)', wenner_beta:'1/n (1/3 Alpha)', wenner_gamma:'1/n (Strong)', schlum:'1/n² (Very Good)', dipole:'1/n³ (Weakest)', gradient:'Strong near A, weaker in the middle', pole_dipole:'1/n² (Strong)', pole_pole:'1/n (Telluric sensitive)', reciprocal:'Doubled for QC' }[k] || '—';
  const hr = { full_matrix:'Excellent', wenner:'Moderate', wenner_beta:'High', wenner_gamma:'Moderate', schlum:'Very Good', dipole:'Highest', gradient:'High', pole_dipole:'Very High', pole_pole:'Low', reciprocal:'QC Reference' }[k] || '—';
  const vr = { full_matrix:'Excellent', wenner:'Highest', wenner_beta:'Moderate', wenner_gamma:'High', schlum:'Excellent', dipole:'Moderate', gradient:'High', pole_dipole:'Very Good', pole_pole:'Moderate', reciprocal:'QC Reference' }[k] || '—';
  return `| ${nameOf(k)} | ${ARR[k].k} | ${snr} | ${hr} | ${vr} | ${q.length} | ${f(q.reach * a, 1)} m`;
}).join('\n')}

### Table of K and median depth for every level
The columns n = 1 to n = 6 give the median depth divided by a (by s for the Square Array). The last column is the depth divided by L at n = 6, where L is the greatest distance between electrodes, without a remote electrode.
| Array | K | n = 1 | n = 2 | n = 3 | n = 4 | n = 6 | Depth ÷ L
${depthTable()}
In the Equatorial Dipole-Dipole R = n a, and in the Square Array the side of the square grows with n. Multi-Gradient has no single value: with 11a from A to B, the depth goes from 0.048 of that length near a current electrode to 0.190 in the middle.
**Limits of these values:** they hold for uniform ground, a flat surface and small electrodes. A very conductive or resistive layer near the surface changes the real depth. They are not the greatest depth at which a target can be seen.
Sources: Edwards (1977) through the table of Loke (2015), and Dahlin and Zhou (2006) for Multi-Gradient.

### Sensitivity maps: where does each array look?
Every point of the ground has a share in the reading. For each current electrode C and potential electrode P, the share in uniform ground is the dot product of the current leaving C and the current that would leave P:
= s(x, y, z) = (K / 4π²) · Σ ± (r_C · r_P) / (|r_C|³ |r_P|³)
The maps below add this share up across the line, per unit area of the section, multiplied by L² (L is the distance between the outer electrodes on the line). The whole section adds up to 1.
@${sensLegend()}
- **Yellow (positive):** a higher resistivity at this place raises the reading.
- **Blue (negative):** a higher resistivity at this place lowers the reading. A shallow body near the electrodes can therefore appear as the opposite of what it is.
- **Dashed line:** the median depth z_e.
! The colours of these maps are the strength of the effect only, not resistivity and not a picture of the ground. They hold for uniform ground; in real ground the current paths change, and so does the map.
Source: Loke (2015), sections 2.4 and 2.5.

### Signal strength: can this reading be measured?
In uniform ground the expected voltage between M and N is:
= ΔV = ρ · I / K    (ρ in Ω·m, I in mA, K in m, ΔV in mV)
The tables below are for a current of 30 mA and ground of 100 Ω·m. The voltage is proportional to the current and to the resistivity: at 100 mA multiply by 3.33.

**Voltage in mV at your present spacing (a = ${f(a)} m)**
| Array | n = 1 | n = 2 | n = 3 | n = 4 | n = 6
${sigTable(1)}

**Voltage in mV when the median depth is 30 m**
Here the spacing a changes so that every array reaches the same depth, which makes the comparison fair.
| Array | n = 1 | n = 2 | n = 3 | n = 4 | n = 6
${sigTable(2)}
Reaching a depth with a wide spacing and a low level gives a stronger signal than a small spacing and a high level, but with less detail. When the whole array grows in the same proportion, twice the depth gives half the voltage.

**Greatest median depth in metres at which the voltage is still 10 mV or more**
| Array | n = 1 | n = 2 | n = 3 | n = 4 | n = 6
${sigTable(3)}
The limit of 10 mV is not a law: in a published survey on dry sand most large errors were in readings below it (Zhou and Dahlin 2003). At a quiet site with good contact less can be measured. If the limit of your site is 1 mV, multiply the depth by 10, provided that all distances grow in the same ratio and the ground is homogeneous. This is a calculation, not a depth the site guarantees.
In Multi-Gradient, with 11a from A to B, the voltage at a depth of 30 m is about 4.3 mV near a current electrode and 2.2 mV in the middle.

**All readings of your present setting (${N} electrodes, a = ${f(a)} m)**
| Array | Readings | Weakest voltage (mV) | Below 10 mV | Below 1 mV
${sigLive()}

### The current the contact allows
The current is set not only by the instrument but by the contact of electrodes A and B. The table is for a stake driven 30 cm deep and 12 mm thick, in uniform soil:
= R = (ρ / 2πL) (ln(8L / d) − 1)    |    I = V / (R(A) + R(B))
| Soil resistivity (Ω·m) | Contact of the stake (Ω) | Current at 60 V (mA) | Current at 120 V (mA) | Wenner-Alpha voltage at 10 m and 120 V (mV)
${stakeTable()}
In soil above about 260 Ω·m, at 120 V, the current falls as much as the resistivity rises, so the signal stops growing. Better contact there raises the signal directly.
! These are calculated figures for a design on paper: 120 V and 5 to 100 mA are not yet approved by the electrical safety engineer, and nothing is to be run from this book.

### Noise: measure it at your site
No single noise figure fits every site. Read the voltage between M and N several times without injection; how much it changes from one reading to the next is the site noise σ. The expected error after N repeats:
= error% = 100 · σ / (ΔV · √N)
**Example:** noise of 0.2 mV, signal of 2 mV and 4 repeats: the error is 5%.
- The natural voltage of the ground grows with the distance between M and N. Natural currents can exceed 100 mV per kilometre, which is 0.1 mV per metre. Most of it is slow and cancelled by reversing the current; the rest is noise.
- So the strong Pole-Pole signal is not enough by itself: electrode N is far away, and with 160 m to N the natural voltage can reach about 16 mV.
- Repeating lowers random noise only; it does not repair a stake with bad contact.
**Limits of these values:** uniform ground and a flat surface. A conductive or dry layer at the surface changes the signal and the current a lot.
Sources: Loke (2015), table 2.1 (signal relative to Wenner-Alpha); Dahlin and Zhou (2006); Zhou and Dahlin (2003); USDA RUS Bulletin 1751F-802 (contact of a stake); lecture notes of Simon Fraser University (natural voltage).

### Which array for this target? (calculated)
The tables below do not come from a stored list; the program calculates them. It takes the share of every cell of the ground in every reading (the sensitivity maps) and the error of every reading from its signal, then asks: if the readings are processed, how much of the target comes back in its place? The rest is lost or spread around it.
= R = (Jᵀ W J + 1)⁻¹ Jᵀ W J    |    W = 1 / e²    |    e² = 2%² + (σ / ΔV)²
J is the sensitivity and σ the noise of the site. The percentage is the share of R that belongs to the target itself. Higher is better.
Conditions: 16 electrodes, a spacing at which the greatest median depth of the array just reaches the middle of the target, 30 mA, ground of 100 Ω·m, and an assumed noise of 0.1 mV.

**Best array for every target and depth**
| Target | Depth of its middle (m) | First, no remote electrode | Second, no remote electrode | Pole-Dipole
${pickTable()}
The vein is one fifth of the depth wide; the void and the layer are half of it.

**How does noise change the order?** A void 7.5 m wide at a depth of 15 m:
| Array | Noise 0.02 mV | 0.1 mV | 0.5 mV | Greatest change of a reading | Readings
${pickNoise()}

**What do we learn?**
- Vein and void: Dipole-Dipole first at a quiet site. As depth or noise grows its signal weakens, and Wenner-Beta catches up because its pairs are wider.
- Flat layer, such as an aquifer: Wenner-Schlumberger, joined by Wenner-Alpha when noise or depth grows.
- Pole-Dipole is good in almost every case; its price is a remote electrode and more readings.
- The greatest change of a reading is not enough to choose by: two arrays with nearly the same change can differ a lot in the percentage.
- With more electrodes (32 or more) Wenner-Beta passes Dipole-Dipole for deep targets. A difference under 3 points means that the two arrays are equal in practice.
- Full Matrix joins several arrays, so it is the safe choice when there is time; for that reason it is not in the comparison.
**Against published work:** in the models of Dahlin and Zhou (2004) Pole-Dipole, Dipole-Dipole and Wenner-Beta were among the best over waste ponds, and Wenner-Gamma and Pole-Pole the weakest. In a cavity study published in 2021 Dipole-Dipole was the most suitable and Pole-Pole the least. The calculation here puts the same three first for a block, with Wenner-Gamma and Pole-Pole far behind. Two things differ: Dahlin and Zhou do not recommend Wenner-Beta as a general choice, and they do recommend Multi-Gradient, which is weak here because the program takes few readings with it at 16 electrodes.
! The percentage is an estimate for comparing arrays. It is not a promise that the target will be seen, and not evidence of what it is made of. It holds for uniform ground, a small contrast and a target that extends across the line. The noise is an assumed figure: measure the noise of your site.
Sources: Dahlin and Zhou (2004); the cavity study in Applied Sciences 11(7), 3143 (2021); Loke (2015) for the sensitivity.

### How much of a body do the readings themselves show?
A reading does not measure one point below it. It is an average of all the ground that the current passes through, so a body shows much weaker in a reading than it really is. The table is calculated with a forward model: the program solves the equation of the current in a section of the ground and works out what every electrode position would measure.
= ∇ · (σ ∇u) − k² σ u = −(I / 2) · δ(x) δ(z)    |    V = (2 / π) ∫ u dk
σ is one over the resistivity, and k the wavenumber across the line.
**Example:** 16 electrodes every 5 m, ground of 100 Ω·m, and a cylinder 7.5 m wide with its middle at a depth of 7.5 m.
| Array | Highest reading over a body of 10000 Ω·m | Lowest reading over a body of 10 Ω·m
${fwdTable()}
- A body of 10000 does not give a reading near 10000. Apparent resistivity is not the resistivity of the body.
- So a target is not judged from the value of a reading alone, but after inversion, and together with other information such as a borehole or an outcrop.
! The simulated readings of this version are still a simpler approximation: they take the resistivity of the ground at the point of the reading, so a target shows much more clearly in them than it would in the field. Do not expect the same strength of a target at a real site from them. This is different when the calculation from the equations is on (see "Trying it in the survey itself").
Limits of the calculation: a straight line, a flat surface and a body that extends across the line. A round or short void is weaker than this.
Sources: Dey and Morrison (the method, and the guide of the program RESIS2D, 1976); lecture notes of Börner (the two-layer solution that the calculation was tested against).

### From the readings to the section: inversion
The readings are a mixture of all the ground. Inversion looks for a section that explains them: it starts with uniform ground, works out the readings that this would give, compares them with the measured ones, then changes the section and calculates again until the difference is within the error of the measurement.
= (Jᵀ W J + λ F) · m = Jᵀ W · (d − f + J m)
m is the logarithm of the resistivity of every cell, d the logarithm of the measured readings, f that of the calculated ones, J the effect of every cell on every reading, W the weight of a reading from its error, F the smoothing between neighbouring cells, and λ the amount of smoothing.
**Example:** 16 electrodes every 5 m over ground of 100 Ω·m with two cylinders, each 7.5 m wide with its middle at a depth of 7.5 m: the first 5000 and the second 10 Ω·m. The readings were calculated with the forward model and given a random error of 3%, then inverted without telling the calculation anything about the ground. The dashed circles are the real places of the bodies, and the colours are in Ω·m.
@${invFig()}
| Array | Range of the readings | Highest cell of the section | Lowest cell of the section | Misfit RMS
${invTable()}
**What do we learn?**
- The places of both bodies come back clearly with Full Matrix and Dipole-Dipole. With Wenner-Schlumberger they look wide and weak, because it has fewer readings here and feels changes along the line less.
- The value of a body does not come back in full: the body of 5000 shows as about 440. Inversion chooses the smoothest section that explains the readings, so the edges of a body spread and its value moves towards the ground around it.
- A small misfit does not mean that the section is right: the three sections fit their readings with almost the same error, and they differ. More than one section explains the same readings.
- Do not push the misfit below the real error of the measurement: what is gained after that is a drawing of the noise.
! The section, the targets and the report of this version are still drawn from the simulated ground, not from this inversion. The example here is for explanation only. This is different when the calculation from the equations is on (see "Trying it in the survey itself").
Limits of the calculation: a straight line, a flat surface, ground that does not change across the line, and cells one electrode spacing wide. Resistivity alone does not tell what a material is.
Sources: Constable, Parker and Constable (1987); Loke (2015), sections 1.4, 4.3 and 4.10.

### Which body in the section can be believed?
Every calculated section has patches. Some are real bodies, others come from noise or from the smoothing. These rules were tried on known grounds:
- **Compare with the ground beside it, not with a fixed value.** Every cell is compared with the middle value of its layer. A difference of less than two times does not count as a body, because noise and the borders of layers made differences of up to about 1.7 times in these trials, and once 3.2 times with Pole-Pole and 5% noise.
- **Leave out the two lower corners.** The readings do not reach them. Over two layers without any body, differences of up to 5 times appeared there.
- **Be careful with a weaker patch beside a strong body**, above all when it is of the opposite kind: it can be a side effect of it.
- **Take care with Multi-Gradient alone:** its deep readings are in the middle of the line only, so a layer looks like a body in the middle.
**How often was the body found?** 16 electrodes every 5 m, ground of 100 Ω·m, an error of 3%, and a round body at three places along the line. The first number is for a body of 1000 Ω·m and the second for one of 10 Ω·m, each out of 3. No body that was not there appeared in any of them.
| Depth of its middle (m) | Width (m) | Full Matrix | Dipole-Dipole | Wenner-Schlumberger | Wenner-Alpha
${findTable()}
- A body that does not show may still be there: a body 10 m wide at a depth of 15 m did not show with any array, although the readings reach that depth.
- A conductive body shows more easily than a resistive one.
- A body mostly looks wider than it is, and the depth of its base cannot be known from this section.
**How deep?** The depth of investigation index (DOI) tells whether the value of a cell comes from the readings or from the starting point: near zero from the readings, near one from the start. The usual limit is 0.1 to 0.2. In a section that ends a little below the deepest reading the index stayed below 0.1, and it rose above it in a section three times deeper. A small index does not mean that a small body will show.
! These rules were not tried on real ground, and the program uses them only when "Readings and section from the equations (trial)" is on. Resistivity alone does not tell what a material is: write "high" or "low resistivity", not the name of a material.
Sources: Oldenburg and Li (1999) and Marescot and Loke (GEOFCAN 4) for the index; Loke (2015), sections 4.4 and 4.7. The limit of two times and the table are from our own calculated trials.

### Trying it in the survey itself
In the settings, "Control": the button "Turn on calculation from the equations". It is off until you turn it on, and works for a straight line of 8 to 64 electrodes.
- **During the scan** the pseudosection shows: every reading at its place and median depth. It is a first guide only, because its shape follows the array as well as the ground.
- **When the scan is complete** the section is calculated from the readings, then the targets and the misfit. If you clear the mark of a reading in the table, it is calculated again without it.
- Targets are written as "higher" or "lower resistivity than around it", without the name of a material and without a confidence figure, because we have no published method to calculate one.
- There are fewer targets than before, and their values are weaker. That is how the method behaves, not a fault.
! The readings are simulated in both cases, not field results.
Source: Loke, Rucker, Chambers, Wilkinson and Kuras, Encyclopedia of Solid Earth Geophysics (BGS copy).

### Induced polarization: what does it add for mining?
Resistivity tells how much current passes. Induced polarization, IP, tells something else: does the ground store charge and give it back after the current stops? Scattered conductive minerals, such as sulphides, and clay both do.
= σ_η = σ · (1 − η)    |    ηₐ = (V_η − V) / V_η
η is the chargeability: a fraction from 0 to below 1, times 1000 for mV/V. V_η is the voltage just before the current stops, and V what it would be if the ground stored no charge. ηₐ is the apparent chargeability that a reading gives, a mixture of all the ground like apparent resistivity.
**Units:** an instrument adds up the area of the decay curve between two times and divides it by the injection voltage, which gives milliseconds (ms). Dividing by the length of the window gives mV/V. The two numbers are equal only under one particular calibration, so do not compare numbers from two instruments or two timings.
**Published values:** scattered sulphides about 100 to 200 mV/V, clay about 10 to 50. In another table, at a concentration of 1% and in milliseconds: pyrite 13.4, graphite 11.2, chalcopyrite 9.4, magnetite 2.2, hematite zero.
**Example:** 16 electrodes every 5 m, ground of 100 Ω·m and 5 mV/V, and a cylinder 7.5 m wide with its middle at a depth of 7.5 m. The readings are calculated with the forward model, without measuring error.
| Body | Its resistivity | Its charge mV/V | Range of apparent resistivity, Dipole-Dipole | Highest ηₐ, Dipole-Dipole | Highest ηₐ, Wenner-Schlumberger | Highest ηₐ, Wenner-Alpha
${ipTable()}
**What do we learn?**
- **Sulphides that resistivity does not see:** when they have the resistivity of the ground around them, nothing shows in the resistivity, and the body shows in IP alone.
- **Clay and conductive sulphides:** in this example their resistivity readings are exactly the same, and IP tells them apart.
- **A resistive body hides its charge:** the current goes around it, so less than 10 of its 150 arrives. Weak IP over quartz therefore does not rule out sulphides in it.
- Beside a charged body there can be values below those of the ground, even negative ones. They come from the shape of the body and the place of the electrodes, not from a fault. Negative values can also come from coupling between the cables.
**How much voltage is left?** Just after the current stops, in microvolts, for ηₐ of 10 mV/V, a current of 30 mA, ground of 100 Ω·m and a spacing of ${f(spM())} m:
| Array | n = 1 | n = 3 | n = 6
${ipSignal()}
It then decays, so less than this is measured inside the window. IP therefore needs a much stronger signal than resistivity: small levels n, good contact and stacking.
**In the field:**
- Ordinary steel stakes gave results close to non-polarizable electrodes at two sites, after the voltage of the electrodes themselves, measured without injection, was taken away. This was not tried where the contact is worse than 4 kΩ.
- Do not measure voltage with a stake that carried the current shortly before: it stays charged.
- Injection time and stacking change the measured number, so write them with every reading and keep them the same over a site.
! IP does not detect gold itself. It responds to sulphides, graphite and clay, and sulphides may hold no gold. Samples and drilling decide. This program neither measures IP nor simulates it in a survey: these numbers are calculated for explanation, and the IP curve in the curves window is a fixed illustration.
Limits of the calculation: charge spread through the body, so not massive, highly conductive ore; a straight line, a flat surface and a body that extends across the line.
Sources: Oldenburg and Li (1994) for the equation, after Seigel (1959); Loke (2015), chapter 5; University of British Columbia, course EOSC 350, for the table of minerals; Dahlin, Leroux and Nissen (2002) for the electrodes; Fiandaca and others (2012) for the injection time.

### Quality of a reading: how do we know the error of each one?
There are two checks, and each one sees some things and misses others:
- **Repeats:** the same measurement several times. It sees fast noise only. In a published survey its error was ten times smaller than the reciprocal error, so it is not enough alone.
- **Reciprocal reading:** voltage is measured where the current was injected, and the other way round. Both results are equal in any ground, so their difference is measuring error.
= R = ΔV / I    |    e = |R₁ − R₂| / 2    |    e% = 200 |R₁ − R₂| / (R₁ + R₂)
**What does each check see?** Dipole-Dipole with a spacing of 5 m and n = 3, ground of 100 Ω·m, 30 mA (a voltage of 3.2 mV). All numbers in percent:
| Cause | Error of the reading | Seen in repeats | Seen in the reciprocal reading
${qcTable()}
**What do we learn?**
- **A small difference does not prove that the reading is right.** A stake half a metre out of place gives an error of 15% here, and neither check sees it. With n = 1 the error reaches 25%. Measure the places of the stakes with a tape.
- **Poor contact lowers the measured voltage:** the voltage is shared between the stakes and the input of the instrument. The reciprocal reading sees only the difference between the two pairs, so if all stakes are equally poor nothing shows.
= V measured = V · Z / (Z + R(M) + R(N))    where Z is the input resistance of the instrument
- Repeats mend none of the last four errors, however many there are.
- The input of our instrument is not decided yet, so 10 and 200 MΩ are examples from published instruments.
**From pairs to the error of each reading:**
1. Measure a sample of the readings both ways, strong and weak ones. Do not take the reciprocal straight after its twin: a stake that carried current stays charged for seconds, sometimes minutes.
2. Put the pairs in order of R, divide them into groups, and work out the mean error (RMS) of each group.
3. Draw a straight line through them:
= error = a + b · |R|
a is a fixed error in ohm that rules the weak readings, and b a share that rules the strong ones. Every reading then has its own error, also those not measured twice.
**Why not one number?** Two bodies, 1000 and 10 Ω·m, in ground of 100. 16 electrodes every 5 m and Dipole-Dipole, with noise of 0.1 mV and 1%, ten times with different noise. Each time the inversion is given the error in another way:
| Error given to the inversion | Resistive body found | Conductive body found | Bodies that do not exist, in the ten times | Distance of the section from the truth (times)
${qcInv()}
- The few weak readings raise the single mean a great deal, so the good readings are ignored and both bodies disappear.
- 3% is less than the error of the weak readings, so their noise was drawn as bodies that do not exist.
- With half of that noise (0.05 mV) 3% worked nearly as well as the model of the pairs. The use of the pairs is that they measure the error instead of guessing it.
**When is a reading rejected?** There is no single agreed limit: published work uses 5%, 10% and 20%. Measure again after improving the contact first, then leave out what still differs, and write down the limit you used and how many you left out.
! This section is a calculation for explanation. The program gives no error for each reading in a survey, and its readings are simulated and show no effect of contact.
Limits of the calculation: uniform ground in the first table, and regular random noise. The figures of noise and contact are examples, and nothing was tried on real ground.
Sources: Tso and others (2017); Wilkinson and others (2008) for errors of place; Zhou and Dahlin (2003); The Groundwater Project, Electrical Imaging for Hydrogeology, sections 3.1, 3.3 and 4.3; Tomaškovičová and others (2016) for the input of the instrument; Pavoni and others (2022) for the limits of rejection.

### The program against real published readings
Everything above is calculated or simulated. Here are 70 real readings of three vertical soundings (Schlumberger) from a report of the U.S. Geological Survey (USGS) on the Long Beach area in California, with the layers that their program found. Our inversion was given the readings only, and then the two were compared.
| Sounding | Readings | Apparent resistivity (Ω·m) | Greatest change with another M-N | RMS of our section | Our section against their layers (times) | One value for all the ground (times)
${usgsTable()}
In the last two columns 1.00 means full agreement. Compared from 3 to 27 m of depth.
**What do we learn?**
- **The shape came back:** the resistivity falls with depth in our section as it does in theirs, and the usual difference is 1.3 to 1.4 times. The inversion invented no body.
- **Neighbours look alike:** soundings 2 and 3 are about 250 m apart, and our section of sounding 3 came out a little closer to the layers of sounding 2. So the comparison confirms the general shape of the ground, not every number.
- **The field is harder than the simulation:** the same spacing was measured twice with two distances between M and N. Half of the pairs differ by about 10% or more, and the greatest by 28%. The error of our simulation is only about 2%. Part of the difference comes from the length of M-N itself, and the rest probably from changes of the ground near the two stakes.
- **Low resistivity is not drinking water:** in this report values below 4.5 Ω·m are put down to very salty sea water, and 4.5 to 10 to brackish water or clay.
! These are not readings of our instrument or of our site. Their layers are a calculation too, not a drilled well, so agreeing with them does not prove what the ground is. The readings of a survey in the program are still simulated.
Limits of the calculation: a sounding looks at one place, so flat layers were assumed and the readings repeated along a line of 48 electrodes every 3 m; the parts of the curve were joined as in the report, and values between the readings were interpolated. A whole real line, or a site with a known body, has not been tried yet.
Source: Bisdorf and Fitterman (2004), USGS Open-File Report 2004-1053, pages 21 to 23 and table 1.`));

  // Individual Academic Monograph Chapters for every collinear array (with live calculations & apply button)
  Object.keys(ARR).forEach((k, idx) => {
    const m = ARR[k], q = arrayQuads(k, N);
    const deep = q.reduce((p, c) => c.z > p.z ? c : p);
    const t = arrTerms(deep.a, deep.b, deep.m, deep.n);
    const K = 2 * Math.PI * a / Math.abs(t.reduce((s, [g, r]) => s + g / r, 0));
    const lv = {};
    if(!['full_matrix', 'gradient', 'reciprocal'].includes(k)){
      q.forEach(c => {
        const w = Math.min(...[c.a, c.b, c.m, c.n].filter(Boolean).flatMap((x, i, L) => L.slice(i + 1).map(y => Math.abs(x - y))));
        if((w === 1 || k.startsWith('wenner') || k === 'pole_pole') && !lv[c.lvl] && c.lvl <= 8) lv[c.lvl] = c.z;
      });
    }
    const pb = idx % 2 === 0 ? '\n@@PAGEBREAK@@\n' : '\n';
    parts.push(`${pb}## ${T(`الدراسة الأكاديمية ${idx + 1}: `, `Academic Study ${idx + 1}: `)}${nameOf(k)}
@${withRoles(m.svg)}
= ${m.k}
${m.order ? T('ترتيب الأقطاب على الخط المستقيم: ', 'Collinear electrode sequence: ') + '**' + m.order + '**' : ''}
${guideBlock(k)}

**${T('الاشتقاق الفيزيائي وتحليل الحساسية:', 'Physical Derivation & Sensitivity Analysis:')}**
${ACAD[k][ar ? 0 : 1]}

**${T('خريطة الحساسية:', 'Sensitivity map:')}** ${SEE[k][ar ? 0 : 1]}${sensMap(k) ? '\n@' + sensMap(k) : ''}

- **${T('الفكرة العملية:', 'Operational Principle:')}** ${m.idea[ar ? 0 : 1]}
- **${T('المزايا العلمية:', 'Scientific Strengths:')}** ${m.strong[ar ? 0 : 1]}
- **${T('الحدود والقيود:', 'Limitations & Noise Profile:')}** ${m.weak[ar ? 0 : 1]}
- **${T('التطبيقات الجيوفيزيائية المثلى:', 'Optimal Geophysical Applications:')}** ${m.use[ar ? 0 : 1]}
${Object.keys(lv).length ? `\n| ${T('المستوى', 'Level')} n | ${Object.keys(lv).join(' | ')}\n| ${T('العمق الوسيط z_e ÷ a', 'Median depth z_e ÷ a')} | ${Object.values(lv).map(v => f(v, 3)).join(' | ')}` : ''}

| ${T('الحساب الحي بإعداداتك الحالية', 'Live Calculation for Current Setup')} | ${T('القيمة المحسوبة', 'Computed Value')}
| ${T('عدد القراءات الكامل', 'Total Readings')} | ${q.length}
| ${T('أقصى عمق متوسط فعلي', 'Greatest Median Depth')} | ${f(q.reach * a, 1)} ${T('م', 'm')}
| ${T('طول الخط اللازم لعمق 30 م', 'Line Length Required for 30 m Depth')} | ${f(30 / q.reach * (N - 1), 0)} ${T('م', 'm')}
| ${T('طول الخط اللازم لعمق 60 م', 'Line Length Required for 60 m Depth')} | ${f(60 / q.reach * (N - 1), 0)} ${T('م', 'm')}
| ${T('المعامل K لأعمق قراءة', 'Geometric Factor K (Deepest Reading)')} | ${f(K, 0)} ${T('م', 'm')}
| ${T('فرق الجهد المتوقع عند 30 mA و100 Ω·m', 'Expected ΔV at 30 mA and 100 Ω·m')} | ${f(rho * I / K * 1000, 2)} ${T('مللي فولت', 'mV')}

@<button type="button" class="btn btn-sky" onclick="ERT_LIBRARY.applyArray('${k}')">${T('⚡ استخدم هذه المصفوفة', '⚡ Use this array')}</button>`);
  });

  // Off-line 2D arrays explained academically (honestly noting non-collinear placement)
  parts.push(`\n@@PAGEBREAK@@\n## ${T('المصفوفات غير الخطية (ثنائية الأبعاد — شرح أكاديمي مرجعي فقط)', 'Off-Line 2D Planar Arrays (Academic Reference Only)')}`);
  Object.keys(OFF).forEach(k => {
    const m = OFF[k];
    const extra = k === 'square_array'
      ? T('أثبت Habberjam & Watkins (1967) أن قياس المربع في ثلاثة اتجاهات (Alpha α، Beta β، وGamma γ) يحقق شرط الإغلاق ΔV_γ = ΔV_α − ΔV_β ويكشف معامل التباين الاتجاهي λ للشقوق الصخرية بدقة فائقة، كما يبلغ عمقها الوسيط الصحيح 0.451·s.', 'Habberjam & Watkins (1967) proved that measuring a square in Alpha (α), Beta (β), and Gamma (γ) orientations satisfies ΔV_γ = ΔV_α − ΔV_β and accurately quantifies rock-fracture anisotropy λ, with a true median depth of 0.451·s.')
      : T('تُستخدم بين خطين متوازيين على مسافة عمودية R، وعندما R = a تتطابق هندسياً مع المصفوفة المربعة تماماً وتوفر رؤية عرضية للشذوذات الممتدة بين الخطين.', 'Deployed across two parallel lines separated by perpendicular distance R; at R = a it reduces identically to the Square Array and provides strong cross-line sensitivity.');
    parts.push(`### ${nameOf(k)} — ${T('شرح أكاديمي فقط', 'Academic Explanation Only')}
= ${m.k}
${m.t[ar ? 0 : 1]}
${extra}
| n | 1 | 2 | 3 | 4 | 5 | 6
| ${T('العمق الوسيط ÷ ', 'Median depth ÷ ')}${k === 'square_array' ? 's' : 'a'} | ${[1,2,3,4,5,6].map(n => f(medianOf(m.d(n)) / (k === 'square_array' ? n : 1), 3)).join(' | ')}

! ${T('أقطابها ليست على خط مستقيم واحد، ولذلك لا يقيسها البرنامج على كابل خطي واحد.', 'Its electrodes do not lie on a single straight line, so the software does not offer it for collinear line scanning.')}`);
  });

  parts.push(T(`## مختبر اختيار المصفوفة • الدقة والضوضاء
! محاكاة تعليمية. الأرقام التالية مصطنعة للتدريب، وليست بيانات موقع أو حدود قبول معتمدة.

### ما السؤال الذي نختبره؟
نريد تحديد حافتي نطاق ضيق على خط مسح، ولدينا تفسير بديل هو تغير تدريجي واسع. نرسم خطًا يقطع الاتجاه المفترض للنطاق. إذا كان اتجاهه مجهولًا، نقارن بخط متقاطع قبل تعميم مقطع واحد. اسم العمل وحده لا يحدد هندسة الهدف. سجّل عرض الهدف المتوقع وعمقه واتجاهه وطول الخط الممكن ونطاق الضوضاء.

### قراءة رسم الأقطاب
| الترتيب من اليسار إلى اليمين | المواضع بالمتر | معنى الرسم |
| وينر ألفا A ‒ M ‒ N ‒ B | 0، 2، 4، 6 | ثلاث مسافات متساوية |
| ثنائي القطب A ‒ B ‒‒ M ‒ N | 0، 2، 6، 8 | زوجان يفصل بين أقرب قطبين منهما 4 م |
يمثل A وB زوج التيار وM وN زوج فرق الجهد. يوضح الرسم ترتيب قراءة واحدة. تكرار الترتيب في مواضع أخرى يعطي تغطية جانبية. لاحظ أن طول الانتشار هنا مختلف. لا تفترض تساوي عمق الحساسية لمجرد أن المسافة داخل الزوج تساوي مترين في الحالتين.

### تجربة عددية قابلة للإعادة
نفترض خلفية ظاهرية قدرها 100 أوم·م. نقارن قراءتين مكررتين لكل ترتيب في مركز النطاق. نحسب المتوسط ثم فرق التكرار النسبي بقسمة الفرق المطلق على المتوسط وضربه في 100.
| المصفوفة | القراءتان بأوم·م | المتوسط | فرق التكرار |
| وينر ألفا | 80 و82 | 81 | 2.47% |
| ثنائي القطب | 52 و68 | 60 | 26.67% |
في الصف الأول الفرق 2 والمتوسط 81، أي 200 ÷ 81. في الثاني الفرق 16 والمتوسط 60. الانخفاض عن الخلفية أكبر في الثاني، لكن تكراره أضعف. هاتان القراءتان لا تكفيان لتقدير توزيع الخطأ. لا تحسب المؤشر إذا اقترب المتوسط من الصفر، وافحص القيم الموقعة منفردة.

### كيف نقرر؟
ابدأ بمقارنة مواضع تكرار الشذوذ على الخط. افحص إحداثيات الأقطاب وأي تغير في الظروف بين التكرارات. إذا بقي تشتت ثنائي القطب كبيرًا، أعط الأولوية للبيانات الأكثر ثباتًا في المقارنة الأولية. إذا تحسن التكرار، قارن قدرة النموذجين على فصل الحافتين بنفس شبكة التفسير ومعيار الخطأ. لا تستنتج نوع المادة أو وجود معدن محدد من مقدار الانخفاض وحده.

### تمرين وحل
أصبحت قراءتا ثنائي القطب 59 و61. هل تغير موقع الحافتين؟ المتوسط ما زال 60 وفرق التكرار أصبح 3.33%. تحسن الاتفاق عند نقطة واحدة فقط. تحديد الحافتين يتطلب قراءات موزعة على جانبي الهدف واختبار نموذج بديل. احتفظ بسجل القراءات الأصلية مع سبب استبعاد أي قراءة.

### سند المقارنة
قارن الباحثان عشر مصفوفات في خمسة نماذج اصطناعية. في تلك النماذج كان وينر ألفا أقل تأثرًا بالضوضاء من عدة بدائل، وأمكن لثنائي القطب إظهار تفاصيل أفضل مع حساسية أكبر للضوضاء. هذه النتيجة مشروطة بالنموذج. المثال العددي أعلاه مستقل عن بيانات الدراسة.`,
`## Array selection lab • Resolution and noise
! Educational simulation. The invented values below are neither field observations nor acceptance thresholds.

### Define the question
Can we distinguish both edges of a narrow zone from a broad gradual transition? Sketch a line across the expected strike. If strike is unknown, compare a crossing line before extrapolating one section. Record the expected width, depth, orientation, available line length and noise. The job title alone cannot supply these assumptions.

### Read the electrode diagram
| Order from left to right | Positions in metres | Geometry |
| Wenner alpha A ‒ M ‒ N ‒ B | 0, 2, 4, 6 | Three equal intervals |
| Dipole–dipole A ‒ B ‒‒ M ‒ N | 0, 2, 6, 8 | Two pairs with a 4 m inner gap |
A and B form the current pair. M and N form the potential pair. Each sketch represents one reading. Translating the geometry samples lateral changes. The spreads have different lengths. Equal 2 m pair spacing does not imply equal depth sensitivity.

### Reproducible numerical example
Assume an apparent background of 100 ohm metres. Repeat a reading near the centre for each array. Compute the mean, then multiply the absolute difference by 100 and divide by the mean.
| Array | Readings in ohm metres | Mean | Relative repeat difference |
| Wenner alpha | 80 and 82 | 81 | 2.47% |
| Dipole–dipole | 52 and 68 | 60 | 26.67% |
The first difference is 2, giving 200 divided by 81. The second is 16 over a mean of 60 before conversion to percent. The second pair shows a larger drop from background but poorer agreement. Two samples cannot establish an error distribution. Near zero mean, inspect signed readings individually instead of dividing.

### Decide what to compare
Check where the anomaly repeats along the line. Review electrode coordinates and conditions between repeats. If dipole–dipole remains unstable, prioritize repeatable data for the initial comparison. If agreement improves, compare edge separation using the same inversion mesh and error criterion. A drop alone cannot identify a specific material or mineral.

### Exercise and solution
A new dipole–dipole pair reads 59 and 61. Did the edges move? The mean remains 60 and the repeat difference falls to 3.33%. Only agreement at one point has improved. Locating edges requires observations on both flanks and testing an alternative model. Preserve the raw readings and record reasons for exclusions.

### Evidence
The authors compared ten arrays across five synthetic models. Within those trials Wenner alpha was relatively noise tolerant and dipole–dipole could recover finer detail at a cost in noise sensitivity. The result depends on the model. The worked numbers above are independent of the paper.`) + '\n\nT. Dahlin & B. Zhou (2004). A numerical comparison of 2D resistivity imaging with 10 electrode arrays. Geophysical Prospecting 52, 379–398. Abstract. https://doi.org/10.1111/j.1365-2478.2004.00423.x');
  return parts.join('\n\n');
};

window.ERT_BOOKS.lawsAcademic = function(ctx){
  const { T, S, spM, f } = ctx;
  const a = spM();
  return T(`## 1. معادلات المقاومة الكهربية والفيزياء الصخرية (Petrophysics & Archie's Law)
لا تقتصر الجيوفيزياء الكهربائية على حساب المقاومة الظاهرية فقط، بل تربط المقاومة بالمسامية والتشبع والملوحة عبر **قانون أرتشي (Archie's Law, 1942)** للصخور الخالية من الطين:
= ρ_t = a_A · ρ_w · φ^(−m) · S_w^(−n)
- **ρ_t:** المقاومة الحقيقية للطبقة الصخرية (Ω·m).
- **ρ_w:** مقاومة الماء المسامي داخل الصخر (Ω·m)؛ تنخفض بزيادة الأملاح المذابة TDS وبزيادة درجة الحرارة.
- **φ:** المسامية الفعالة (كسر عشري 0.01 – 0.45).
- **m:** أس التلاحم (Cementation exponent ≈ 1.3 للرمل المفكك، 1.8–2.2 للحجر الرملي والجيري).
- **S_w:** نسبة التشبع المائي (1.0 للطبقة المشبعة تماماً أسفل منسوب المياه)، و**n ≈ 2** أس التشبع.

### تصحيح الطين — نموذج Waxman-Smits
عند وجود معادن طينية (شحنة سطحية موجبة/سالبة عالية CEC) تضاف موصلية سطحية موازية للموصلية المسامية، مما يخفض المقاومة بشدة حتى لو كانت المياه عذبة. لذلك لا يُحكم على ملوحة البئر من انخفاض المقاومة وحده دون تفريق الطين عن الماء المالح عبر منحنى IP أو البيانات الجيولوجية.

### تصحيح درجة الحرارة لمقاومة المياه (Arps Formula)
= ρ_w(T₂) = ρ_w(T₁) · (T₁ + 21.5) / (T₂ + 21.5)    [°C]
ارتفاع حرارة المياه الجوفية بـ 10°C يخفض مقاومتها بنحو 22%، وهو أمر مهم في الآبار العميقة والينابيع الحارة.

@@PAGEBREAK@@
## 2. الاستقطاب المستحث في النطاق الزمني (Time-Domain IP & Chargeability)
عند حقن نبضة تيار ثنائية القطب (+I لفترة T_on، ثم قطع التيار OFF، ثم −I لفترة T_on):
- يلغي تبديل القطبية جهد الاستقطاب الذاتي الطبيعي للأرض (Self-Potential SP) والانجراف الخطي للأقطاب.
- في فترة السكون OFF ينخفض الجهد تدريجياً بدل الهبوط الفوري إذا وُجدت معادن كبريتيدية (بيريت، كالكوبيريت، جالينا، عروق ذهب كبريتيدية) أو طين غشائي:
= M = (1 / V_p) · ∫[t₁ → t₂] V_s(t) dt    [ms]
حيث **V_p** الجهد الأولي قبل القطع مباشرة، و**V_s(t)** الجهد الثانوي المضمحل بين الزمنين t₁ وt₂. وبالقسمة على زمن النافذة (t₂ − t₁) تصبح mV/V. هذا الإصدار لا يقيس IP؛ التفصيل في آخر قسم من كتيب المصفوفات.

## 3. معادلات الخط المنحني والضوضاء والتكديس ومعيار Nyquist
### أ. الخط المنحني بالمسافات الجيوديسية الفعلية
عند انحناء خط الأقطاب لتفادي عائق، يحسب البرنامج المسافة الحقيقية بين كل قطبين من إحداثياتهما الجغرافية (\`distanceLL\`، صيغة هافرساين/الكروية المحلية) ثم يعوض بها مباشرة في معادلة K العامة وفي تكامل العمق الوسيط. استخدام المسافة الخطية المستقيمة في خط منحني يسبب خطأً كبيراً في المقاومة الظاهرية قد يتجاوز 15–30%.

### ب. معادلة متوسط الخطأ النسبي (RMS Misfit) وتحسين الإشارة بالتكديس
= RMS% = √[ (1 / N) · Σ ((ρ_obs − ρ_pred) / ρ_obs)² ] × 100%
= σ_noise(stacked) = σ_noise(single) / √(N_stacks)
مضاعفة عدد التكرارات أربع مرات (Stack ×4) تخفض الضوضاء العشوائية إلى النصف تماماً، ورفعها إلى ×8 يخفضها إلى 35%.

### ج. معيار أخذ العينات المكاني (Spatial Nyquist Criterion)
لتمييز هدف عرضه الأفقي W على عمق Z، يجب ألا تتجاوز المسافة بين الأقطاب \`a\` ثلثي عرض الهدف:
= a_max ≤ W / 1.5    |    L_line ≥ Z_target / (z_e / L)

## 4. تطبيق عددي مباشر على مسافتك الحالية (a = ${f(a)} م)
| المصفوفة | K عند n=1 | K عند n=3 | K عند n=6 | ΔV عند n=1 (30 mA, 100 Ω·m)
| Wenner-Alpha | ${f(2*Math.PI*a, 1)} م | ${f(6*Math.PI*a, 1)} م | ${f(12*Math.PI*a, 1)} م | ${f(3000/(2*Math.PI*a), 2)} mV
| Wenner-Schlumberger | ${f(2*Math.PI*a, 1)} م | ${f(12*Math.PI*a, 1)} م | ${f(42*Math.PI*a, 1)} م | ${f(3000/(2*Math.PI*a), 2)} mV
| Dipole-Dipole | ${f(6*Math.PI*a, 1)} م | ${f(60*Math.PI*a, 1)} م | ${f(336*Math.PI*a, 1)} م | ${f(3000/(6*Math.PI*a), 2)} mV
| Pole-Dipole | ${f(4*Math.PI*a, 1)} م | ${f(24*Math.PI*a, 1)} م | ${f(84*Math.PI*a, 1)} م | ${f(3000/(4*Math.PI*a), 2)} mV
| Pole-Pole | ${f(2*Math.PI*a, 1)} م | ${f(6*Math.PI*a, 1)} م | ${f(12*Math.PI*a, 1)} م | ${f(3000/(2*Math.PI*a), 2)} mV`,
`## 1. Petrophysics & Archie's Law
Geophysical resistivity links electrical measurements to porosity, saturation, and pore-water salinity via **Archie's Law (1942)** in clay-free formations:
= ρ_t = a_A · ρ_w · φ^(−m) · S_w^(−n)
- **ρ_t:** True formation resistivity (Ω·m).
- **ρ_w:** Pore-water resistivity (Ω·m), decreasing with higher TDS salinity and higher temperature.
- **φ:** Effective porosity (fractional, 0.01–0.45).
- **m:** Cementation exponent (≈1.3 unconsolidated sand; 1.8–2.2 sandstone/limestone).
- **S_w:** Water saturation fraction (1.0 below the water table), with saturation exponent **n ≈ 2**.

### Clay Conductivity — Waxman-Smits Model
Clay minerals contribute parallel surface electrical conduction due to high cation-exchange capacity (CEC), lowering bulk resistivity even with fresh water. Low resistivity alone therefore never distinguishes saline aquifers from clay without IP data or borehole/geological context.

### Temperature Correction (Arps Formula)
= ρ_w(T₂) = ρ_w(T₁) · (T₁ + 21.5) / (T₂ + 21.5)    [°C]
A 10 °C rise in aquifer temperature reduces water resistivity by roughly 22%.

@@PAGEBREAK@@
## 2. Time-Domain Induced Polarization (IP) & Chargeability
Bipolar current cycles (+I for T_on, OFF window, −I for T_on) automatically cancel natural earth Self-Potential (SP) and linear electrode drift. During the OFF window, disseminated sulfides (pyrite, chalcopyrite, galena, mineralized quartz veins) or membrane clays sustain a measurable secondary decay voltage:
= M = (1 / V_p) · ∫[t₁ → t₂] V_s(t) dt    [ms]
Divided by the length of the window (t₂ − t₁) it becomes mV/V. This version does not measure IP; more in the last section of the arrays chapter.

## 3. Bent-Line Geodesic K, Stacking Noise Law & Spatial Nyquist
- **Bent-Line Correction:** Inter-electrode distances on curved lines are calculated directly from true geographic coordinates (\`distanceLL\`) inside both K and the median-depth integral.
- **Stacking & Misfit:**
= RMS% = √[ (1 / N) · Σ ((ρ_obs − ρ_pred) / ρ_obs)² ] × 100%
= σ_noise(stacked) = σ_noise(single) / √(N_stacks)
- **Spatial Sampling:** Keep electrode spacing \`a ≤ W / 1.5\` to laterally resolve a target of width W.

## 4. Worked Numerical Table for Current Spacing (a = ${f(a)} m)
| Scientific Array | K at n=1 | K at n=3 | K at n=6 | ΔV at n=1 (30 mA, 100 Ω·m)
| Wenner-Alpha | ${f(2*Math.PI*a, 1)} m | ${f(6*Math.PI*a, 1)} m | ${f(12*Math.PI*a, 1)} m | ${f(3000/(2*Math.PI*a), 2)} mV
| Wenner-Schlumberger | ${f(2*Math.PI*a, 1)} m | ${f(12*Math.PI*a, 1)} m | ${f(42*Math.PI*a, 1)} m | ${f(3000/(2*Math.PI*a), 2)} mV
| Dipole-Dipole | ${f(6*Math.PI*a, 1)} m | ${f(60*Math.PI*a, 1)} m | ${f(336*Math.PI*a, 1)} m | ${f(3000/(6*Math.PI*a), 2)} mV
| Pole-Dipole | ${f(4*Math.PI*a, 1)} m | ${f(24*Math.PI*a, 1)} m | ${f(84*Math.PI*a, 1)} m | ${f(3000/(4*Math.PI*a), 2)} mV
| Pole-Pole | ${f(2*Math.PI*a, 1)} m | ${f(6*Math.PI*a, 1)} m | ${f(12*Math.PI*a, 1)} m | ${f(3000/(2*Math.PI*a), 2)} mV`);
};

window.ERT_BOOKS.analysisAcademic = function(ctx){
  const { T } = ctx;
  return T(`## 1. الفرق الجوهري بين شبه المقطع (Pseudosection) والنموذج المعكوس (Inverted Model)
! تنبيه علمي حاسم: شبه المقطع يرسم المقاومة الظاهرية ρₐ عند موضع هندسي تقريبي، ويشوّه شكل الأجسام (مثلاً يظهر الجسم الصغير كشكل «بنطلون مقلوب» في Dipole-Dipole). أما **العكس الرياضي الحقيقي (Inversion)** فيُجرى في برامج **RES2DINV** و**RES3DINV** لإيجاد توزيع المقاومة الحقيقية ρ(x,z) التي تفسر القراءات بأقل خطأ RMS. هذا الإصدار يعرض محاكاة من نموذج أرضي ولا يجري عكساً رياضياً كاملاً.

## 2. جدول النطاقات الجيولوجية المرجعية (إرشادي وليس قاطعاً دون جيولوجيا الموقع)
| المادة أو البنية الجيولوجية | نطاق المقاومة النموذجي (Ω·m) | استجابة IP المتوقعة | ملاحظة التفسير العلمي
| ماء البحر / طبقة ماؤها مالح | 0.2 / نحو 5 | منخفضة جداً | تتداخل رقمياً مع الخامات الموصلة الكثيفة
| طين / مارل | 1 – 20 (في مواقع مصرية حتى 40) | منخفضة إلى متوسطة | انخفاض المقاومة لا يعني ماءً صالحاً للشرب
| رمل مشبع بالماء | 20 – 200 | منخفضة | يتداخل مع الطين الرملي؛ يُؤكَّد ببئر مجاورة ومنحنى VES
| رمل أو حصى جاف | 50 – 2,000 | منخفضة | تعتمد بشدة على الرطوبة الموسمية
| حجر جيري مسامي / متشقق فيه ماء | 100 – 1,000 / 11 – 93 | منخفضة | تنخفض المقاومة داخل الشقوق المبللة
| حجر جيري مصمت / صخور نارية ومتحولة | 1,000 – 1,000,000 / 50 – 1,000,000 | منخفضة (مرتفعة مع الكبريتيدات) | يتشابه الصخر الجاف الصلد رقمياً مع الفراغ الهوائي
| فراغ هوائي جاف / كهف / نفق مفرغ | الهواء لا يوصل؛ في المقطع يظهر أقل كثيرًا (كهف قرب القطامية: أكثر من 830) | معدومة | إذا امتلأ الفراغ بالماء أو الطين تنقلب مقاومته لمنخفضة جداً
| كبريتيدات كتلية / منتشرة | أقل من 1 للمعدن نفسه / مثل الصخر حولها أو أعلى | مرتفعة جداً (بطء اضمحلال) | اجتماع شذوذ المقاومة مع شذوذ IP دليل أقوى من أحدهما، ولا يثبت الذهب: البيريت بلا ذهب والجرافيت يعطيان IP أيضًا
المصادر: US EPA (CLU-IN) للطين والرمل والحجر الجيري والصخور؛ Loke (2015) لماء البحر والكبريتيدات؛ Zarif وآخرون (2022) وAmmar وKamal (2018) للمواقع المصرية؛ El-Qady وآخرون (2005) للكهف. عمود IP وصف عام. الحدود تتداخل، وقد تخرج أرض حقيقية عنها. الخطوات العملية لكل مجال في دليل العمل الحقلي، الفصل 5.

@@PAGEBREAK@@
## 3. ظاهرتا التكافؤ (Equivalence) والإخفاء (Suppression) والتأثيرات الجانبية 3D
- **مبدأ التكافؤ (Dar Zarrouk Parameters):** في الطبقات الأفقية الرقيقة، قد تنتج طبقة موصلة سمكها h ومقاومتها ρ نفس منحنى القياس لطبقة أخرى لها نفس الموصلية الطولية \`S = h / ρ\`. وبالمثل للطبقة المقاومة العازلة بنفس المقاومة العرضية \`T = h · ρ\`. لا يُكسر التكافؤ إلا بمعرفة سُمك طبقة واحدة من بئر أو حفر اختباري.
- **الإخفاء (Suppression):** الطبقة الرقيقة جداً مقارنة بعمقها (مثلاً سمك 1 م على عمق 25 م) قد لا تظهر بوضوح في القياس السطحي.
- **التأثيرات الجانبية ثلاثية الأبعاد (3D Off-Line Artifacts):** وجود صخرة ضخمة أو جدار أو كهف بجانب الخط (وليس تحته) قد يُسقط شذوذاً وهمياً في المقطع ثنائي الأبعاد 2D. الحل العلمي الوحيد هو تنفيذ **خط متعامد** أو **مسح مربع 3D**.

## 4. المنهج العلمي المنضبط للتفسير قبل أي قرار حفر
1. افحص جودة البيانات أولاً: استبعد الأقطاب الحمراء وقراءات الضوضاء العالية وراجع Reciprocal QC.
2. قارن المقطع مع جيولوجيا السطح والآبار والمكاشف الصخرية القريبة (اللون وحده لا يثبت وجود ذهب أو مياه أو آثار).
3. صدّر الملف إلى RES2DINV وجرّب كلاً من العكس السلس L2 والعكس الحاد L1 Robust وراقب خريطة الحساسية DOI.
4. أكّد كل شذوذ مهم بخط متعامد 90° أو بمسح مربع 3D قبل تحديد نقطة الحفر.`,
`## 1. Pseudosection vs. True Inverted Resistivity Model
! Crucial Scientific Note: A pseudosection plots apparent resistivity ρₐ at an approximate geometric coordinate and distorts subsurface shapes (e.g., inverted-pant-leg artifacts in Dipole-Dipole). True mathematical **inversion** must be performed in **RES2DINV** or **RES3DINV** to solve true resistivity ρ(x,z) minimizing RMS misfit. This release simulates a synthetic ground model and does not perform full mathematical inversion.

## 2. Reference Geological Resistivity Ranges (Indicative Only — Requires Site Geology)
| Geological Material / Structure | Typical Resistivity (Ω·m) | Expected IP Response | Scientific Interpretation Note
| Seawater / layer with saline water | 0.2 / about 5 | Very Low | Overlaps numerically with massive sulfides
| Clay / Marl | 1 – 20 (up to 40 at Egyptian sites) | Low to Moderate | Low resistivity does not guarantee potable water
| Sand saturated with water | 20 – 200 | Low | Overlaps with sandy clay; confirm with a nearby well and the VES curve
| Dry sand or gravel | 50 – 2,000 | Low | Strongly sensitive to seasonal moisture
| Porous limestone / fractured with water | 100 – 1,000 / 11 – 93 | Low | Resistivity drops inside wet fracture zones
| Dense limestone / igneous and metamorphic rocks | 1,000 – 1,000,000 / 50 – 1,000,000 | Low (High if sulfide-bearing) | Massive dry rock overlaps numerically with air voids
| Air-filled dry cavity / cave / tunnel | Air does not conduct; in a section it appears much lower (a cave near Kattamya, Cairo: over 830) | Near Zero | Water- or clay-filled cavities invert to very low resistivity
| Massive / scattered sulfides | below 1 for the mineral itself / as the rock around them, or higher | Very High (Slow decay) | Resistivity and IP anomalies together are stronger evidence than one alone, but do not prove gold: barren pyrite and graphite give IP too
Sources: US EPA (CLU-IN) for clay, sand, limestone and rocks; Loke (2015) for seawater and sulfides; Zarif and others (2022) and Ammar and Kamal (2018) for the Egyptian sites; El-Qady and others (2005) for the cave. The IP column is a general description. The ranges overlap, and real ground may fall outside them. The practical steps for each field of work are in the field manual, chapter 5.

@@PAGEBREAK@@
## 3. Equivalence, Suppression & 3D Off-Line Artifacts
- **Equivalence (Dar Zarrouk):** Thin conductive layers with identical longitudinal conductance \`S = h / ρ\`, or resistive layers with identical transverse resistance \`T = h · ρ\`, produce nearly indistinguishable curves unless constrained by a borehole.
- **Suppression:** A thin target buried much deeper than its thickness (e.g., 1 m thick at 25 m depth) may fall below surface resolution.
- **3D Off-Line Artifacts:** Large structures beside (rather than beneath) a 2D line project phantom anomalies into the 2D section. Always confirm key targets with an **orthogonal cross-line** or **3D Square Survey**.

## 4. Disciplined Interpretation Workflow Before Drilling
1. Audit data quality first: verify contact resistance, remove noisy outliers, and review Reciprocal QC.
2. Integrate surface geology, outcrops, and nearby borehole logs (color alone never proves gold, water, or cavities).
3. Invert in RES2DINV comparing L2 Smooth vs. L1 Robust models and inspect the DOI sensitivity map.
4. Confirm every critical target with a perpendicular line or 3D Square Survey prior to excavation.`);
};

window.ERT_BOOKS.fieldAcademic = function(ctx){
  const { T, fieldTable, twinTable, firstTable, stakeErrTable } = ctx;
  return T(`## 1. استطلاع الموقع وتجنب مصادر التشويش الثقافي (Cultural Noise)
قبل فرد الكابلات، امسح المنطقة بصرياً لتحديد مصادر التشويش:
- **خطوط الضغط العالي وأبراج الكهرباء:** ابتعد عنها قدر الإمكان أو وجّه خط المسح متعامداً عليها مع ضبط \`T_on = 1000 ms\` وتكديس \`×4–×8\`.
- **الأنابيب المعدنية والأسوار الحديدية المدفونة:** تخلق مساراً قصيراً للتيار (Short-circuit) وتشوّه المقطع بشدة؛ مرّ عمودياً فوق الأنبوب لا موازياً له، وسجّل موقعه في الملاحظات الميدانية.
- **التربة المتشققة والجافة جداً:** خطّط لجلب كمية كافية من الماء والملح أو طين البنتونيت.

## 2. فن غرس الأقطاب وخفض مقاومة التلامس (Contact Resistance Engineering)
| نوع التربة | طريقة الغرس المثلى | خفض المقاومة
| طمي أو تربة زراعية رطبة | غرس 20 سم مباشرة | مقاومة طبيعية ممتازة (< 0.5 – 1.5 kΩ)
| رمل صحراوي جاف | غرس 30–35 سم + 0.5 لتر ماء مملح (30 جم ملح/لتر) + انتظار 5 دقائق | يخفض Rc من >15 kΩ إلى < 2 kΩ
| صخر جيري أو جرانيت مكشوف | حفر ثقب صغير أو استخدام إسفنجة/طين بنتونيت مبلل بمحلول ملحي + وضع صخرة للتثبيت | يضمن اتصالاً مستقراً دون قفزات ضوضاء
| تربة حصوية مفككة | غرس وتدين متوازيين على بعد 15 سم وربطهما معاً بنفس مشبك الكابل | يخفض مقاومة التلامس إلى النصف
مع مسافة صغيرة بين الأقطاب، الغرس العميق يغيّر القراءة نفسها: انظر الجدول في الفصل 6.

@@PAGEBREAK@@
## 3. قواعد نشر الأقطاب البعيدة (Remote Electrodes) في Pole-Dipole وPole-Pole
- **في Pole-Dipole:** القطب البعيد **B** يوضع عمودياً على منتصف خط المسح بمسافة لا تقل عن **5 أمثال** أكبر مسافة A–M (مثلاً لخط 100 م يُبعد B مسافة 500 م)، وفي تربة رطبة جيدة التلامس (< 1 kΩ).
- **في Pole-Pole:** القطبان البعيدان **B** و**N** يوضعان في **جهتين متعاكستين** بعيداً عن الخط. على **20 مثل** أطول مسافة بين A وM يكون الخطأ نحو **7.5%** في أطول قراءة، وعلى **30 مثلًا** نحو **5%**. يختفي الخطأ إذا حُسب K من المواقع الحقيقية للقطبين، مع تجنب تقاطع سلك التيار B مع سلك الجهد N لمنع الاقتران الكهرومغناطيسي (EM Coupling).

## 4. الطبوغرافيا والمناخ وسلامة الفريق الميداني
- **الطبوغرافيا:** من ميل 10 درجات سجّل ارتفاع كل قطب (ميزان قامة أو RTK GPS أو ميل الهاتف) في صفحة «المنحدرات والارتفاعات». السطح وحده يصنع شذوذًا كاذبًا، واتجاهه يختلف من مصفوفة لأخرى. التفاصيل في الفصل 7.
- **الطقس والرعد:** أوقف المسح فوراً وافصل الكابلات عند اقتراب عاصفة رعدية؛ كابلات الأقطاب الطويلة تعمل كموصلات صواعق خطيرة.
- **التوثيق الميداني:** التقط صورة للخط واحفظ دبابيس GPS للقطب الأول والأخير ولكل عائق أو معلم سطحي.

@@PAGEBREAK@@
## 5. دليل لكل مجال: ذهب وكوارتز، فراغات، مياه جوفية، تعدين
! المقاومة لا تسمي المادة. المقطع يقول أين تختلف الأرض، والعينة أو البئر تقول ما هي.
### مادتان مختلفتان والقراءات نفسها
كل صف أرضان مختلفتان، حُسبت لهما قراءات 16 قطبًا كل 5 أمتار بمصفوفة Full Matrix. الأرقام بجانب المواد أوم·متر، والعمق بالمتر من أعلى الجسم إلى أسفله:
| الأرض الأولى | عمقها | الأرض الثانية | عمقها | متوسط الفرق (RMS) | أكبر فرق
${twinTable()}
متوسط الفرق أصغر من خطأ قياس 3%، والأرض الحقيقية أقل انتظامًا من هذا المثال، فلا يُعتمد على المسح وحده للتفريق بين الأرضين. يكفي أن يتغير سمك الجسم ليأخذ مكان مادة أخرى. لذلك يحتاج كل مجال إلى دليل ثانٍ غير المقاومة.
### المصفوفة والمسافة والخطوط
32 قطبًا، بأعماق أزرار التخصصات وعرض مفترض للهدف. النسبة هي ما يعود من الهدف بعد المعالجة، كما في كتاب المصفوفات:
| الهدف | منتصفه وعرضه (م) | المصفوفة | البديل | المسافة (م) | طول الخط (م) | أكبر بعد بين الخطوط (م)
${fieldTable()}
- **بعد الخطوط:** لا يزيد على مثلي المسافة بين الأقطاب إذا أردت مجسمًا 3D (Loke 2015).
- **عدد الخطوط** = الطول الذي تريد تغطيته ÷ البعد بينها + 1، ولا يقل عن ثلاثة خطوط متوازية: الجسم الذي يظهر في خط واحد قد يكون بجانبه لا تحته.
- **الاتجاه:** الخطوط عمودية على العرق أو الصدع، وخط متعامد فوق كل هدف مهم.
- الفروق الأقل من 3 نقاط بين مصفوفتين تساوٍ. Pole-Dipole تصل إلى العمق نفسه بخط أقصر، وتحتاج إلى قطب بعيد.
### ذهب وكوارتز
- **ما نبحث عنه:** عرق الكوارتز أو نطاق التغير حوله، لا الذهب نفسه.
- **قيم منشورة:** عرق ذهب في البرازيل ظهر أعلى من 1,000 أوم·متر مع IP أعلى من 30 mV/V (Moreira 2016). وفي موقع برازيلي آخر الصخر نفسه من 1,100 إلى 9,000، والتمعدن قد يكون أعلى أو أقل منه حسب الكبريتيدات والمسام (Seimetz 2023).
- **مثال خطوط:** ثلاثة خطوط متوازية كل 10 أمتار، والأقطاب كل 5، وDipole-Dipole (Moreira 2016).
- **ما يخدع:** عرق كوارتز بلا ذهب، وسد ناري، وشق جاف، وصخر سليم وسط صخر متحلل. في الموقع الأول ظهر جسم ثانٍ مشابه ولم يجد الفحص الحقلي ما يؤكده.
- **ما يؤكد:** خريطة جيولوجية، وIP بجهاز يقيسه، ثم خندق أو بئر وتحليل عينة.
### فراغات وكهوف
- **ما نبحث عنه:** فراغ جاف مقاومته أعلى من الصخر، أو مملوء بماء أو طين مقاومته أقل منه.
- **قيم منشورة:** قرب القطامية شرق القاهرة أرض من 19 إلى 40 أوم·متر، وفوق الكهف أكثر من 830 (El-Qady 2005). وفي كهف مملوء بالماء استُخدم للماء 10 وللحجر الجيري من 500 إلى 100,000 (Negri 2025).
- **ما يخدع:** كتلة صخر مصمت وسط أرض ألين تشبه الفراغ. والشقوق حول الكهف تجعله يبدو أكبر. والكهف المملوء بالماء قد يظهر أعمق أو أكبر من حقيقته، أو أصغر إذا كان فوقه هواء.
- **ما يؤكد:** رادار أرضي GPR أو جاذبية دقيقة، ثم ثقب استكشافي. **لا تقل إن الأرض آمنة لأن المقطع لم يُظهر فراغًا:** الفراغ الصغير بالنسبة إلى عمقه لا يظهر.
### مياه جوفية
- **ما نبحث عنه:** طبقة مشبعة، سمكها وعمقها. تعطي المقاومة ملوحة تقريبية فقط، لا صلاحية الماء للشرب.
- **قيم منشورة من مصر:** في وادي النطرون حجر رملي مشبع من 130 إلى 150 أوم·متر، وخزان من رمل وطين من 12 إلى 15، وطين من 1 إلى 15، وماء مالح نحو 5 (Zarif 2022). وشرق بني سويف حجر جيري متشقق ماؤه مائل للملوحة من 11 إلى 93، وطين من 2 إلى 40 (Ammar 2018).
- **فلا يوجد رقم واحد للماء:** الحجر الرملي المشبع في موقع أعلى مقاومة من الحجر الجيري المشبع في آخر.
- **ما يخدع:** الطين يشبه الماء. وفي طبقة رقيقة لا يعرف المسح إلا السمك ÷ المقاومة (التكافؤ)، فلا يُحسب سمك الخزان دون بئر.
- **ما يؤكد:** قياس بجانب بئر معروفة أولًا لمعرفة قيمة كل طبقة هناك (هذا ما فعلته الدراستان)، ثم بئر اختبار وتحليل ماء.
### تعدين
- **ما نبحث عنه:** جسم موصل إذا كانت الكبريتيدات متصلة، أو أثر IP فقط إذا كانت منتشرة.
- **قيم منشورة:** معادن الكبريتيد الفلزية أقل من 1 أوم·متر عادة، والجرافيت منخفض أيضًا (Loke 2015). الكبريتيدات المنتشرة قد لا تغير المقاومة أبدًا.
- **ما يخدع:** الطين، والصدع المبلل، والماء المالح، والجرافيت، وماسورة أو سور معدني.
- **ما يؤكد:** IP بجهاز يقيسه (هذا الإصدار لا يقيسه)، ومغناطيسية لبعض الخامات، ثم حفر وتحليل. IP لا يفرق بين كبريتيد فيه ذهب وآخر بلا ذهب.
! الأهداف التي يعرضها البرنامج محاكاة من أرض افتراضية، وليست نتائج ميدانية.
حدود الحساب: أرض بسيطة، وأجسام ممتدة عموديًا على الخط، وسطح مستوٍ. أعماق الجدول وعروضه أمثلة. لم يُجرّب شيء على أرض حقيقية.
المصادر: Loke (2015)، الأقسام 1.2 و8.2 و8.5؛ US EPA (CLU-IN)؛ Moreira وآخرون (2016)؛ Seimetz وآخرون (2023)؛ El-Qady وآخرون (2005)؛ Negri وBarbolla (2025)؛ Zarif وآخرون (2022)؛ Ammar وKamal (2018).

@@PAGEBREAK@@
## 6. التجربة الميدانية الأولى: خطة آمنة
! للدراسة فقط. الجهاز لم يُصنع بعد، وهذا البرنامج لا يشغّل أي خرج. لا تبدأ أي خطوة فيها تيار قبل موافقة مكتوبة من مهندس سلامة كهربائية مؤهل على الجهاز وعلى هذه الخطة.
### لماذا لا نعتبر 60 أو 120 فولت آمنة؟
مقاومة الجلد المبلل قد تنزل إلى نحو 1,000 أوم. بقانون أوم، 60 فولت تمرر نحو 60 مللي أمبير، و120 فولت تصل إلى حد الجهاز نفسه (100 مللي أمبير). والمنشور في تدريب السلامة أن التيار من 50 إلى 150 مللي أمبير لمدة ثانية قد يوقف التنفس وقد يقتل (eLCOSH 2002). الصفحة لا تفرق بين التيار المستمر والمتردد؛ هذا سؤال لمهندس السلامة.
### قبل الخروج إلى الموقع
- موافقة مهندس السلامة، وإذن صاحب الأرض، وخرائط الكهرباء والغاز والمياه تحت الأرض. لا تُغرس أوتاد فوق مرفق غير معروف مكانه.
- شخصان على الأقل: واحد عند الجهاز وواحد يراقب الخط، وبينهما كلمة متفق عليها. لا حقن قبل أن يؤكد المراقب أن الجميع بعيدون عن الأقطاب.
- زر الطوارئ مجرَّب، والكابلات بلا جرح في العزل، وحذاء وقفاز عازلان.
- ورقة مكتوب فيها القراءات المتوقعة، قبل القياس لا بعده.
### الترتيب: لا تنتقل إلى مرحلة قبل نجاح السابقة
| المرحلة | ماذا نفعل | متى تنجح
| 1. طاولة، بلا أرض | نقيس مقاومات معروفة القيمة بدل الأرض | الفرق عن القيمة المعروفة لا يزيد على 5% (ASTM G57)؛ وبعض الجهات تقبل 10%
| 2. خط قصير، 4 أقطاب | أرض مفتوحة بلا معدن. تكرار، ثم قياس متبادل، ثم عكس A مع B وM مع N | القراءات الثلاث متفقة في حدود خطأ الأزواج، ولا قراءة سالبة
| 3. خط كامل، 16 قطبًا | المكان نفسه. تلامس كل وتد، ثم المسح مرتين | المسحان متفقان، ونموذج الخطأ من الأزواج معروف
| 4. مكان معروف | خط فوق الجسم المعروف، وخط مثله بعيد عنه | الجسم يظهر في مكانه في الأول، ولا يظهر شيء مثله في الثاني
**المقاومات على الطاولة:** في أرض 100 أوم·متر ومسافة 2 متر، قراءات 16 قطبًا بمصفوفة Full Matrix مقاومتها من 0.012 إلى 8 أوم. فالمقاومة الكبيرة (200 أوم أو أكثر) وحدها لا تختبر المدى الذي نعمل فيه؛ نحتاج أيضًا إلى مقاومات أقل من 1 أوم، بأربعة أسلاك.
### اختيار المكان المعروف
الأفضل مكانان: بئر معروفة الطبقات، وعبّارة أو نفق صرف فارغ معروف العمق، بإذن صاحبه. لا تختر خط غاز أو كهرباء. الجدول: أكبر تغير في أي قراءة بسبب جسم عرضه وارتفاعه مسافة واحدة بين الأقطاب، في أرض 100 أوم·متر و16 قطبًا:
| عمق أعلى الجسم (بالمسافة) | فراغ طويل، Dipole-Dipole | فراغ طويل، Wenner-Alpha | فراغ قصير، Dipole-Dipole | معدن طويل، Dipole-Dipole | معدن قصير، Dipole-Dipole
${firstTable()}
- «طويل» = يمتد عموديًا على الخط، مثل نفق. «قصير» = مثل كرة أو برميل.
- **الجسم القصير أضعف بكثير.** برميل مدفون هدف أول سيئ، ونفق يعبر الخط هدف جيد.
- اختر جسمًا أعلاه لا ينزل عن مسافة واحدة بين الأقطاب، وتغيره المتوقع أكبر من ثلاثة أمثال خطأ الأزواج (هذا الحد اختيارنا).
- **بجانب البئر:** لا تنتظر تطابقًا كاملًا. في اختبارنا على طبقتين وجدت المعالجة الحد عند 1.6 إلى 2.0 مسافة وحقيقته 1.5.
- **مثال منشور:** في موقع اختبار بجامعة أحمدو بللو في نيجيريا، بخط 42 مترًا ومسافة متر، ظهرت براميل مدفونة أعمق نحو متر، ولم يظهر محرك سيارة على 1.2 متر، وظهر جسم بلاستيك على 0.6 وحقيقته 0.8 (Alao 2024). وحسابنا التقريبي لبرميل واحد أعلاه على متر يعطي تغيرًا نحو 4% فقط، أضعف مما يوحي به البحث، ولم نعرف السبب.
### عمق الوتد مع المسافات الصغيرة
البرنامج يحسب الوتد نقطة على السطح. الغرس العميق يخفض القراءة. في كل خانة: Dipole-Dipole عند n = 1، ثم Wenner-Alpha:
| عمق الغرس (سم) | المسافة 1 م | المسافة 2 م | المسافة 5 م
${stakeErrTable()}
القاعدة المنشورة: لا يزيد عمق الغرس على 5% من المسافة (ASTM G57)، أي 5 سم لمسافة متر. إن احتاج التلامس إلى غرس أعمق، فكبّر المسافة أو بلّل الأرض.
### توقف فورًا إذا
- اقترب شخص أو حيوان من الخط، أو غاب المراقب عن مكانه.
- سمعت رعدًا أو بدأ المطر. افصل الكابلات دون لمس معدن مكشوف، بعد إيقاف الخرج.
- شعر أحد بوخز، مهما كان خفيفًا. لا يُعاد التشغيل قبل أن يفحصه مهندس السلامة.
- ظهر جرح في كابل، أو سقط وتد، أو قفز التيار، أو ظهر قفل عطل. القفل لا يُفك قبل معرفة السبب.
لا تلمس وتدًا أو تنقله إلا بعد إيقاف الخرج وضغط زر الطوارئ وتأكيد ذلك بالكلام.
### متى تُرفض القراءة
| العلامة | السبب الأقرب | ماذا نفعل
| فرق المتبادل أكبر من 10% (حد البداية؛ المنشور من 5 إلى 20%) | تلامس أو إشارة ضعيفة | أصلح التلامس، زد التكرار، ثم أعد؛ وإن بقي تُستبعد
| الجهد أقل من عشرة أمثال تشويش الموقع | إشارة ضعيفة | مسافة أكبر بين M وN أو مصفوفة أقوى
| قراءة سالبة | وصلة معكوسة أو تلامس سيئ أو معدن مدفون | افحص الوصلات أولًا؛ لا تحذف الإشارة السالبة وتكمل
| التيار تغير أثناء القياس | وتد يجف أو سلك مفكوك | تُرفض دائمًا
| كل قراءات وتد واحد شاذة | مكان الوتد أو تلامسه | قس مكانه؛ التكرار والمتبادل لا يكشفان خطأ المكان
الحد 10% والعشرة أمثال اختيارنا للبداية، ويتغيران بعد معرفة تشويش الموقع. لا تُمسح القراءة المرفوضة: تُحفظ ومعها السبب.
**لا تُعد القراءة لأنها لا توافق التوقع.** إذا خالف المقطع ما نعرفه تحت الأرض ونجحت كل الفحوص، فالنتيجة أن الطريقة أو الجهاز لم ينجح هنا، ويُكتب ذلك.
### ورقة التجربة
| البند | يُكتب في الموقع
| التاريخ والمكان والطقس وآخر مطر | ........................
| اسم من يشغّل ومن يراقب | ........................
| الجسم المعروف: عمقه وعرضه ومصدر المعلومة | ........................
| المصفوفة والمسافة وعمق الغرس | ........................
| الجهد والتيار وعدد التكرارات | ........................
| تلامس كل وتد | ........................
| خطأ الأزواج a وb | ........................
| القراءات المرفوضة وسببها | ........................
| المتوقع، ثم المقيس | ........................
| القرار: نجحت، أو لم تنجح، أو تُعاد ولماذا | ........................
حدود الحساب: أرض متجانسة، وسطح مستوٍ، والجسم القصير محسوب بتقريب الكرة. أرقام الجسم الطويل قد تتغير بنحو الثلث مع دقة حدوده. لم يُجرّب شيء من هذا على أرض أو جهاز حقيقي.
المصادر: eLCOSH (2002)؛ ABEM Terrameter LS 2؛ AGI؛ جامعة أوكلاند (2010)؛ ASTM G57؛ Louisiana DOTD TR 429؛ Alao وآخرون (2024).

@@PAGEBREAK@@
## 7. المسح على المنحدرات والتباب
! كل الأرقام هنا محسوبة لأرض متجانسة. المنحدر الحقيقي يحتاج قياس ارتفاعاته.
### الفكرة في سطرين
قوانين المصفوفات مكتوبة لأرض مستوية. على المنحدر يتجمع التيار أو ينتشر حسب شكل السطح، فتتغير القراءة والأرض لم تتغير.
@<svg class="lib-svg" style="height:auto;width:100%;max-width:640px" viewBox="0 0 640 210" role="img" aria-label="قطاع منحدر"><path d="M0 60H190C250 60 270 150 340 150H640V210H0Z" fill="#a07a4c"/><path d="M0 60H190C250 60 270 150 340 150H640" fill="none" stroke="#5b3f22" stroke-width="3"/><g fill="#e5b93c" stroke="#5b3f22"><circle cx="40" cy="54" r="6"/><circle cx="100" cy="54" r="6"/><circle cx="160" cy="54" r="6"/><circle cx="216" cy="63" r="6"/><circle cx="253" cy="96" r="6"/><circle cx="292" cy="130" r="6"/><circle cx="345" cy="144" r="6"/><circle cx="405" cy="144" r="6"/><circle cx="465" cy="144" r="6"/></g><path d="M253 96L292 130" stroke="#22c55e" stroke-width="4"/><path d="M253 180H292M253 176v8M292 176v8" stroke="#38bdf8" stroke-width="3"/><g font-size="15" font-weight="700" text-anchor="middle"><text x="160" y="30" fill="#f87171">القراءة أعلى</text><text x="420" y="122" fill="#60a5fa">القراءة أقل</text><text x="330" y="100" fill="#4ade80">a</text><text x="272" y="202" fill="#fff">a·cos</text><text x="540" y="186" fill="#fff">العمق عمودي على السطح</text></g></svg>
### القوانين الستة
1. **ميل واحد منتظم:** لا تغيير. مهما كان الميل، القوانين صحيحة إذا قيست المسافة \`a\` على سطح الأرض.
2. **المسافة الأفقية:** \`√(a² − Δh²)\`، وهي \`a × cos\` زاوية الميل. على ميل 20 درجة كل 5 أمتار على الأرض تساوي 4.70 متر على الخريطة.
3. **تغيّر الميل هو المهم، لا الميل نفسه.** القمة والوادي والحافة هي التي تغير القراءة.
4. **أسفل المنحدر أقل، وعند قمته أعلى.** الأثر مهم من 10 درجات، إذا كان المنحدر بطول ثنائي القطب أو أكثر (Fox وآخرون 1980).
5. **التصحيح:** \`ρ = K × V / I ÷ T\`، حيث T ما كانت ستقرؤه أرض متجانسة مقاومتها 1 بالسطح نفسه والأقطاب نفسها. البرنامج يحسب T لكل قراءة.
6. **العمق** عمودي على سطح الأرض.
### كم يغيّر السطح القراءة؟
16 قطبًا كل 5 أمتار. الرقم هو القراءة على القيمة الحقيقية، من أقل قراءة إلى أعلاها، وكل المستويات حتى n = 6:
| السطح | أكبر ميل | Wenner-Alpha | Wenner-Schlumberger | Dipole-Dipole
| تبة | 10° | \`0.87 – 1.02\` | \`0.89 – 1.02\` | \`0.95 – 1.19\`
| تبة | 20° | \`0.76 – 1.03\` | \`0.80 – 1.03\` | \`0.91 – 1.42\`
| تبة | 30° | \`0.67 – 1.08\` | \`0.71 – 1.09\` | \`0.86 – 1.71\`
| وادٍ | 10° | \`0.98 – 1.13\` | \`0.98 – 1.10\` | \`0.84 – 1.04\`
| وادٍ | 20° | \`0.97 – 1.26\` | \`0.97 – 1.20\` | \`0.70 – 1.07\`
| وادٍ | 30° | \`0.95 – 1.36\` | \`0.95 – 1.27\` | \`0.59 – 1.08\`
| منحدر بين سطحين | 10° | \`0.93 – 1.07\` | \`0.90 – 1.10\` | \`0.86 – 1.16\`
| منحدر بين سطحين | 20° | \`0.86 – 1.15\` | \`0.81 – 1.21\` | \`0.74 – 1.33\`
| منحدر بين سطحين | 30° | \`0.80 – 1.22\` | \`0.73 – 1.29\` | \`0.64 – 1.53\`
- **المصفوفة تقلب الاتجاه:** على تبة 20 درجة، في أطول مسافات Wenner-Alpha تنزل القراءة تحت القمة إلى 0.83، وفي Dipole-Dipole عند n = 4 ترتفع إلى 1.23. لذلك «القمة تبدو مقاومة» صحيحة مع Dipole-Dipole فقط.
- **Dipole-Dipole أكثرها تأثرًا** في هذه الأمثلة. زر «أي مصفوفة أقل تأثرًا؟» يقارن على سطحك أنت.
### خط موازٍ للمنحدر
الخط كله على ارتفاع واحد، قريب من حافة القمة. أكبر قراءة مع Wenner-Alpha، 16 قطبًا كل 5 أمتار، ومنحدر ارتفاعه 20 مترًا:
| بعد الخط عن الحافة (× المسافة a) | ميل 20° | ميل 30° | ميل 45° | ميل 60°
| 0.2 | 1.12 | 1.18 | 1.31 | 1.45
| 0.5 | 1.11 | 1.17 | 1.27 | 1.39
| 1 | 1.10 | 1.15 | 1.24 | 1.34
| 2 | 1.06 | 1.10 | 1.16 | 1.23
| 5 | 1.02 | 1.03 | 1.04 | 1.06
- ابتعد عن الحافة **مثلي المسافة** على الأقل في ميل 30 درجة، و**خمسة أمثال** في ميل 45 أو أكثر، ليبقى الأثر 10% أو أقل.
- قرب حافة شديدة الميل قد تصل القراءة إلى ضعف الحقيقة (Sahbi وآخرون 1997).
### رص الأقطاب على منحدر
1. افرد الشريط **على سطح الأرض** نفسه، لا مشدودًا في الهواء.
2. ثبّت كل وتد عموديًا على السطح، بالعمق نفسه.
3. ضع وتدًا عند كل تغير واضح في الميل إن أمكن. التغير بين وتدين لا يراه البرنامج.
4. قِس الميل بين كل وتدين بتطبيق ميزان في الهاتف موضوعًا على عصا مستقيمة بينهما، واكتبه في جدول الأقطاب. أو اكتب ارتفاع النقاط المهمة ثم «املأ ما بين النقاط المكتوبة».
5. خريطة الارتفاعات تكفي للجبل والمنحدر الطويل. نقاطها نحو كل 30 مترًا، فلا ترى تبة صغيرة.
6. **مدّ الخط أبعد من المنطقة المهمة** على الجانبين، لأن أطراف الخط أقل عمقًا وأكثر تأثرًا بما خارجه.
### أي اتجاه أختار؟
| الحالة | الاتجاه المقترح | السبب
| منحدر طويل منتظم | أيهما | لا تصحيح يُذكر بعيدًا عن الحواف
| قرب حافة أو قاع | طالع ونازل، ويعبر الحافة بالكامل | الخط الموازي كله داخل الأثر نفسه، فلا يظهر الخطأ فيه
| طبقات مائلة مع المنحدر | طالع ونازل | المقطع عمودي على امتداد الطبقة
| تبة مستديرة | خطان متعامدان فوق القمة | الحساب يفترض أن التبة ممتدة بعرض الخط
### مثال محسوب
ميل يبدأ من الصفر إلى 20 درجة، والمسافة 5 أمتار، والفرق بين وتدين \`Δh = 5 × sin 20 = 1.71\` متر. المسافة الأفقية \`√(25 − 2.92) = 4.70\` متر. قراءة 150 أوم·متر ولها \`T = 1.25\` تصبح \`150 ÷ 1.25 = 120\` أوم·متر.
### أخطاء شائعة
- قياس المسافات أفقيًا وكتابتها كأنها على السطح. اختر «أفقية» في الصفحة إن قستها كذلك.
- حساب أثر السطح مرتين: مرة في القراءة ومرة في برنامج المعالجة. ملف RES2DINV من برنامجنا فيه الارتفاعات والقراءات **قبل التصحيح** لهذا السبب. ملفات Surfer وCSV فيها القراءات كما تظهر على الشاشة.
- اعتبار شذوذ تحت قمة أو وادٍ جسمًا قبل التصحيح.
### سؤالان
- خط على ميل ثابت 35 درجة بطوله كله، المسافات على السطح. ما T؟ **الجواب:** 1. لا يوجد تغير في الميل.
- لماذا لا يكفي التصحيح حول كهف كبير تحت قمة؟ **الجواب:** لأن T محسوب لأرض متجانسة، والكهف يغيّر مسار التيار.
حدود الحساب: أرض متجانسة، والسطح يتغير في اتجاه واحد، والفرق عن الحالات معروفة الحل أقل من 5%. لم يُجرّب على منحدر حقيقي. في المربع يُحسب كل خط بسطحه وحده، فالميل بين خط وآخر لا يدخل في الحساب.
المصادر: Fox وآخرون (1980)؛ Sahbi وآخرون (1997)، الملخصان فقط؛ دليل Res2DInv، القسم 7.2. الجداول من حسابنا (\`SLOPE_MAKE\`).`,
`## 1. Site Reconnaissance & Avoiding Cultural Noise
Before laying cables, walk the site to map cultural interference:
- **Overhead Powerlines:** Keep distance or orient survey lines perpendicular to powerlines using \`T_on = 1000 ms\` and \`4×–8×\` stacking.
- **Buried Metal Pipes & Fences:** Act as low-resistance current shunts that severely distort sections; cross pipes perpendicularly rather than running parallel, and log their exact position.
- **Very Dry Ground:** Carry sufficient water, salt, and bentonite slurry before mobilization.

## 2. Electrode Coupling & Contact Resistance Engineering
| Soil / Terrain | Optimal Placement Technique | Expected Coupling Improvement
| Moist clay / farmland | Drive stainless stake 20 cm | Naturally low Rc (< 0.5 – 1.5 kΩ)
| Dry desert sand | Drive 30–35 cm + 0.5 L brine (30 g salt/L) + wait 5 min | Drops Rc from >15 kΩ to < 2 kΩ
| Exposed limestone / granite | Wet bentonite/salt sponge pad weighted with stone | Stable contact without erratic noise spikes
| Loose gravel / cobbles | Drive two stakes 15 cm apart and jumper together | Cuts contact resistance roughly in half
With a small electrode spacing a deep stake changes the reading itself: see the table in chapter 6.

@@PAGEBREAK@@
## 3. Remote Electrode Rules for Pole-Dipole & Pole-Pole
- **Pole-Dipole:** Place remote electrode **B** at **≥ 5×** the longest A–M distance, best at right angles to the line, in low-resistance moist soil (< 1 kΩ).
- **Pole-Pole:** Place remote **B** and **N** in **opposite directions** far from the line. At **20 times** the longest A–M distance the longest reading has an error of about **7.5%**; at **30 times**, about **5%**. The error disappears when K is worked out from the real positions of both. Never run the current wire B parallel next to potential wire N to avoid inductive EM coupling.

## 4. Topography, Weather & Crew Safety
- **Topography:** From a slope of 10 degrees, record the height of each electrode (level, RTK GNSS or the angle of a phone) on the page «Slopes and heights». The surface alone makes false anomalies, and their direction differs from one array to another. Details in chapter 7.
- **Lightning:** Suspend work immediately and disconnect cables on any approaching thunderstorm; long multi-core cables act as lightning collectors.
- **Field Documentation:** Save GPS pins for START, END, and any surface features directly inside the app.

@@PAGEBREAK@@
## 5. A Guide for Each Field of Work: Gold and Quartz, Voids, Groundwater, Mining
! Resistivity does not name a material. The section says where the ground is different; a sample or a borehole says what it is.
### Two different materials, the same readings
Each row is two different grounds, with the readings of 16 electrodes every 5 metres calculated for both, Full Matrix. The numbers beside the materials are Ω·m; depth is in metres from the top of the body to its bottom:
| First ground | Its depth | Second ground | Its depth | Mean difference (RMS) | Greatest difference
${twinTable()}
The mean difference is smaller than a measuring error of 3%, and real ground is less regular than this example, so a survey alone cannot be relied on to tell the two grounds apart. A change in the thickness of the body is enough for one material to take the place of another. So every field of work needs a second kind of evidence besides resistivity.
### Array, spacing and lines
32 electrodes, with the depths of the speciality buttons and an assumed width of the target. The share is what comes back from the target after processing, as in the arrays book:
| Target | Its middle and width (m) | Array | Second choice | Spacing (m) | Line length (m) | Greatest distance between lines (m)
${fieldTable()}
- **Distance between lines:** not more than twice the electrode spacing when you want a 3D block (Loke 2015).
- **Number of lines** = the length to cover ÷ the distance between them + 1, and at least three parallel lines: a body that shows in one line may lie beside it, not under it.
- **Direction:** lines perpendicular to the vein or fault, and a crossing line over every important target.
- Differences below 3 points between two arrays count as equal. Pole-Dipole reaches the same depth with a shorter line, and needs a remote electrode.
### Gold and quartz
- **What we look for:** the quartz vein or the altered zone around it, not the gold itself.
- **Published values:** a gold lode in Brazil showed above 1,000 Ω·m with IP above 30 mV/V (Moreira 2016). At another Brazilian site the rock itself is 1,100 to 9,000, and the mineralization may be higher or lower than it, depending on sulfides and pores (Seimetz 2023).
- **Example of lines:** three parallel lines every 10 metres, electrodes every 5, Dipole-Dipole (Moreira 2016).
- **What misleads:** a quartz vein without gold, an igneous dyke, a dry crack, sound rock inside weathered rock. At the first site a second, similar body appeared and the field check found nothing to confirm it.
- **What confirms:** a geological map, IP with an instrument that measures it, then a trench or borehole and an assay.
### Voids and caves
- **What we look for:** a dry void more resistive than the rock, or one filled with water or clay and less resistive than it.
- **Published values:** near Kattamya, east of Cairo, ground of 19 to 40 Ω·m, and over 830 above the cave (El-Qady 2005). For a cave filled with water, 10 was used for the water and 500 to 100,000 for the limestone (Negri 2025).
- **What misleads:** a block of solid rock in softer ground looks like a void. The cracks around a cave make it look larger. A cave filled with water may appear deeper or larger than it is, or smaller when there is air above it.
- **What confirms:** ground radar (GPR) or microgravity, then a probe hole. **Do not say that ground is safe because the section shows no void:** a void that is small for its depth does not show.
### Groundwater
- **What we look for:** a saturated layer, its thickness and depth. Resistivity gives only a rough salinity, not whether the water is fit to drink.
- **Published values from Egypt:** at Wadi El Natrun saturated sandstone 130 to 150 Ω·m, an aquifer of sand and clay 12 to 15, clay 1 to 15, saline water about 5 (Zarif 2022). East of Beni Suef fractured limestone with brackish water 11 to 93, and clay 2 to 40 (Ammar 2018).
- **So there is no one number for water:** saturated sandstone at one site is more resistive than saturated limestone at another.
- **What misleads:** clay looks like water. In a thin layer a survey knows only thickness ÷ resistivity (equivalence), so the thickness of an aquifer is not calculated without a borehole.
- **What confirms:** a measurement beside a known well first, to learn the value of each layer there (both studies did this), then a test well and an analysis of the water.
### Mining
- **What we look for:** a conductive body when the sulfides are connected, or an IP effect only when they are scattered.
- **Published values:** metallic sulfide minerals are usually below 1 Ω·m, and graphite is low too (Loke 2015). Scattered sulfides may not change the resistivity at all.
- **What misleads:** clay, a wet fault, saline water, graphite, a metal pipe or fence.
- **What confirms:** IP with an instrument that measures it (this version does not), magnetics for some ores, then drilling and assays. IP does not tell a sulfide with gold from one without.
! The targets the program shows are simulated from an assumed ground; they are not field results.
Limits of the calculation: simple ground, bodies that continue across the line, flat surface. The depths and widths of the table are examples. Nothing was tried on real ground.
Sources: Loke (2015), sections 1.2, 8.2 and 8.5; US EPA (CLU-IN); Moreira and others (2016); Seimetz and others (2023); El-Qady and others (2005); Negri and Barbolla (2025); Zarif and others (2022); Ammar and Kamal (2018).

@@PAGEBREAK@@
## 6. The First Field Test: a Safe Plan
! For study only. The instrument is not built yet, and this program switches no output on. Do not start any step with current before a qualified electrical safety engineer has approved the instrument and this plan in writing.
### Why 60 or 120 volts are not taken as safe
The resistance of wet skin may fall to about 1,000 ohm. By Ohm's law 60 V then drives about 60 mA, and 120 V reaches the limit of the instrument itself (100 mA). Safety training material says that 50 to 150 mA for one second may stop breathing and may kill (eLCOSH 2002). That page does not separate direct from alternating current; this is a question for the safety engineer.
### Before going to the site
- Approval of the safety engineer, permission of the owner of the land, and maps of buried electricity, gas and water. No stake is driven where a service may lie and its place is not known.
- At least two people: one at the instrument and one watching the line, with agreed words between them. No injection before the watcher confirms that everyone is clear of the electrodes.
- The emergency button is tried, the cables have no cut in their insulation, and boots and gloves are insulating.
- A sheet with the expected readings, written before the measurement, not after it.
### The order: no stage before the one above it has passed
| Stage | What we do | It passes when
| 1. Bench, no ground | Measure resistors of known value in place of the ground | The difference from the known value is not more than 5% (ASTM G57); some agencies accept 10%
| 2. Short line, 4 electrodes | Open ground without metal. Repeat, then reciprocal, then A changed with B and M with N | The three readings agree within the error of the pairs, and none is negative
| 3. Full line, 16 electrodes | The same place. Contact of every stake, then the survey twice | The two surveys agree, and the error model of the pairs is known
| 4. A known place | A line over the known object, and the same line away from it | The object shows in its place in the first, and nothing like it in the second
**Resistors on the bench:** in ground of 100 Ω·m with 2 m spacing, the readings of 16 electrodes with Full Matrix have resistances from 0.012 to 8 ohm. So a large resistor (200 ohm or more) alone does not test the range we work in; resistors below 1 ohm are needed too, with four wires.
### Choosing the known place
Two places are best: a borehole with known layers, and an empty culvert or drain of known depth, with its owner's permission. Do not choose a gas or electricity line. The table: greatest change of any reading caused by an object as wide and as high as one electrode spacing, in ground of 100 Ω·m with 16 electrodes:
| Depth of its top (in spacings) | Long void, Dipole-Dipole | Long void, Wenner-Alpha | Compact void, Dipole-Dipole | Long metal, Dipole-Dipole | Compact metal, Dipole-Dipole
${firstTable()}
- “Long” = it continues across the line, like a tunnel. “Compact” = like a ball or a drum.
- **A compact object is much weaker.** A buried drum is a poor first target, and a tunnel that crosses the line is a good one.
- Choose an object whose top is not deeper than one electrode spacing, and whose expected change is more than three times the error of the pairs (this limit is our choice).
- **Beside the borehole:** do not expect a perfect match. In our test on two layers the inversion put the boundary at 1.6 to 2.0 spacings, and the truth was 1.5.
- **A published example:** at a test site of Ahmadu Bello University in Nigeria, with a 42 m line and 1 m spacing, buried drums at up to about 1 m showed, a car engine at 1.2 m did not, and a plastic object showed at 0.6 m while its true depth was 0.8 (Alao 2024). Our approximate calculation gives a change of only about 4% for one drum with its top at one metre, weaker than the paper suggests, and we do not know the reason.
### Depth of the stake with small spacings
The program treats a stake as a point on the surface. A deep stake lowers the reading. In each box: Dipole-Dipole at n = 1, then Wenner-Alpha:
| Depth of the stake (cm) | Spacing 1 m | Spacing 2 m | Spacing 5 m
${stakeErrTable()}
The published rule: the stake is not deeper than 5% of the spacing (ASTM G57), so 5 cm for a spacing of one metre. If the contact needs a deeper stake, use a larger spacing or wet the ground.
### Stop at once if
- A person or an animal comes near the line, or the watcher leaves his place.
- You hear thunder or it starts to rain. Disconnect the cables without touching bare metal, after the output is off.
- Anyone feels a tingle, however light. Nothing is switched on again before the safety engineer has examined it.
- A cable is cut, a stake falls, the current jumps, or a fault lock appears. The lock is not cleared before the cause is known.
Do not touch or move a stake before the output is off, the emergency button is pressed, and this has been confirmed in words.
### When a reading is rejected
| Sign | Most likely cause | What we do
| Reciprocal difference above 10% (a starting limit; published ones are 5 to 20%) | Contact or a weak signal | Repair the contact, add repeats, then measure again; if it stays, leave it out
| Voltage below ten times the noise of the site | A weak signal | A larger distance between M and N, or a stronger array
| A negative reading | A reversed connection, poor contact or buried metal | Check the connections first; do not drop the minus sign and go on
| The current changed during the measurement | A stake drying out or a loose wire | Always rejected
| All readings of one stake are odd | The place of the stake or its contact | Measure its place; repeats and reciprocal readings do not show an error of place
The 10% and the ten times are our choice to start with, and change once the noise of the site is known. A rejected reading is not erased: it is kept with its reason.
**Do not repeat a reading because it does not agree with what was expected.** If the section differs from what we know is below, and all checks passed, then the method or the instrument did not succeed here, and that is written down.
### Sheet of the test
| Item | Written at the site
| Date, place, weather and last rain | ........................
| Who operates and who watches | ........................
| Known object: depth, width, and where this is known from | ........................
| Array, spacing and depth of the stakes | ........................
| Voltage, current and number of repeats | ........................
| Contact of every stake | ........................
| Error of the pairs, a and b | ........................
| Rejected readings and their reasons | ........................
| Expected, then measured | ........................
| Decision: passed, not passed, or repeat and why | ........................
Limits of the calculation: uniform ground, flat surface, and the compact object calculated as a sphere. The figures of the long object may change by about a third with the exactness of its edges. None of this was tried on real ground or with a real instrument.
Sources: eLCOSH (2002); ABEM Terrameter LS 2; AGI; University of Auckland (2010); ASTM G57; Louisiana DOTD TR 429; Alao and others (2024).

@@PAGEBREAK@@
## 7. Surveys on slopes and mounds
! Every figure here is calculated for uniform ground. A real slope needs its heights measured.
### The idea in two lines
The laws of the arrays are written for flat ground. On a slope the surface gathers or spreads the current, so the reading changes although the ground did not.
@<svg class="lib-svg" style="height:auto;width:100%;max-width:640px" viewBox="0 0 640 210" role="img" aria-label="Section of a slope"><path d="M0 60H190C250 60 270 150 340 150H640V210H0Z" fill="#a07a4c"/><path d="M0 60H190C250 60 270 150 340 150H640" fill="none" stroke="#5b3f22" stroke-width="3"/><g fill="#e5b93c" stroke="#5b3f22"><circle cx="40" cy="54" r="6"/><circle cx="100" cy="54" r="6"/><circle cx="160" cy="54" r="6"/><circle cx="216" cy="63" r="6"/><circle cx="253" cy="96" r="6"/><circle cx="292" cy="130" r="6"/><circle cx="345" cy="144" r="6"/><circle cx="405" cy="144" r="6"/><circle cx="465" cy="144" r="6"/></g><path d="M253 96L292 130" stroke="#22c55e" stroke-width="4"/><path d="M253 180H292M253 176v8M292 176v8" stroke="#38bdf8" stroke-width="3"/><g font-size="15" font-weight="700" text-anchor="middle"><text x="160" y="30" fill="#f87171">Reads higher</text><text x="420" y="122" fill="#60a5fa">Reads lower</text><text x="330" y="100" fill="#4ade80">a</text><text x="272" y="202" fill="#fff">a·cos</text><text x="540" y="186" fill="#fff">Depth: at right angles</text></g></svg>
### The six laws
1. **One even slope:** nothing changes. Whatever the slope, the laws hold when the distance \`a\` is measured along the ground.
2. **Horizontal distance:** \`√(a² − Δh²)\`, which is \`a × cos\` of the slope angle. On 20 degrees, 5 m along the ground are 4.70 m on the map.
3. **The change of slope matters, not the slope.** Tops, valleys and edges change the reading.
4. **Lower at the foot, higher at the top.** The effect matters from 10 degrees, when the slope is one dipole long or more (Fox and others 1980).
5. **The correction:** \`ρ = K × V / I ÷ T\`, where T is what uniform ground of 1 Ω·m would read with the same surface and electrodes. The program works out T for every reading.
6. **Depth** is at right angles to the surface.
### How much does the surface change a reading?
16 electrodes every 5 m. The figure is the reading divided by the true value, from the lowest reading to the highest, all levels up to n = 6:
| Surface | Steepest | Wenner-Alpha | Wenner-Schlumberger | Dipole-Dipole
| Mound | 10° | \`0.87 – 1.02\` | \`0.89 – 1.02\` | \`0.95 – 1.19\`
| Mound | 20° | \`0.76 – 1.03\` | \`0.80 – 1.03\` | \`0.91 – 1.42\`
| Mound | 30° | \`0.67 – 1.08\` | \`0.71 – 1.09\` | \`0.86 – 1.71\`
| Valley | 10° | \`0.98 – 1.13\` | \`0.98 – 1.10\` | \`0.84 – 1.04\`
| Valley | 20° | \`0.97 – 1.26\` | \`0.97 – 1.20\` | \`0.70 – 1.07\`
| Valley | 30° | \`0.95 – 1.36\` | \`0.95 – 1.27\` | \`0.59 – 1.08\`
| Slope between two levels | 10° | \`0.93 – 1.07\` | \`0.90 – 1.10\` | \`0.86 – 1.16\`
| Slope between two levels | 20° | \`0.86 – 1.15\` | \`0.81 – 1.21\` | \`0.74 – 1.33\`
| Slope between two levels | 30° | \`0.80 – 1.22\` | \`0.73 – 1.29\` | \`0.64 – 1.53\`
- **The array turns the direction round:** on a 20 degree mound, the longest Wenner-Alpha spacings fall to 0.83 under the top, while Dipole-Dipole at n = 4 rises to 1.23. So «a top looks resistive» is true for Dipole-Dipole only.
- **Dipole-Dipole suffers most** in these examples. The button «Which array is least affected?» compares them on your own surface.
### A line across the slope
The whole line is at one height, near the top edge. Highest reading with Wenner-Alpha, 16 electrodes every 5 m, slope 20 m high:
| Distance from the edge (× spacing a) | 20° | 30° | 45° | 60°
| 0.2 | 1.12 | 1.18 | 1.31 | 1.45
| 0.5 | 1.11 | 1.17 | 1.27 | 1.39
| 1 | 1.10 | 1.15 | 1.24 | 1.34
| 2 | 1.06 | 1.10 | 1.16 | 1.23
| 5 | 1.02 | 1.03 | 1.04 | 1.06
- Keep at least **two spacings** from the edge on a slope of 30 degrees, and **five** on 45 degrees or more, so that the effect stays at 10% or less.
- Near a very steep edge the reading can reach twice the truth (Sahbi and others 1997).
### Laying the electrodes on a slope
1. Lay the tape **along the ground** itself, not stretched in the air.
2. Drive each stake at right angles to the surface, all to the same depth.
3. Put a stake at every clear change of slope if you can. The program cannot see a change between two stakes.
4. Measure the slope between two stakes with a level app on a phone laid on a straight stick, and write it in the table of electrodes. Or write the heights of the important points, then press «Fill between the written points».
5. The height map is enough for a mountain or a long slope. It has a point about every 30 m and does not see a small mound.
6. **Extend the line beyond the area of interest** on both sides: its ends reach less deep and are more affected by what lies outside.
### Which direction?
| Case | Proposed direction | Why
| Long even slope | Either | Hardly any correction away from the edges
| Near an edge or a foot | Up and down, crossing the whole edge | A line across lies all in the same effect, so the error does not show
| Layers that dip with the slope | Up and down | The section is at right angles to the run of the layer
| Round mound | Two lines crossing over the top | The calculation takes the mound as continuing across the line
### Worked example
A slope of 20 degrees, spacing 5 m: height between two stakes \`Δh = 5 × sin 20 = 1.71\` m. Horizontal distance \`√(25 − 2.92) = 4.70\` m. A reading of 150 Ω·m with \`T = 1.25\` becomes \`150 ÷ 1.25 = 120\` Ω·m.
### Common mistakes
- Measuring distances horizontally and entering them as along the ground. Choose «Horizontal» on the page if you measured so.
- Counting the surface twice: once in the reading and once in the processing program. For this reason the RES2DINV file of this program holds the heights and the readings **before the correction**. The Surfer and CSV files hold the readings as on the screen.
- Taking an anomaly under a top or a valley for a body before correcting.
### Two questions
- A line on a constant slope of 35 degrees over its whole length, distances along the ground. What is T? **Answer:** 1. The slope does not change.
- Why is the correction not enough around a large cave under a top? **Answer:** T is calculated for uniform ground, and the cave changes the path of the current.
Limits of the calculation: uniform ground, a surface that changes in one direction, and less than 5% from cases with a known answer. Not tried on a real slope. In a square each line is calculated with its own surface, so the slope from one line to the next is not in the calculation.
Sources: Fox and others (1980); Sahbi and others (1997), abstracts only; Res2DInv manual, section 7.2. The tables are our own calculation (\`SLOPE_MAKE\`).`);
};
