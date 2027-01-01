// ================= VOLUME 1: COMPLETE OPERATING MANUAL (ABOUT 70 A4 PAGES) =================
// Exhaustive button-by-button, screen-by-screen, modal-by-modal, and SOP manual for ERT PRO AI 4000 (NORTH NAVIGER P).
// Bilingual (Arabic + English). Strictly aligned with docs/hardware-spec.md (24V battery, up to 120V draft) & simulation notice.
window.ERT_BOOKS = window.ERT_BOOKS || {};
window.ERT_BOOKS.operation = function(ctx){
  const { T, isAr, S, spM, f, maxReachM, effDepth, nameOf, guideTable } = ctx;
  const ar = isAr();

  // Structured control reference card formatter (prints as clean structured table + SOP block)
  const ctrlCard = (num, titleAr, titleEn, meta) => {
    const title = ar ? titleAr : titleEn;
    const loc = ar ? meta.loc[0] : meta.loc[1];
    const fn = ar ? meta.fn[0] : meta.fn[1];
    const states = ar ? meta.states[0] : meta.states[1];
    const steps = (ar ? meta.steps[0] : meta.steps[1]).map((s, i) => `${i + 1}. ${s}`).join('\n');
    const locks = ar ? meta.locks[0] : meta.locks[1];
    const tip = ar ? meta.tip[0] : meta.tip[1];
    const err = meta.err ? (ar ? meta.err[0] : meta.err[1]) : '';
    return `### ${num} ${title}
| ${T('البند المرجعي', 'Reference Field')} | ${T('التوصيف الهندسي والتشغيلي الكامل', 'Complete Engineering & Operational Specification')}
| ${T('موقع العنصر في الواجهة', 'UI Location')} | ${loc}
| ${T('الوظيفة الأساسية', 'Primary Function')} | ${fn}
| ${T('الحالات البصرية والألوان', 'Visual States & Indicators')} | ${states}
| ${T('القيود والأقفال والتفاعل', 'Locks, Guards & Interactions')} | ${locks}

**${T('خطوات التشغيل القياسية (SOP):', 'Standard Operating Procedure (SOP):')}**
${steps}
${err ? `\n! ${T('تشخيص الأعطال المحتملة:', 'Troubleshooting Note:')} ${err}` : ''}
+ ${T('توصية ميدانية:', 'Field Recommendation:')} ${tip}`;
  };

  // Structured Chapter Header with clean print page-break marker
  const chap = (n, arTitle, enTitle, arIntro, enIntro) =>
    `\n@@PAGEBREAK@@\n## ${T(`الفصل ${n}: ${arTitle}`, `Chapter ${n}: ${enTitle}`)}\n${T(arIntro, enIntro)}\n`;

  const sections = [];

  // ==================== COVER & SYSTEM OVERVIEW ====================
  sections.push(T(`## نظرة عامة شاملة على كتاب التشغيل المرجعي (الطبعة الكاملة)
يمثل هذا الكتاب المرجع التشغيلي الرسمي والشامل لمنظومة **ERT PRO AI 4000 (NORTH NAVIGER P)** للتصوير الجيوفيزيائي بالمقاومة الكهربية والاستقطاب المستحث (ERT / IP) ثنائي وثلاثي الأبعاد. صُمّم الكتاب ليكون مرجعاً كاملاً يشرح **كل شاشة وكل نافذة وكل مربع وكل زر وكل منزلق وكل اختيار** داخل البرنامج، مع خطوات التشغيل القياسية (SOP) وقواعد الأمان والأقفال الميدانية.

| المعلومة المرجعية | القيمة الحالية للجلسة
| اسم المنظومة | ERT PRO AI 4000 — NORTH NAVIGER P
| بيئة التشغيل | حاسوب ميداني Windows / متصفح حديث / تطبيق أوفلاين (PWA + نسخة ملف واحد)
| الإعداد الحالي المفتوح | ${S.count} قطب • مسافة ${f(spM())} م • المصفوفة ${nameOf(S.arr)} • ${S.readings.length} قراءة
| العمق المستهدف / أقصى عمق متوسط | ${f(S.targetDepthM || 15, 1)} م / ${f(maxReachM(), 1)} م
| حالة القراءات في الإصدار الحالي | محاكاة محسوبة من نموذج أرضي — ليست قياسات عتاد ميداني حقيقي

! تذكير إلزامي قبل الاستخدام الميداني: جميع القراءات في هذا الإصدار البرمجي محسوبة من نموذج محاكاة أرضي لأغراض التصميم والتدريب وتخطيط المسوحات واختبار الصيغ. لا يرسل البرنامج أي أوامر حقن كهربائي إلى عتاد خارجي، ومواصفات العتاد المسودة (بطارية 24 فولت وخرج حتى 120 فولت) بانتظار اعتماد مهندس سلامة كهربائية مختص.`,
`## Comprehensive Operating Manual Overview (Full Reference Edition)
This book serves as the complete official operating reference for the **ERT PRO AI 4000 (NORTH NAVIGER P)** 2D and 3D Electrical Resistivity Tomography and Induced Polarization (ERT / IP) field software. It documents **every screen, window, panel, button, slider, selector, toggle, and lock** in the system alongside step-by-step Standard Operating Procedures (SOPs) and safety guardrails.

| Reference Item | Current Session Value
| System Name | ERT PRO AI 4000 — NORTH NAVIGER P
| Runtime Platform | Field Windows PC / Modern Browser / Offline PWA & Single-File HTML
| Current Active Setup | ${S.count} electrodes • spacing ${f(spM())} m • array ${nameOf(S.arr)} • ${S.readings.length} readings
| Target Depth / Greatest Median Reach | ${f(S.targetDepthM || 15, 1)} m / ${f(maxReachM(), 1)} m
| Readings Status in This Release | Simulated from a synthetic ground model — not live field instrument data

! Mandatory Field Notice: All readings in this software version come from a synthetic ground model for planning, training, and export verification. The software sends no electrical injection commands to external hardware, and the draft hardware specification (24 V battery, output up to 120 V) awaits formal electrical safety engineer approval.`));

  // ==================== CHAPTER 1: BOOT & SPLASH SCREEN ====================
  sections.push(chap(1,
    'شاشة الإقلاع والفحص الذاتي وهوية النظام',
    'Boot Sequence, Self-Test & Splash Screen',
    'عند تشغيل البرنامج تظهر شاشة الإقلاع الفلكية فوق خريطة السماء الحقيقية (5044 نجماً من كتالوج النجوم الفلكي) مع الشعار الحي (E4) الذي يمثّل الشمس والأرض والقمر بحركة مدارية مستمرة. تقوم هذه الشاشة بالتحقق التلقائي من أربعة أنظمة فرعية أساسية قبل فتح أزرار الدخول.',
    'On launch, the application presents the astronomical splash screen over a real star-catalogue sky (5,044 stars) with the live orbital Earth-Moon-Sun E4 emblem. Before revealing the entry controls, the splash screen executes an automatic four-stage subsystem readiness check.'));

  sections.push(ctrlCard('1.1', 'شريط الفحص الذاتي للإقلاع (Boot Diagnostic Panel)', 'Boot Diagnostic Panel (#bootPanel)', {
    loc: ['منتصف بطاقة الدخول (.splash-card) أثناء مراحل التحميل من 0% حتى 100%', 'Center of the splash card (.splash-card) during the 0% to 100% initialization phase'],
    fn: ['يفحص بالتتابع أربعة أنظمة: (1) نواة الحقن والمصفوفة، (2) تحميل خرائط 3D، (3) تهيئة محدد الموقع GPS وتحديد حالة الاتصال أونلاين/أوفلاين، (4) التحقق من نظام الأمان وحالة قفل العطل المخزّن.', 'Sequentially checks four subsystems: (1) Injection & array core, (2) 3D map engine loading, (3) GPS positioning readiness and online/offline detection, and (4) Safety FSM & persisted fault-latch verification.'],
    states: ['أصفر/سماوي متحرك: جاري الفحص • أخضر (✓): جاهز • أحمر: عطل مقفول مسبقاً أو عدم توفر الخريطة.', 'Animated gold/sky: checking • Green (✓): ready • Red: persisted fault latch or offline map fallback.'],
    steps: [
      ['انتظر اكتمال شريط التقدم إلى 100% (تختلف المدة حسب سرعة الجهاز والإنترنت، وقد تصل إلى عدة ثوانٍ).', 'راقب سطر الخريطة والموقع للتأكد هل الجهاز في وضع «أونلاين» أم «أوفلاين».', 'تُحفظ أبعاد بطاقة الدخول تلقائياً بعد انتهاء التحميل حتى لا يتغير حجم المربع أو يتحرك موضع الأزرار.', 'تظهر أزرار الدخول الأربعة متراصة بوضوح بمجرد اكتمال الفحص.'],
      ['Wait for the progress bar to reach 100% (the time depends on the computer and the internet, and can be several seconds).', 'Inspect the map and GPS rows to confirm whether the device is operating Online or Offline.', 'The splash card height locks automatically after boot so controls never jump or shift.', 'All four primary entry buttons appear neatly arranged once diagnostics finish.']
    ],
    locks: ['لا يمكن تخطي الفحص الذاتي إذا كان قفل المستخدمين مفعّلاً؛ في تلك الحالة يظهر مربع تسجيل الدخول أولاً.', 'Self-test leads directly to the Login Box if Device Lock is enabled.'],
    tip: ['إذا كان الجهاز في الصحراء بدون إنترنت، يكتشف الفحص ذلك تلقائياً ويحول الخرائط إلى الكاش المحلي أو الشاشة السوداء دون أي توقف.', 'In desert offline zones without internet, the boot check automatically switches to cached tiles or the black field screen without stalling.']
  }));

  sections.push(ctrlCard('1.2', 'شعار NORTH NAVIGER P وشارة Windows وزر الإغلاق ✕', 'NORTH NAVIGER P Emblem, Windows Badge & Close Button (✕)', {
    loc: ['أعلى البطاقة (العنوان ثلاثي الأبعاد الذهبي + سطر ERT PRO AI 4000)، وشارة Windows أسفل البطاقة، وزر الإغلاق ✕ في الزاوية العليا اليمنى خارج المربع.', 'Top of splash card (3D gold title + ERT PRO AI 4000 line), Windows badge directly below the card, and ✕ Close button at the top-right corner outside the card.'],
    fn: ['يعرض هوية المحطة الصناعية ووضع نظام التشغيل، بينما يتيح زر ✕ إغلاق جلسة البرنامج أو العودة لوضع إيقاف التشغيل المنظم مع حفظ آخر حالة تلقائياً.', 'Displays the industrial console identity and OS badge, while ✕ triggers safe shutdown/close after automatically saving session state.'],
    states: ['زر ✕ دائري أحمر متوهج عند التمرير؛ شعار E4 يدور حياً بزاوية مدارية سلسة.', '✕ highlights with red glow on hover; the E4 solar-earth emblem animates smoothly.'],
    steps: [
      ['اضغط زر ✕ في الزاوية العليا اليمنى متى أردت إنهاء الجلسة من شاشة الدخول.', 'أكد الإجراء عند ظهور نافذة التأكيد إن وُجدت جلسة مفتوحة.'],
      ['Click ✕ in the top-right corner to close the program from the splash screen.', 'Confirm closure if prompted when an active session is detected.']
    ],
    locks: ['الأسماء التجارية (NORTH NAVIGER P, ERT PRO AI 4000, Windows) تبقى بالإنجليزية في جميع اللغات التزاماً بمعيار الهوية الموحدة.', 'Brand names remain in English across all interface languages.'],
    tip: ['في المتصفحات العادية قد يمنع المتصفح إغلاق التبويب برمجياً؛ عندها يعرض البرنامج شاشة إيقاف منظمة مع زر إعادة الفتح الفوري.', 'Standard browsers may restrict programmatic tab closing; the app gracefully displays a clean shutdown screen with an instant reopen control.']
  }));

  sections.push(ctrlCard('1.3', 'شريط اختيار اللغة في شاشة الدخول (#spLangWrap) وزر الصوت (.snd-btn)', 'Splash Language Bar (#spLangWrap) & Sound Button (.snd-btn)', {
    loc: ['أعلى بطاقة الدخول مباشرة: قائمة اللغات (22 لغة، والعبارة التي لم تُترجم بعد في لغة تظهر بالإنجليزية) وبجانبها زر الصوت 🔊.', 'Directly above the splash card: 22-language selector (a phrase not yet translated in a language shows in English) alongside the 🔊 Sound toggle.'],
    fn: ['يغيّر لغة كامل البرنامج (الواجهات، المخططات، التقارير، الوحدات) فوراً دون إعادة تشغيل، ويتحكم زر الصوت في تفعيل/كتم نغمة الإقلاع وأصوات النقرات.', 'Switches the entire application language (UI, plots, reports, units) live without reload; the sound button toggles boot chimes and UI audio.'],
    states: ['اللغة المختارة تظهر بإضاءة ذهبية؛ زر الصوت يظهر 🔊 عند التشغيل أو 🔇 عند الكتم.', 'Active language highlights in gold; sound icon toggles between 🔊 active and 🔇 muted.'],
    steps: [
      ['اضغط على قائمة اللغة واختر اللغة المطلوبة (تتغير اتجاهية الصفحة RTL/LTR تلقائياً).', 'اضغط زر الصوت 🔊 لفتح لوحة التحكم السريعة بمستوى الصوت والنغمات أو كتم الصوت فوراً.', 'من داخل لوحة الصوت يمكنك الضغط على «⚙️ إعدادات الصوت» للانتقال مباشرة لإعدادات النغمات أو صوت المتحدث AI.'],
      ['Open the language selector and pick your preferred language (RTL/LTR layout updates automatically).', 'Press 🔊 to open the quick sound popover or toggle mute.', 'Use "⚙️ Sound Settings" inside the popover to jump straight to chime or AI voice settings.']
    ],
    locks: ['الأسماء العلمية للمصفوفات (Wenner-Alpha, Dipole-Dipole, Pole-Dipole, Pole-Pole...) تبقى بأسمائها العلمية الدولية في جميع اللغات.', 'International scientific ERT array names are preserved consistently across all languages.'],
    tip: ['تُحفظ اللغة المختارة محلياً في المتصفح وتُستعاد تلقائياً في الجلسات التالية.', 'The chosen language persists in local storage and reloads automatically on the next session.']
  }));

  // ==================== CHAPTER 2: LOGIN & MULTI-USER SECURITY ====================
  sections.push(chap(2,
    'تسجيل الدخول، قفل الجهاز، وإدارة المستخدمين المستقلين',
    'Device Lock, User Login & Multi-User Isolation',
    'عند تفعيل خيار «قفل الجهاز عند التشغيل» من الإعدادات، لا تُعرض أزرار الدخول إلا بعد التحقق من هوية المهندس أو المشغّل. يحتفظ النظام بملفات وإعدادات منفصلة لكل مستخدم على نفس الحاسوب.',
    'When "Lock device at start-up" is enabled in Settings, entry buttons stay hidden until an authorized operator logs in. Each user receives an isolated archive of saved surveys and personal preferences.'));

  sections.push(ctrlCard('2.1', 'حقول اسم المستخدم (#inUser) وكلمة المرور (#inPass) وإظهار الكلمة', 'Username (#inUser), Password (#inPass) & Reveal Toggle', {
    loc: ['مربع تسجيل الدخول (#splashLogin) داخل شاشة الإقلاع عند تفعيل القفل.', 'Login panel (#splashLogin) inside the splash card when Device Lock is active.'],
    fn: ['يتحقق من بيانات الدخول المخزنة محلياً لكل مستخدم، ويدعم أيضاً فتح الجهاز عبر رقم المصنع المعتمد عند نسيان كلمة المرور دون حفظه في المتصفح.', 'Authenticates against locally stored user accounts and supports factory-PIN recovery login without storing the recovery code.'],
    states: ['رسالة خطأ حمراء «❌ اسم المستخدم أو كلمة المرور غير صحيحة» عند الفشل؛ فتح فوري لشاشة الأزرار عند النجاح.', 'Red error notice on mismatch; immediate unlock to entry actions on valid credentials.'],
    steps: [
      ['اكتب اسم المستخدم أو اختره من شريط «👤 مستخدمون سبق دخولهم» إن كان ظاهراً.', 'أدخل كلمة المرور؛ يمكنك الضغط على أيقونة العين 👁️ لإظهار النص والتحقق من الكتابة.', 'فعّل خيار «تذكرني» إذا كنت المشغل الدائم لهذا الحاسوب الميداني.', 'اضغط «🔓 فتح الجهاز» أو مفتاح Enter.'],
      ['Type your username or pick it from the "Previous users" quick chips if displayed.', 'Enter your password; click the eye icon 👁️ to inspect typed characters.', 'Check "Remember me" only on personal field consoles.', 'Click "🔓 Unlock device" or press Enter.']
    ],
    locks: ['لا يمكن تجاوز شاشة القفل بتحديث الصفحة؛ تبقى حالة القفل محفوظة في التخزين المحلي.', 'Refreshing the browser never bypasses an active device lock.'],
    tip: ['لحذف اسم مستخدم من قائمة «تذكرني» اضغط «✕ إزالة التذكر» أو «✕ مسح الكل» قبل تسليم الجهاز لمهندس آخر.', 'Use "✕ Forget me" or "✕ Clear all" before handing the field console to another crew.']
  }));

  sections.push(ctrlCard('2.2', 'أزرار التذكر، مسح المستخدمين، وعزل ملفات كل مهندس', 'Remember Me, Clear History & Per-User Workspace Isolation', {
    loc: ['أسفل حقول تسجيل الدخول في #splashLogin، وتُدار الحسابات من (الإعدادات ← 🔐 القفل والمستخدمين).', 'Below password inputs in #splashLogin; accounts are managed in Settings → 🔐 Device Lock & Users.'],
    fn: ['يفصل ملفات المسوحات المحفوظة وإعدادات الخريطة والحقن لكل حساب مستخدم (مدير / مشغّل) بحيث لا يخلط مهندس ملفات مشروع بملفات زميله.', 'Separates saved survey archives and preferences per operator (Admin / Operator) so different crews never mix project files.'],
    states: ['المدير (Admin) يملك صلاحية إضافة وحذف المستخدمين وتفعيل/إيقاف القفل؛ المشغّل (Operator) يعمل على ملفاته وإعداداته فقط.', 'Admins can add/delete users and toggle lock; Operators manage their own files and sessions.'],
    steps: [
      ['أضف حساباً جديداً لكل مهندس ميداني من (الإعدادات ← القفل والمستخدمين).', 'حدد صلاحية الحساب (مدير أو مشغّل) ثم اضغط «➕ إضافة مستخدم».', 'لقفل الجهاز فوراً أثناء استراحة ميدانية اضغط «🔒 قفل الجهاز الآن».'],
      ['Add a dedicated account per field engineer in Settings → Device Lock & Users.', 'Choose the role (Admin or Operator) and click "➕ Add user".', 'Click "🔒 Lock device now" before stepping away from the field console.']
    ],
    locks: ['يمنع النظام تفعيل القفل قبل إضافة مستخدم واحد على الأقل لتجنب قفل الجهاز بدون حساب.', 'Device lock cannot be enabled until at least one user account exists.'],
    tip: ['احتفظ دائماً بنسخة احتياطية كاملة (.ert.json) من الإعدادات أو الأرشيف قبل حذف أي حساب مستخدم.', 'Export a full JSON backup before deleting any operator account.']
  }));

  // ==================== CHAPTER 3: OPENING ACTIONS & SPECIALTY PRESETS ====================
  sections.push(chap(3,
    'أزرار الدخول الأربعة والأنماط التخصصية الميدانية',
    'Primary Entry Actions & Field Specialty Presets',
    'بعد اكتمال الفحص الذاتي (وتسجيل الدخول إن كان القفل مفعّلاً) تظهر لوحة القرار السريع: أزرار التخصصات الجيوفيزيائية، ومفتاح تفعيل/إغلاق الخريطة ووضع 3D، وأزرار الدخول الأربعة.',
    'Once boot diagnostics finish (and login passes if locked), the quick-launch deck appears with geophysical specialty presets, Map/3D pre-switches, and the four primary entry buttons.'));

  sections.push(ctrlCard('3.1', 'أزرار التخصصات الميدانية الأربعة (ذهب وكوارتز / فراغات وكهوف / مياه جوفية / التعدين)', 'Field Specialty Presets (Gold & Quartz / Voids & Caves / Groundwater / Mining)', {
    loc: ['الصف الأوسط من بطاقة الدخول (#splashActions)، ومتزامنة أيضاً مع أزرار التخصص داخل التطبيق.', 'Middle row of the splash card (#splashActions), mirrored inside the application.'],
    fn: ['تحفظ التخصص المختار في `_spPreset` وتُطبّقه فقط عند الضغط على «🔵 مسح جديد + GPS حي» بحيث تضبط العمق والمصفوفة وسيناريو المحاكاة تلقائياً دون المساس بالجلسة السابقة.', 'Stores your selected specialty in `_spPreset` and applies it only when starting "🔵 New survey + live GPS", configuring depth, array, and synthetic ground scenario without disturbing a previous saved session.'],
    states: ['الزر المختار يظهر بمظهر مضغوط (Pressed) مع توهج ذهبي واضح ورسالة شرح مختصرة أسفله.', 'Selected preset renders in a pressed state with gold glow and displays its exact preset summary.'],
    steps: [
      ['اختر 🥇 ذهب وكوارتز: يضبط Full Matrix وعمق 12 م.', 'أو اختر 🕳️ فراغات وكهوف: يضبط Full Matrix وعمق 15 م.', 'أو اختر 🌊 مياه جوفية: يضبط Wenner-Schlumberger وعمق 30 م.', 'أو اختر ⛏️ التعدين: يضبط Full Matrix وعمق 30 م.', 'اضغط «🔵 مسح جديد + GPS حي» لتطبيق التخصص وبدء العمل.'],
      ['Select 🥇 Gold & Quartz: configures Full Matrix at 12 m target depth.', 'Or select 🕳️ Voids & Caves: configures Full Matrix at 15 m target depth.', 'Or select 🌊 Groundwater: configures Wenner-Schlumberger at 30 m target depth.', 'Or select ⛏️ Mining: configures Full Matrix at 30 m target depth.', 'Press "🔵 New survey + live GPS" to launch with that configuration.']
    ],
    locks: ['داخل التطبيق، يحمي قفل `presetBlocked()` المسح الجاري أو غير المحفوظ أو المربع غير المكتمل، فيرفض تغيير التخصص حتى تحفظ عملك أو تعيد ضبطه.', 'Inside the app, `presetBlocked()` blocks specialty switching whenever a scan is running, unfinished, or a square has unsaved work.'],
    tip: ['اختيار تخصص على شاشة الدخول لا يمسح جلستك القديمة إذا ضغطت «▶ استكمال آخر استخدام»؛ يطبّق فقط مع «مسح جديد».', 'Picking a preset on the splash card never overwrites your previous session if you choose "▶ Resume last session".']
  }));

  sections.push(ctrlCard('3.2', 'أزرار الدخول الأربعة: استكمال آخر استخدام، مسح جديد، الملفات المحفوظة، الإعدادات', 'Four Entry Buttons: Resume, New Survey, Saved Files, Settings', {
    loc: ['الصف السفلي من بطاقة الدخول (#splashActions).', 'Bottom action grid of the splash card (#splashActions).'],
    fn: ['(1) استكمال آخر استخدام: يعيد فتح آخر جلسة بجميع أقطابها وقراءاتها وموقعها دون فقدان أي قراءة. (2) مسح جديد + GPS حي: يبدأ مشروعاً نظيفاً ويؤرشف العمل غير المحفوظ تلقائياً قبل البدء. (3) الملفات المحفوظة: يفتح الأرشيف مباشرة. (4) الإعدادات: يفتح مركز الإعدادات الشامل.', '(1) Resume last session: restores electrodes, readings, and coordinates intact. (2) New survey + live GPS: archives any unsaved work automatically before starting fresh. (3) Saved files: opens the project archive directly. (4) Settings: opens the Master Settings Hub.'],
    states: ['يعرض شريط «آخر استخدام» فوق الأزرار عدد الأقطاب والعمق والوقت لآخر جلسة محفوظة تلقائياً.', 'A status line above the buttons previews electrode count and depth of the last autosaved session.'],
    steps: [
      ['للعودة لعمل انقطع بسبب إغلاق الحاسوب أو نفاد البطارية: اضغط «▶ استكمال آخر استخدام».', 'لموقع جديد بالكامل: اختر التخصص (اختياري) ثم اضغط «🔵 مسح جديد + GPS حي».', 'لمراجعة تقرير قديم أو تصديره: اضغط «💾 الملفات المحفوظة».', 'لضبط اللغة أو الخطوط أو الصوت أو القفل قبل المسح: اضغط «⚙️ الإعدادات».'],
      ['To recover after a power loss or reboot: click "▶ Resume last session".', 'For a fresh site: optionally pick a specialty then click "🔵 New survey + live GPS".', 'To inspect or export an older survey: click "💾 Saved files".', 'To adjust language, fonts, voice, or lock first: click "⚙️ Settings".']
    ],
    locks: ['عند الضغط على «مسح جديد» ووجود عمل غير محفوظ، يقوم `stashUnsaved()` بنسخ العمل القديم للأرشيف باسم `تلقائي_غير_محفوظ` قبل التصفير.', 'Starting a new survey automatically stashes any unsaved readings into the archive via `stashUnsaved()`.'],
    tip: ['يمكنك أيضاً تشغيل/إغلاق الخريطة واختيار وضع 3D المائل من الزرين المساعدين على شاشة الدخول قبل الدخول مباشرة.', 'You can also pre-toggle Map On/Off and 3D tilted view right on the splash screen before entering.']
  }));

  // ==================== CHAPTER 4: TOP COMMAND HEADER BAR ====================
  sections.push(chap(4,
    'الشريط العلوي للقيادة والأوامر (Top Command Header Bar)',
    'Top Command Header Bar — Every Control & Indicator',
    'يمثل الشريط العلوي (`#topHdr`) لوحة القيادة الدائمة في أعلى الشاشة، ويضم جميع المؤشرات الحية وأزرار الوصول السريع للأقسام الحرجة دون تغطية الخريطة أو المقطع الجيوفيزيائي.',
    'The top header (`#topHdr`) serves as the persistent command bar, housing live telemetry indicators and one-tap access to critical modules without obstructing the map or geophysical section.'));
  sections.push('@@SVG:ui:header@@');

  sections.push(ctrlCard('4.1', 'زر تفعيل الموقع GPS (#btnGpsTop) وشريط الحالة الأعلى يساراً (#statusBanner)', 'Live GPS Button (#btnGpsTop) & Top-Left Status Banner (#statusBanner)', {
    loc: ['يمين الشريط العلوي (#btnGpsTop)، وتظهر رسائل الحالة والإشعارات في أعلى يسار منطقة العرض (#statusBanner).', 'Right group of #topHdr (#btnGpsTop); live status notices display cleanly at the top-left (#statusBanner).'],
    fn: ['يشغّل استقبال الموقع الفعلي عبر أقمار GPS الصناعية (يعمل بدون إنترنت في الصحراء)، ويشغّل حلقة بحث داخلي تلقائية (`_gpsRetryTimer`) إذا لم تتوفر الإشارة فوراً حتى يتم الالتقاط.', 'Activates real satellite GPS positioning (works offline in desert terrain) with an automatic background retry loop (`_gpsRetryTimer`) until a valid fix is acquired.'],
    states: ['أحمر: GPS غير متاح أو متوقف • أصفر/ذهبي: جاري البحث الداخلي عن الأقمار الصناعية • أخضر: متصل بدقة فعلية (يعرض أونلاين/أوفلاين والدقة بالمتر ±).', 'Red: unavailable/off • Yellow/Gold: searching satellites internally • Green: locked with live accuracy (± m) and Online/Offline badge.'],
    steps: [
      ['اضغط زر GPS في الشريط العلوي لتفعيل الالتقاط الفوري.', 'اسمح للمتصفح بصلاحية الموقع عند الطلب الأول.', 'في حال عدم توفر إشارة داخل مبنى، يستمر البحث الداخلي تلقائياً ويتحول الزر للأخضر فور الخروج لمكان مفتوح.', 'إذا كان لديك مستقبل GPS خارجي (USB/COM)، يمكنك ربطه من لوحة التحكم ← قسم GPS.'],
      ['Press the GPS button in the top bar to initiate live positioning.', 'Grant browser Location permission when prompted.', 'If indoors, the internal search loop retries automatically and turns green once sky view is clear.', 'For external USB/COM GNSS receivers, connect via Control Panel → GPS section.']
    ],
    locks: ['إذا كان هناك مسح جارٍ (`surveyBusy`)، لا يقوم التقاط GPS متأخر بتحريك خط الأقطاب أو مسح بياناتك تلقائياً؛ بل يعرض النقطة الزرقاء فقط.', 'A late GPS fix never moves electrodes or wipes an active survey (`surveyBusy` guard).'],
    tip: ['في الصحراء بدون شبكة إنترنت، استقبل إشارة الأقمار الصناعية مباشرة؛ جهازك سيعرض «🛰️ GPS أوفلاين ✓» مع إحداثيات دقيقة.', 'Even with zero cellular/Wi-Fi signal, satellite GNSS locks cleanly and displays "🛰️ Offline GPS ✓".']
  }));

  sections.push(ctrlCard('4.2', 'أزرار الشريط العلوي: الاتصالات، المتحدث الذكي AI، الإعدادات، عنا، Windows، الصوت، اللغة، الساعة، و✕', 'Header Controls: Communications, AI Voice, Settings, About, Windows Power, Sound, Language, Clock & Close (✕)', {
    loc: ['الشريط العلوي (#topHdr) من اليمين إلى اليسار حسب تصميم سطح المكتب المعتمد.', 'Top header (#topHdr) organized across primary desktop width (1280×720 up to 4K).'],
    fn: ['(🔌 الاتصالات): يفتح نافذة المنافذ للقراءة فقط. (🎙️ المتحدث الذكي AI): يفتح المستشار الصوتي والكتابي ومخطط الاستكشاف. (⚙️ الإعدادات): يفتح مركز الإعدادات ذي الـ 13 قسماً. (ℹ️ عنا): معلومات المنظومة. (🪟 Windows): الإيقاف/إعادة التشغيل/التحديث. (🔊): الصوت السريع. (🌐): اللغة. (🕒 الساعة): تضغط عليها لفتح إعدادات الوقت والتاريخ. (✕): إغلاق آمن.', '(🔌 Communications): opens read-only comms window. (🎙️ AI Voice): opens voice/text assistant & survey planner. (⚙️ Settings): opens the 13-section Settings Hub. (ℹ️ About): system overview. (🪟 Windows): power/restart/update dialog. (🔊): quick audio popover. (🌐): live language menu. (🕒 Clock): opens Time & Date settings. (✕): safe close.'],
    states: ['يتقلص الشريط تلقائياً تحت `.ui-tight` عند مقاس 1280×720 وتكبير 125%–150% بحيث لا يُقص اسم المنتج `ERT PRO AI 4000` ولا يتداخل أي زر.', 'Header compacts smoothly under `.ui-tight` at 1280×720 with 125%–150% UI zoom so `ERT PRO AI 4000` is never clipped or overlapped.'],
    steps: [
      ['استخدم «🎙️ المتحدث الذكي AI» في أي لحظة للسؤال عن أي مصفوفة أو تخطيط مسح جديد.', 'استخدم «⚙️ الإعدادات» لضبط الخطوط، صوت المتحدث (آيفون/أندرويد)، الخرائط، الشاشة، القفل، وحساب Google.', 'اضغط على الساعة الحية لضبط المنطقة الزمنية أو المزامنة من الإنترنت أو التعديل اليدوي.'],
      ['Press "🎙️ AI Voice" anytime for interactive geophysical Q&A or target planning.', 'Press "⚙️ Settings" for fonts, iOS/Android AI voice studio, maps, screen scaling, lock, and Google Drive.', 'Click the live clock to configure time zone, internet sync, or manual date/time.']
    ],
    locks: ['أزرار الشريط العلوي المتعلقة بالعرض والإعدادات تبقى متاحة للمراجعة، بينما تحترم أدوات تعديل المسح أقفال المسح الجاري.', 'Display and settings buttons remain accessible, while scan-altering operations enforce active survey locks.'],
    tip: ['في الزاوية اليمنى العليا يوجد زر ✕ دائماً لإغلاق البرنامج بنقرة واحدة مع حفظ آخر جلسة.', 'The top-right ✕ button always remains reachable for one-click safe exit with automatic session save.']
  }));

  // ==================== CHAPTER 5: CONTROL & TASKS FLOATING DOCKS ====================
  sections.push(chap(5,
    'قائمتا التحكم والمهام العلوية والتحجيم بالسحب من 3 جهات',
    'Top Control & Tasks Floating Docks & 3-Sided Drag Resizing',
    'يوفر البرنامج مقبضين متساويين في أعلى مساحة العمل: **«▼ التحكم»** (لكل أدوات العمق والمصفوفة والأقطاب والحقن والخط والانحناء والـ GPS) و**«▼ المهام»** (للملفات والتقارير والمكتبة والمتحدث AI والمربع 3D والمنحنيات والجدول والأمان والاتصالات). تنسدل القائمة بحجم مناسب لمحتواها فقط دون تغطية كامل الشاشة.',
    'Two equal top grips anchor the workspace: **"▼ Control"** (depth, array, electrodes, injection, line, bend, GPS) and **"▼ Tasks"** (files, reports, library, AI voice, 3D square, curves, table, safety, MCU). Each panel opens fit-to-content rather than blocking the whole viewport.'));

  sections.push(ctrlCard('5.1', 'فتح وإغلاق ونقل قائمتي التحكم (#lineToolsBody) والمهام (#botTaskbarBody)', 'Opening, Closing & Repositioning Control (#lineToolsBody) & Tasks (#botTaskbarBody)', {
    loc: ['أعلى وسط الشاشة مباشرة أسفل الشريط العلوي (المقبض العريض الرفيع الاحترافي).', 'Top-center directly below #topHdr via wide, slim professional dock grips.'],
    fn: ['فتح فوري لكافة أدوات المسح أو المهام الإدارية. يمكن سحب المقبض نفسه لتثبيته على أي حافة من الشاشة (أعلى / أسفل / يمين / يسار) ويُحفظ موضعه في `ert_os_dock_v1`.', 'Instant access to field controls or task modules. Drag the grip itself to dock on any screen edge (top/bottom/left/right); position persists in `ert_os_dock_v1`.'],
    states: ['مغلق: سهم لأسفل ▼ • مفتوح: سهم لأعلى ▲.', 'Closed: ▼ arrow • Open: ▲ arrow.'],
    steps: [
      ['اضغط على زر «▼ التحكم» أو «▼ المهام» لفتح القائمة المنسدلة أسفله مباشرة.', 'لإغلاق القائمة: اضغط في أي مكان فارغ على الشاشة، أو اضغط زر ✕ داخل القائمة، أو اضغط نفس زر التحكم/المهام مرة أخرى.', 'إذا ضغطت على أداة تفتح نافذة منبثقة (مثل التقارير أو المكتبة) أو تطلب لمس الخريطة (مثل بداية/نهاية)، تُغلق القائمة تلقائياً حتى لا تحجب عملك.'],
      ['Click "▼ Control" or "▼ Tasks" to drop the fit-content panel directly underneath.', 'To close: click anywhere outside the panel, press ✕ inside the panel, or click the grip again.', 'Clicking any tool that opens a modal or map-pick mode automatically hides the panel so your view stays unobstructed.']
    ],
    locks: ['أثناء المسح الجاري، تُبهت أدوات تعديل العمق والأقطاب والمصفوفة داخل «التحكم» (`[data-lockset]`) وتُرفض مع إشعار القفل.', 'During an active scan, geometry controls inside Control are dimmed (`[data-lockset]`) and guarded against accidental edits.'],
    tip: ['لإعادة القائمة لحجمها التلقائي بعد تغيير حجمها بالسحب، اضغط زر «↺ حجم تلقائي» في أعلى القائمة.', 'Click "↺ Auto Size" at the top of either panel to restore its automatic fit-content dimensions.']
  }));

  sections.push(ctrlCard('5.2', 'مقابض تغيير الحجم بالسحب من 3 جهات (اليمين، اليسار، الأسفل + الزاويتين)', '3-Sided Drag-Resize Handles (Left, Right, Bottom + Lower Corners)', {
    loc: ['الحواف الخارجية الثلاث لقائمتي التحكم والمهام عند فتحهما (مؤشرات ذهبية دقيقة `.dock-rz-l`, `.dock-rz-r`, `.dock-rz-b`, `.dock-rz-bl`, `.dock-rz-br`).', 'Outer Left, Right, Bottom edges and bottom corners of the open Control and Tasks panels (`.dock-rz*`).'],
    fn: ['يتيح توسيع أو تضييق أو إطالة المربع بحرية تامة بالماوس أو اللمس مع مراعاة نسبة تكبير الواجهة (`SCR.rect`) وحفظ الحجم المخصّص في `ert_os_dock_size_v1`.', 'Enables smooth mouse or touch resizing from 3 sides and lower corners with zoom-accurate coordinate scaling (`SCR.rect`) and persistence in `ert_os_dock_size_v1`.'],
    states: ['تتوهج الحافة باللون الذهبي الساطع عند التمرير أو السحب ويتغير مؤشر الفأرة تلقائياً (↔ / ↕ / ↙ / ↘).', 'Handles glow bright gold on hover/drag with matching directional resize cursors.'],
    steps: [
      ['افتح قائمة «التحكم» أو «المهام».', 'امسك الحافة اليسرى أو اليمنى واسحب لتغيير العرض، أو الحافة السفلية لتغيير الارتفاع، أو إحدى الزاويتين السفليتين لتغيير العرض والارتفاع معاً.', 'اترك زر الفأرة؛ يثبت المربع في مكانه وحجمه الجديد فوراً دون أي قفزة.', 'للعودة للحجم التلقائي: انقر نقراً مزدوجاً على أي حافة ذهبية أو اضغط «↺ حجم تلقائي».'],
      ['Open either the Control or Tasks panel.', 'Drag the left or right handle to adjust width, the bottom handle for height, or either bottom corner for both.', 'Release to lock the custom geometry cleanly in place with zero transform jump.', 'Double-click any handle or click "↺ Auto Size" to reset.']
    ],
    locks: ['تُقيد الأبعاد تلقائياً بحد أدنى (290×140 بكسل) وحد أقصى داخل حدود الشاشة حتى لا يخرج المربع خارج مجال الرؤية.', 'Dimensions clamp automatically between minimum usable size (290×140 px) and viewport boundaries.'],
    tip: ['يحفظ النظام حجماً مستقلاً لقائمة «التحكم» وحجماً مستقلاً لقائمة «المهام».', 'Control and Tasks each remember their own independent custom size.']
  }));

  // ==================== CHAPTER 6: LIVE GOOGLE MAPS 3D & FLOATING MAP TOOLS ====================
  sections.push(chap(6,
    'خرائط Google Maps 3D الحية وأزرار الخريطة الجانبية والبوصلة والدبابيس',
    'Live 3D Maps Engine, Google-Style Side Controls, Compass & Saved Pins',
    'تعتمد الخريطة على محرك MapLibre GL WebGL المحلي (`vendor/maplibre-gl-4.7.1`) مع طبقات صور الأقمار الصناعية والهجين والتضاريس والشوارع، ومباني ثلاثية الأبعاد، وإسقاط حي للأقطاب وخط المسح ومقطع المقاومة تحت السطح.',
    'The mapping stage runs on the bundled offline-capable MapLibre GL WebGL engine (`vendor/maplibre-gl-4.7.1`) with Satellite, Hybrid, Terrain, and Streets layers, 3D buildings, live electrode overlays, and underground depth projection.'));
  sections.push('@@SVG:ui:maps@@');

  sections.push(ctrlCard('6.1', 'أزرار الخريطة الجانبية (الطبقات، البوصلة، تثبيت الموقع، حفظ دبوس، المحفوظات، مشاركة، 3D، قلب الخريطة، تكبير +/-)', 'Floating Map Controls (Layers, Compass, 3-State Location, Save Pin, Saved List, Share, 3D, Flip, Zoom +/-)', {
    loc: ['حافة الخريطة (الشريط الجانبي العمودي المصمم بأسلوب خرائط جوجل، مع زر الطبقات والبوصلة في الأعلى).', 'Map viewport edge (Google Maps-style vertical control rail plus top Layers & Compass controls).'],
    fn: ['يوفر تحكماً كاملاً بالخريطة بضغطة واحدة: تبديل الطبقة (هجين/قمر/تضاريس/شوارع)، تفعيل المباني 3D، قياس المسافة، حفظ بلاطات أوفلاين، تثبيت الشمال أو التتبع حسب اتجاه البوصلة، حفظ دبوس باسم وتصنيف، وعرض المجسم تحت الأرض بقلب الخريطة.', 'Provides one-tap control over layers (Hybrid/Satellite/Terrain/Streets), 3D buildings, distance measurement, offline tile caching, compass-aligned tracking, named pin saving, and underground 3D flip mode.'],
    states: ['زر الموقع (#gBtnLoc) يعمل بـ 3 أوضاع متتابعة: (1) إيقاف، (2) توسيط ومتابعة الموقع، (3) تدوير الخريطة تلقائياً مع اتجاه البوصلة مع مخروط الاتجاه الأزرق.', 'Location button (#gBtnLoc) cycles through 3 states: (1) Off, (2) Follow blue dot, (3) Compass heading rotation with live direction cone.'],
    steps: [
      ['اضغط «🗺️ الطبقات» لاختيار نوع الخريطة (هجين / قمر صناعي / تضاريس / شوارع) وتفعيل المباني 3D أو مسطرة المسافة أو حفظ خريطة المنطقة أوفلاين.', 'اضغط «🧭 البوصلة» لإعادة الخريطة فوراً لاتجاه الشمال الحقيقي (0°).', 'اضغط «🔵 موقعي» مرة لتوسيط الخريطة على موقعك، ومرة ثانية لتفعيل التدوير التلقائي حسب البوصلة (سحب الخريطة باليد يفك التثبيت تلقائياً).', 'اضغط «📍 حفظ دبوس» لتثبيت موقع أثري/جيولوجي باسم وملاحظة وأيقونة داخل قوائمك المفضلة.', 'اضغط «🧊 3D» لتمييل الخريطة بزاوية 62°، واضغط «🔄 قلب الخريطة» لرؤية قطاع العمق ثلاثي الأبعاد مباشرة أسفل سطح الخريطة مع أزرار التدوير ↺ و↻.'],
      ['Click "🗺️ Layers" to switch map styles, toggle 3D buildings, open distance measure, or cache offline desert tiles.', 'Click "🧭 Compass" to snap map bearing back to True North (0°).', 'Click "🔵 My Location" once to center/follow, and a second time for compass-heading rotation (dragging unlocks automatically).', 'Click "📍 Save Pin" to bookmark a field target with custom icon, note, and list assignment.', 'Click "🧊 3D" for 62° perspective tilt, and "🔄 Flip Map" to reveal the underground 3D section directly beneath the map with ↺ / ↻ rotation buttons.']
    ],
    locks: ['عند إغلاق الخريطة (`MAP_OFF`)، تُحجب أدوات الخريطة وتظهر الشاشة السوداء الميدانية؛ وأي أداة تحتاج الخريطة تنبّهك برسالة واضحة عبر `mapNeed()`.', 'When Map is switched off (`MAP_OFF`), map-only tools notify clearly via `mapNeed()`.'],
    tip: ['احفظ بلاطات المنطقة أوفلاين («📥 حفظ خريطة المنطقة للأوفلاين») بينما لديك إنترنت قبل التوجه للصحراء؛ يخزّن النظام حتى 1600 بلاطة محلياً في `TILE_CACHE`.', 'Cache desert map tiles ("📥 Save area map for offline use") before leaving network coverage; up to 1,600 tiles persist locally in `TILE_CACHE`.']
  }));

  // ==================== CHAPTER 7: BLACK FIELD SCREEN MODE (MAP_OFF) ====================
  sections.push(chap(7,
    'العمل بدون خريطة — الشاشة السوداء الميدانية المقسمة (MAP_OFF)',
    'Mapless Field Operation — Split Black Field Screen (MAP_OFF)',
    'في المواقع التي لا تتوفر فيها خرائط أو على الأجهزة محدودة الرسوميات (أو بدون WebGL)، يتيح زر **«🗺️ الخريطة مفعّلة / ⬛ الخريطة مغلقة»** التحول الفوري إلى الشاشة السوداء المقسمة عالية التباين التي تعرض كل تفاصيل الحقن والأقطاب والقراءات والمخرجات 2D/3D بوضوح فائق تحت الشمس.',
    'Where maps are unnecessary or WebGL is unavailable, toggling **"🗺️ Map On / ⬛ Map Off"** switches immediately to the high-contrast Split Black Field Screen displaying live electrode status, injection waveforms, real-time readings, and 2D/3D output diagrams.'));
  sections.push('@@SVG:ui:mapoff@@');

  sections.push(ctrlCard('7.1', 'زر تفعيل/إغلاق الخريطة (#btnToggleMap) وأقسام الشاشة السوداء', 'Map Toggle (#btnToggleMap) & Black Field Screen Panels', {
    loc: ['في شريط التشغيل السريع أسفل مساحة العرض (#fieldActionBar) وكذلك على شاشة الدخول.', 'In the field action bar (#fieldActionBar) and on the splash entry screen.'],
    fn: ['يبدّل بين عرض الخريطة الحية وعرض الشاشة السوداء الميدانية المقسمة إلى: (1) شريط الأقطاب E1..En وحالة حقن A–B وقياس M–N بالأسهم والأقواس، (2) موجة الحقن الثنائية الحية، (3) مخطط القراءات الجارية، (4) مخطط المستخرجات السفلي 2D (في وضع الخط) أو 3D (في وضع المربع).', 'Switches between Live Map and the Split Black Field Screen: (1) Electrode strip E1..En with live A–B injection and M–N potential arcs, (2) Live bipolar pulse plot, (3) Live apparent resistivity stream, and (4) Automatic 2D/3D subsurface results view below.'],
    states: ['أخضر/سماوي «🗺️ الخريطة: مفعّلة» • داكن «⬛ الخريطة: مغلقة».', 'Active: "🗺️ Map: on" • Closed: "⬛ Map: closed".'],
    steps: [
      ['اضغط زر الخريطة لإغلاقها والدخول للشاشة السوداء المقسمة.', 'تابع شريط الأقطاب العلوي: الأقطاب الخضراء سليمة (<2kΩ)، الصفراء متوسطة (2–5kΩ)، والحمراء تحتاج ترطيباً (>5kΩ).', 'أثناء المسح راقب قوس الحقن الأحمر بين A وB وقوس القياس السماوي بين M وN لكل قراءة.', 'يمكنك في وضع الشاشة السوداء إجراء مسح خط كامل أو مسح مربع 3D كامل عبر إدخال الأبعاد رقمياً بدون أي حاجة للخريطة.'],
      ['Press the Map toggle to enter the Split Black Field Screen.', 'Monitor the top electrode bar: green (<2 kΩ), yellow (2–5 kΩ), red (>5 kΩ needing repair).', 'During scanning, watch the active red A–B current arc and cyan M–N voltage arc update live.', 'Both 2D line scans and full 3D square surveys run completely without maps via numeric dimensions.']
    ],
    locks: ['يمكن التبديل بين الخريطة والشاشة السوداء في أي وقت دون فقدان أي قراءة أو إيقاف المسح.', 'Toggling between Map and Black Screen never loses data or interrupts scanning.'],
    tip: ['الشاشة السوداء تستهلك طاقة أقل بكثير من خرائط WebGL 3D وتطيل عمر بطارية الحاسوب الميداني في الصحراء.', 'Black Field Screen consumes significantly less GPU power than 3D WebGL maps, extending field battery life.']
  }));

  sections.push(T(`### 7.2 «طريقة الحقن»: رسم متحرك لكل مصفوفة
اضغط زر «▼ طريقة الحقن» (\`#btnArrGuide\`) أعلى الشاشة بجانب «المهام». الرسم يمر بكل قراءات المصفوفة على أوتاد مسحك (24 على الأكثر) وبترتيب التشغيل نفسه. وأثناء المسح يعرض القراءة التي تُحقن الآن. اللوحة تفتح على المصفوفة الحالية. من القائمة (\`#fvGSel\`) تعرض أي مصفوفة أخرى دون تغيير المسح، ومن «سرعة العرض» (\`#fvGSpeed\`) تختار سرعة الحركة، وعند الإغلاق ترجع إلى الحالية. يمكن سحب الزر إلى أي جانب. وكل المصفوفات معًا في الإعدادات ثم «طريقة حقن المصفوفات».
- **الدائرة الحمراء (الحقن):** A = حقن +، وB = حقن −. **الدائرة الزرقاء (القياس):** M = قياس +، وN = قياس −.
- **المسافات:** الأصفر مسافة ثابتة، والأخضر مسافة تكبر لزيادة العمق. الأرقام بالمتر محسوبة من مسافة مسحك الحالي.
- **القطبية:** A موجب وB سالب في النبضة الموجبة، وتنعكس في السالبة. الجهد المقاس هو M ناقص N.
- **المثلث الأصفر:** قطب بقي في مكانه منذ القراءة السابقة. **السهم الأخضر:** قطب يتحرك واتجاه حركته. **∞:** قطب بعيد عن الخط. **النقطة البيضاء:** مكان القراءة وعمقها المتوسط.
- **العملية الواحدة:** سلسلة القراءات التي تزيد العمق من مكان واحد. الأوتاد نفسها لا تُنقل من الأرض، والجهاز هو الذي يبدّل أدوارها. البرنامج يرتب القراءات من الأقل عمقًا إلى الأعمق، فالمسح والرسم المتحرك ينهيان عمقًا واحدًا على طول الخط ثم ينزلان للتالي. الجدول يصف زيادة العمق من مكان واحد.
| المصفوفة | الترتيب على الخط | ثابت | يتحرك | في العملية الواحدة
${guideTable()}
- **Pole-Pole:** إذا كان B وN في جهتين متعاكستين على 20 مثل أطول مسافة بين A وM فالخطأ نحو 7.5% في أطول قراءة، وعلى 30 مثلًا نحو 5%. هذا حساب من المعادلة لأرض متجانسة، وليس حدًا مضمونًا في الموقع.
- **Pole-Dipole:** B على 5 أمثال أطول مسافة بين A وM على الأقل، ويفضل عموديًا على الخط.
! لا تلمس أي قطب أو سلك أثناء الحقن، ومنها الأقطاب البعيدة. يقف شخص عند كل قطب بعيد أو يوضع حوله تحذير.`,
`### 7.2 "Injection method": a moving drawing of every array
Press the "▼ Injection method" grip (\`#btnArrGuide\`) at the top of the screen beside Tasks. The drawing runs through every reading of the array on the stakes of your survey (24 at most), in the order in which the survey takes them. During the survey it shows the reading being injected now. The panel opens on the present array. The list (\`#fvGSel\`) shows any other array without changing the survey, and "Drawing speed" (\`#fvGSpeed\`) sets how fast it moves; closing the panel goes back to the present one. The grip can be dragged to any side. All arrays together are in Settings, "Injection methods of the arrays".
- **Red circle (injection):** A = injection +, B = injection −. **Blue circle (measuring):** M = measuring +, N = measuring −.
- **Distances:** yellow stays fixed, green grows to go deeper. The metres come from the spacing of your present survey.
- **Polarity:** A is positive and B negative in the positive pulse; they are reversed in the negative one. The measured voltage is M minus N.
- **Yellow triangle:** has stayed in its place since the reading before. **Green arrow:** moves, and in which direction. **∞:** remote electrode. **White dot:** place and median depth of the reading.
- **One operation:** the series of readings that goes deeper from one place. The stakes themselves are not moved in the ground; the instrument changes their roles. The program orders the readings from shallow to deep, so the survey and the moving drawing finish one depth along the line and then go to the next. The table describes going deeper from one place.
| Array | Order on the line | Fixed | Moves | Within one operation
${guideTable()}
- **Pole-Pole:** with B and N on opposite sides at 20 times the longest A–M distance, the longest reading has an error of about 7.5%; at 30 times, about 5%. This is calculated from the equation for uniform ground; it is not a guaranteed limit on site.
- **Pole-Dipole:** B at 5 times the longest A–M distance or more, best at right angles to the line.
! Do not touch any electrode or cable during injection, the remote ones included. Keep a person or a warning at every remote electrode.`));

  // ==================== CHAPTER 8: DEPTH, ELECTRODES, SPACING & ARRAY ====================
  sections.push(chap(8,
    'ضبط العمق المستهدف، عدد الأقطاب، المسافة البينية، والمصفوفات العلمية',
    'Target Depth, Electrode Count, Spacing & Scientific Array Configuration',
    'يُعد تصميم هندسة الخط أهم خطوة علمية قبل بدء أي قياس. يوفر قسم «🎯 العمق المطلوب والمصفوفة والأقطاب» في قائمة التحكم حسابات فورية لأقصى عمق متوسط فعلي استناداً إلى تكامل حساسية Edwards (1977) الحقيقي لكل مصفوفة.',
    'Line geometry design is the single most critical scientific step before scanning. The Target Depth, Array & Electrodes section in Control computes exact median depth reach using the Edwards (1977) sensitivity integral for each array.'));
  sections.push('@@SVG:arr:full_matrix@@\n@@SVG:arr:wenner@@\n@@SVG:arr:wenner_beta@@\n@@SVG:arr:wenner_gamma@@\n@@SVG:arr:schlumberger@@\n@@SVG:arr:dipole@@\n@@SVG:arr:pole_dipole@@\n@@SVG:arr:pole_pole@@\n@@SVG:arr:gradient@@\n@@SVG:arr:square@@');

  sections.push(ctrlCard('8.1', 'حقل العمق المستهدف (#inpTargetDepth) ومؤشر التغطية وزر الضبط التلقائي للعمق', 'Target Depth (#inpTargetDepth), Coverage Indicator & Auto-Fit Depth Button', {
    loc: ['قائمة التحكم (#lineToolsBody) ← بطاقة «🎯 العمق المطلوب والمصفوفة والأقطاب».', 'Control panel (#lineToolsBody) → "🎯 Target depth, array and electrodes" card.'],
    fn: ['يحدد العمق المطلوب استكشافه بالمتر، ويقارنه لحظياً بأقصى عمق متوسط فعلي للخط (`maxReachM()`). وعند الضغط على «⚡ ضبط المصفوفة والمسافة للعمق» يحسب البرنامج المسافة `a` المثالية لتحقيق العمق المطلوب بدقة.', 'Sets desired investigation depth in metres and compares it live against true greatest median reach (`maxReachM()`). Clicking "⚡ Fit array and spacing to depth" solves the exact spacing `a` needed to reach that depth.'],
    states: ['أخضر «✓ يغطي العمق»: الخط يصل للعمق المستهدف • أصفر/برتقالي «⚠️ الخط الحالي يصل X م فقط»: تحتاج لزيادة المسافة `a` أو عدد الأقطاب أو اختيار مصفوفة أعمق مثل Pole-Dipole أو Pole-Pole.', 'Green "✓ Covers the depth": line reaches target • Amber warning: increase spacing `a`, electrode count, or switch to a deeper array such as Pole-Dipole or Pole-Pole.'],
    steps: [
      ['أدخل العمق المتوقع للهدف بالمتر (مثلاً 25 م).', 'انظر لمؤشر «أقصى عمق» أسفل الحقل؛ إن كان أقل من 25 م اضغط «⚡ ضبط المصفوفة والمسافة للعمق».', 'تحقق من طول الخط الكلي الناتج `L = (N - 1) × a` وتأكد من ملاءمته للمساحة المتاحة في الموقع.', 'إذا كان الموقع ضيقاً جداً، غيّر المصفوفة إلى `Pole-Dipole (Fwd + Rev)` أو `Pole-Pole` لزيادة العمق بنفس طول الخط.'],
      ['Enter expected target depth in metres (e.g., 25 m).', 'Check the live max-depth badge; if below target, click "⚡ Fit array and spacing to depth".', 'Verify total line length `L = (N - 1) × a` fits your physical site.', 'On tight sites, switch to `Pole-Dipole (Fwd + Rev)` or `Pole-Pole` to achieve greater depth within a shorter line.']
    ],
    locks: ['مقفول أثناء المسح الجاري أو غير المحفوظ (`scanLocked()`).', 'Locked while a survey is running or unfinished (`scanLocked()`).'],
    tip: ['لا تكتفِ بأقصى عمق نظري يساوي عمق الهدف بالضبط؛ اجعل أقصى عمق للخط أكبر بـ 20–30% من عمق الهدف ليظهر الهدف محاطاً بوضوح من الأسفل أيضاً.', 'Always plan line reach 20–30% deeper than the target so the bottom boundary of the anomaly is also resolved.']
  }));

  sections.push(ctrlCard('8.2', 'اختيار عدد الأقطاب (#selCount)، وحدة المسافة (#selUnit)، المسافة البينية (#inpSpacing) و±0.25', 'Electrode Count (#selCount), Unit (#selUnit), Spacing (#inpSpacing) & ±0.25 Steppers', {
    loc: ['قائمة التحكم ← بطاقة العمق والمصفوفة والأقطاب.', 'Control panel → Depth, array & electrodes card.'],
    fn: ['يدعم 9 أعداد قياسية للأقطاب (`4, 8, 16, 24, 32, 48, 64, 96, 128`، والافتراضي 16 قطباً)، مع اختيار الوحدة بالمتر (خطوة 0.25 م) أو السنتيمتر (خطوة 0.25 سم للنماذج الدقيقة والاختبارات المختبرية).', 'Supports 9 standard electrode counts (`4, 8, 16, 24, 32, 48, 64, 96, 128`, default 16) with spacing in metres (0.25 m step) or centimetres (0.25 cm step for lab/shallow high-res work).'],
    states: ['تتحدث مواقع جميع الأقطاب على الخريطة وعدد القراءات وزمن الحقن التقديري فور أي تغيير.', 'Electrode positions on map, reading count, and estimated scan time update instantaneously.'],
    steps: [
      ['اختر عدد الأقطاب المطابق لكابلك الفعلي (مثلاً 16 أو 32 أو 64 قطباً).', 'اختر وحدة المسافة (`متر` للاستكشاف الميداني أو `سم` للفحص السطحي الدقيق).', 'أدخل المسافة `a` يدوياً أو استخدم زري `−0.25` و`+0.25` للضبط الدقيق.'],
      ['Select the electrode count matching your physical cable (e.g., 16, 32, or 64).', 'Choose distance unit (`Metres` for field surveys or `cm` for ultra-shallow/lab testing).', 'Type spacing `a` or nudge with `−0.25` / `+0.25`.']
    ],
    locks: ['مقفول أثناء المسح الجاري أو المربع غير المحفوظ (`scanLocked()`).', 'Locked during active or unsaved scans (`scanLocked()`).'],
    tip: ['لرصد هدف عرضه `W` بوضوح، حافظ على `a ≤ W / 1.5` (معيار أخذ العينات المكاني Nyquist).', 'To resolve a target of width `W`, maintain `a ≤ W / 1.5` (spatial Nyquist criterion).']
  }));

  sections.push(ctrlCard('8.3', 'قائمة المصفوفات العلمية الـ 10 (#selArray) وقائمة سيناريو المحاكاة (#selScen)', '10 Scientific ERT Arrays (#selArray) & Synthetic Scenario Selector (#selScen)', {
    loc: ['قائمة التحكم ← بطاقة العمق والمصفوفة، ومرايا متزامنة في شريط المهام.', 'Control panel → Depth & array card, synchronized via `[data-sync="selArray"]`.'],
    fn: ['تتيح اختيار أي من المصفوفات الخطية العشر بأسمائها العلمية الدولية: `Full Matrix`, `Wenner-Alpha`, `Wenner-Beta`, `Wenner-Gamma`, `Wenner-Schlumberger`, `Dipole-Dipole`, `Multi-Gradient`, `Pole-Dipole (Fwd + Rev)`, `Pole-Pole`, `Reciprocal QC`. وتتحكم قائمة السيناريو في نموذج الأرض الاصطناعي للمحاكاة فقط.', 'Selects any of the 10 collinear scientific ERT arrays by international name (`Full Matrix` through `Reciprocal QC`). The scenario dropdown selects the synthetic ground model used for simulation only.'],
    states: ['الأسماء العلمية ثابتة في كل اللغات (`data-raw="1"`)؛ ويُعاد بناء جدول القراءات وإعادة حساب كل معامل `K` وعمق `z` فوراً.', 'Scientific names stay invariant across all languages (`data-raw="1"`); all readings, `K` factors, and depths rebuild immediately.'],
    steps: [
      ['افتح قائمة المصفوفات واختر المصفوفة المناسبة لهدفك (راجع الكتاب الأكاديمي للمصفوفات أو استشر المتحدث الذكي AI).', 'تأكد من عدد القراءات الناتج والعمق الأقصى المتوسط.', 'في حالة `Pole-Dipole` و`Pole-Pole` راعِ شروط غرس الأقطاب البعيدة (B وN) الميدانية.'],
      ['Choose the array suited to your geological target (consult the Arrays Textbook or AI Voice Planner).', 'Verify total reading count and greatest median depth.', 'For `Pole-Dipole` and `Pole-Pole`, observe the mandatory remote electrode placement distances in the field.']
    ],
    locks: ['مقفول أثناء المسح الجاري (`scanLocked()`).', 'Locked while a scan is active or unfinished (`scanLocked()`).'],
    tip: ['مصفوفتا `Equatorial Dipole-Dipole` و`Square Array (α/β)` مشروحتان علمياً في المكتبة فقط لأن أقطابهما لا تقع على خط مستقيم واحد.', '`Equatorial Dipole-Dipole` and `Square Array (α/β)` are documented in the Library only because their electrodes are not collinear on a single line.']
  }));

  // ==================== CHAPTER 9: LINE GEOMETRY, AZIMUTH & BENT LINES ====================
  sections.push(chap(9,
    'تخطيط الخط على الخريطة، زاوية الاتجاه، والخطوط المنحنية وتحريك الأقطاب',
    'Map Line Placement, Azimuth Angle, Single-Electrode Offset & Bent-Line Geometry',
    'في الواقع الميداني غالباً ما تعترض خط الأقطاب أشجار أو صخور أو مبانٍ أو طريق، مما يضطر الفريق لانحناء الخط. يعالج ERT PRO AI 4000 الخطوط المنحنية بدقة علمية كاملة عبر حساب المعامل الهندسي `K` والعمق المتوسط `z` من المسافات الحقيقية بين الإحداثيات الفعلية لكل قطب (`distanceLL`).',
    'Real field sites frequently contain obstacles such as trees, boulders, walls, or roads that force curved lines. ERT PRO AI 4000 handles bent lines rigorously by computing both geometric factor `K` and median depth `z` from exact geodesic inter-electrode distances (`distanceLL`).'));

  sections.push(ctrlCard('9.1', 'تحديد البداية والنهاية (#btnPickLineTop)، زاوية الخط، والإزاحة يميناً/يساراً', 'START/END Picker (#btnPickLineTop), Line Azimuth & Lateral Shift', {
    loc: ['شريط التشغيل السريع (`📍 بداية/نهاية`) وقائمة التحكم ← بطاقة «🧭 زاوية الخط من البداية (START) + الإزاحة».', 'Field action bar (`📍 Start / End`) and Control panel → Line angle & offset card.'],
    fn: ['يتيح رسم الخط بنقرتين على الخريطة (البداية START ثم النهاية END) لحساب المسافة الكلية والزاوية والمسافة بين الأقطاب تلقائياً، أو تدوير الخط بزاوية دقيقة 0°–360°، أو إزاحته جانبياً (`◀ خط يسار` / `خط يمين ▶`).', 'Places the line via two taps on the map (START then END) to auto-compute length, azimuth, and spacing `a`, or rotates the line precisely 0°–360° and shifts it laterally (`◀ Line left` / `Line right ▶`).'],
    states: ['أثناء الالتقاط يظهر إشعار مرقم «1️⃣ اضغط لتحديد START» ثم «2️⃣ اضغط لتحديد END».', 'During pick mode, step prompts guide "1️⃣ Tap START" then "2️⃣ Tap END".'],
    steps: [
      ['اضغط «📍 بداية/نهاية» ثم المس الخريطة في نقطة القطب الأول `E1`.', 'المس نقطة القطب الأخير `En`؛ يحسب البرنامج المسافة الكلية والزاوية و`a` تلقائياً.', 'لتدوير الخط حول `START` استخدم منزلق الزاوية أو حقل الدرجة.', 'للمسح الموازي السريع استخدم `◀ خط يسار` أو `خط يمين ▶` لإزاحة الخط بمقدار مسافة محددة.'],
      ['Press "📍 Start / End" and tap the map at electrode `E1`.', 'Tap the last electrode `En`; total distance, bearing, and `a` calculate automatically.', 'Use the angle slider to rotate around `START`.', 'Use `◀ Line left` / `Line right ▶` to step the line laterally for parallel profiles.']
    ],
    locks: ['محمي بقفل `lineLocked()` أثناء المسح الجاري بحيث لا يمكن تحريك الخط أو تدويره أو إعادة التقاطه قبل إنهاء المسح أو إعادة ضبطه.', 'Protected by `lineLocked()` during an active scan so the line cannot move, rotate, or re-pick mid-survey.'],
    tip: ['يمكنك تثبيت نقطة البداية `START` مباشرة على موقعك الفعلي بضغطة واحدة عبر «📍 ابدأ الخط من موقعي» في قسم GPS.', 'Snap `START` straight to your live GPS coordinates with one click on "📍 Start the line at my position".']
  }));

  sections.push(ctrlCard('9.2', 'تحريك إلكترود واحد (#bendMode=single) ونطاق الانحناء (#bendMode=range)', 'Single Electrode Offset & Curved/Bent-Line Range Mode', {
    loc: ['قائمة التحكم ← بطاقة «↪ تحريك إلكترود أو بداية/نهاية انحناء».', 'Control panel → Move electrode or bend start/end card.'],
    fn: ['يمكّنك من إزاحة قطب واحد يمين/يسار الخط لتفادي عائق موضعي، أو تحديد نطاق من الأقطاب (`بداية التحريك` إلى `نهاية التحريك`) لإحداث انحناء منتظم مع بقاء المسافة بين الأقطاب ثابتة، وإعادة حساب `K` و`z` من الإحداثيات الفعلية (`distanceLL`).', 'Offsets a single electrode around a local obstacle, or defines a bend range (`Move start` to `Move end`) while preserving exact inter-electrode spacing and recomputing `K` and `z` via `distanceLL`.'],
    states: ['تتحرك النقاط الممثلة للأقطاب فوراً على الخريطة مع إظهار إزاحة كل قطب في سجل الإحداثيات.', 'Electrode markers update live on the map and record exact offset values in the Coordinates Log.'],
    steps: [
      ['اختر «📌 إلكترود واحد» وحدد رقم القطب (أو اضغط «👆 اختر من الخريطة» ثم المس القطب).', 'أو اختر «↪ بداية ونهاية» لتحديد نطاق انحناء على الخط.', 'استخدم أزرار «⤴ يسار الخط»، «➖ مستقيم»، و«يمين الخط ⤵» أو منزلق مقدار الإزاحة بالمتر.', 'اضغط «➖ مستقيم» في أي وقت لإلغاء الانحناء وإعادة الخط مستقيماً تماماً.'],
      ['Choose "📌 Single electrode" and select the electrode index (or click "👆 Pick on the map").', 'Or choose "↪ Start and end" to bend a range of electrodes smoothly.', 'Use "⤴ Left of line", "➖ Straight", and "Right of line ⤵" or the offset slider.', 'Click "➖ Straight" anytime to clear all bends back to a straight line.']
    ],
    locks: ['مقفول بقفل `lineLocked()` أثناء المسح؛ ويطلب تفعيل الخريطة عبر `mapNeed()` عند الضغط على أداة الالتقاط من الخريطة أثناء وضع `MAP_OFF`.', 'Guarded by `lineLocked()` during scanning, and invokes `mapNeed()` if map picking is pressed while Map is off.'],
    tip: ['تصدّر إحداثيات الأقطاب المنحنية الحقيقية تلقائياً في ملفات `CSV` و`KML` وتقرير المشروع.', 'Bent-line real coordinates are preserved automatically in exported `CSV`, `KML`, and HTML/PDF reports.']
  }));

  // ==================== CHAPTER 10: INJECTION, STACKING & FIELD ACTION BAR ====================
  sections.push(chap(10,
    'إعدادات الحقن، التكديس، وشريط التشغيل الميداني السريع',
    'Injection Pulse Timing, Stacking & Field Action Bar',
    'يتحكم شريط التشغيل السريع (`#fieldActionBar`) أسفل الخريطة مباشرة في دورة العمل الميدانية اليومية: فحص التلامس، إصلاح الأقطاب، بدء المسح، الإيقاف المؤقت، إعادة المسح، التبديل بين 2D/3D، وحفظ التصوير.',
    'The field action bar (`#fieldActionBar`) directly beneath the map drives the core daily workflow: contact check, stake repair, scan execution, pause/resume, reset, 2D/3D toggle, and saving.'));
  sections.push('@@SVG:ui:actionbar@@');

  sections.push(ctrlCard('10.1', 'مدة الحقن T_on (#inpTon)، التكديس (#selStacks)، وسرعة المحاكاة (#selSpeed)', 'Injection Time T_on (#inpTon), Stacking (#selStacks) & Simulation Speed (#selSpeed)', {
    loc: ['قائمة التحكم ← بطاقة «⚡ مدة الحقن والنبضة الثنائية (T_on / IP)».', 'Control panel → Injection time & bipolar pulse card.'],
    fn: ['يضبط زمن النبضة الموجبة والسالبة `T_on` (بالمللي ثانية: 250 إلى 4000 ms) وفترة السكون `IP` بينهما لإلغاء جهد الاستقطاب الذاتي SP، وعدد مرات تكرار القياس `Stack` (`1×, 2×, 4×, 8×`) لخفض الضوضاء بمقدار `1/√N`، وسرعة عرض المحاكاة (`1×`, `20×`, `100×`, `⚡ فوري`).', 'Configures bipolar pulse duration `T_on` (250–4000 ms) with off-time IP window to cancel Self-Potential (SP), stacking repeats (`1×, 2×, 4×, 8×`) reducing random noise by `1/√N`, and simulation replay speed (`1×`, `20×`, `100×`, `⚡ Instant`).'],
    states: ['يعرض سطر الدورة الحي الصيغة مثل: «دورة: +1.0s / IP 0.5s / -1.0s» والوقت الإجمالي المتوقع للخط.', 'Live cycle summary displays waveform timing (e.g., `+1.0s / IP 0.5s / -1.0s`) and estimated total line duration.'],
    steps: [
      ['اضبط `T_on = 1000 ms` كقيمة بداية (مضاعف تام لدورة شبكة الكهرباء 50/60Hz لرفض التداخل).', 'في التربة الجافة أو مع `Dipole-Dipole` ارفع التكديس إلى `4×` أو `8×`.', 'اختر سرعة المحاكاة المناسبة للتدريب أو المعاينة السريعة (`⚡ فوري` لإظهار النتيجة كاملة فوراً).'],
      ['Set `T_on = 1000 ms` as a starting value (exact multiple of 50/60 Hz mains cycles for powerline rejection).', 'In dry ground or with `Dipole-Dipole`, increase stacking to `4×` or `8×`.', 'Choose simulation speed (`⚡ Instant` completes simulated readings immediately).']
    ],
    locks: ['يحافظ القفل على استقرار زمن المسح أثناء التنفيذ، ولا يؤثر تغيير سرعة المحاكاة على معادلات الفيزياء.', 'Changing simulation speed affects playback rate only, never physical calculations.'],
    tip: ['في الاستكشاف المعدني (الكبريتيدات والذهب المصاحب)، استخدم `T_on = 1500–2000 ms` مع جهاز يقيس IP، لأن الحقن الأطول يشحن الأرض أكثر. هذا الإصدار لا يقيس IP.', 'For disseminated sulfides and mineralized veins, use `T_on = 1500–2000 ms` with an instrument that measures IP, because longer injection charges the ground more. This version does not measure IP.']
  }));

  sections.push(ctrlCard('10.2', 'أزرار شريط التشغيل السريع: فحص الأقطاب ⚡، إصلاح 💧، تشغيل/إيقاف ▶/⏸، إعادة ↺، 2D/3D، حفظ 💾، وخط القراءات الحي', 'Field Action Bar: Check ⚡, Fix 💧, Run/Pause ▶/⏸, Reset ↺, 2D/3D, Save 💾 & Live Readings Ticker', {
    loc: ['الشريط الأفقي المباشر أسفل الخريطة (#fieldActionBar).', 'Horizontal bar directly beneath the map (#fieldActionBar).'],
    fn: ['يدير دورة المسح كاملة دون الحاجة لفتح القوائم: فحص مقاومة تلامس الأقطاب، ترطيب وإصلاح الأقطاب الحمراء، بدء واستئناف وإيقاف المسح، إعادة التصفير، فتح استوديو 2D/3D، وحفظ المسح باسم.', 'Drives the complete survey lifecycle without opening menus: contact resistance check, fixing red electrodes, run/pause/resume, reset, 2D/3D studio toggle, and named saving.'],
    states: ['زر التشغيل يتحول أثناء العمل إلى «⏸ إيقاف مؤقت» وعند الإيقاف يتحول إلى «▶ استئناف»؛ وبجانبه شريط قراءات الإلكترودات المباشر يعرض القطب النشط والعمق والمقاومة.', 'Run toggles to "⏸ Pause" while active and "▶ Resume" when paused; the adjacent live ticker shows active electrodes, depth, and resistivity.'],
    steps: [
      ['ابدأ دائماً بالضغط على «⚡ فحص الأقطاب» قبل أي مسح.', 'إذا ظهرت أقطاب حمراء (>5 kΩ)، عالجها ميدانياً ثم اضغط «💧 إصلاح» وأعد الفحص.', 'اضغط «▶ تشغيل المسح» وراقب تقدم النسبة المئوية وتشكّل المقطع الجيوفيزيائي لحظة بلحظة.', 'لإيقاف مؤقت لفحص سلك أو استراحة: اضغط «⏸ إيقاف مؤقت» ثم «▶ استئناف» لاحقاً.', 'بعد الاكتمال اضغط «💾 حفظ التصوير» لإعطاء المسح اسماً وحفظه في الأرشيف.'],
      ['Always start with "⚡ Check electrodes" before scanning.', 'If red stakes (>5 kΩ) appear, condition the soil then click "💧 Fix" and re-verify.', 'Click "▶ Run survey" and watch progress percentage and live cross-section formation.', 'Click "⏸ Pause" anytime to inspect cables, then "▶ Resume" to continue.', 'Once finished, click "💾 Save Scan" to assign a project name and archive it.']
    ],
    locks: ['إذا كان قفل العطل `FAULT_LATCHED` نشطاً، يمنع زر التشغيل بدء المسح ويطلب فك القفل يدوياً بالرقم السري من نافذة الأمان.', 'If `FAULT_LATCHED` is active, Run Survey refuses to start until manually cleared via the 3-step PIN reset in Safety.'],
    tip: ['يمكنك فتح «شريحة العمق» و«شفافية الخريطة» و«شفافية التصوير» من قائمة التحكم أثناء مشاهدة النتائج لمقارنة الشذوذ مباشرة مع معالم سطح الأرض.', 'Adjust Depth Slice, Map Opacity, and Imaging Opacity in Control to compare subsurface anomalies directly against surface landmarks.']
  }));

  // ==================== CHAPTER 11: CONTACT RESISTANCE DIAGNOSTICS ====================
  sections.push(chap(11,
    'نافذة فحص مقاومة تلامس الأقطاب (Contact Resistance Modal)',
    'Electrode Contact Resistance Diagnostics Modal (openModal("rc"))',
    'جودة تلامس الأوتاد المعدنية مع التربة تحدد نصف نجاح مسح المقاومة الكهربية. توفر نافذة «⚡ مقاومة الأقطاب» (`openModal("rc")`) رسماً بيانياً دقيقاً بالأعمدة لكل قطب من `E1` حتى `En` مع عتبات الألوان القياسية.',
    'Electrode-to-ground contact quality determines half the success of any ERT survey. The Contact Resistance modal (`openModal("rc")`) plots an exact bar chart for every electrode `E1..En` against color-coded engineering thresholds.'));

  sections.push(ctrlCard('11.1', 'مخطط مقاومة التلامس (#rcModC) وعتبات الألوان وزر إصلاح الأقطاب الحمراء', 'Contact Resistance Chart (#rcModC), Thresholds & Fix Red Electrodes Button', {
    loc: ['قائمة المهام ← «⚡ مقاومة الأقطاب» (أو عبر الضغط على شريط الأقطاب).', 'Tasks panel → "⚡ Electrode resistance".'],
    fn: ['يرسم بدقة شاشة كاملة (`prepCanvas`) قيمة مقاومة التلامس `Rc` بالكيلو أوم لكل قطب مع خطين مرجعيين عند `2 kΩ` و`5 kΩ`، ويوفر زر «💧 إصلاح الأقطاب الحمراء» لإعادة فحص الأقطاب بعد المعالجة الميدانية.', 'Draws crisp scaled bars (`prepCanvas`) of contact resistance `Rc` (kΩ) for every electrode with `2 kΩ` and `5 kΩ` reference lines plus a "💧 Fix the red electrodes" re-verification control.'],
    states: ['أخضر (<2 kΩ): ممتاز • أصفر (2–5 kΩ): مقبول • أحمر (>5 kΩ): تلامس رديء يرفع الضوضاء وخطأ RMS. الحدان 2 و5 kΩ اختيار هذا البرنامج: لا يوجد حد واحد منشور لكل المواقع، لأن المقاومة تتغير مع نوع الأرض (Groundwater Project، القسم 3.1).', 'Green (<2 kΩ): excellent • Yellow (2–5 kΩ): acceptable • Red (>5 kΩ): poor contact causing noise and elevated misfit. The limits of 2 and 5 kΩ are the choice of this program: there is no one published limit for every site, because contact resistance varies with the ground (Groundwater Project, section 3.1).'],
    steps: [
      ['افتح «⚡ مقاومة الأقطاب» بعد غرس الأوتاد وتوصيل الكابلات.', 'حدد أرقام الأقطاب الحمراء أو الصفراء المرتفعة من الرسم البياني.', 'ميدانياً: اغرس الوتد 25–30 سم، واسكب محلول ماء وملح أو طين بنتونيت حول القطب، أو استخدم قطبين موصلين معاً في الصخر الصلد.', 'اضغط «💧 إصلاح الأقطاب الحمراء» وأعد التحقق حتى تصبح جميع الأقطاب خضراء.'],
      ['Open "⚡ Electrode resistance" after driving stakes and clipping take-outs.', 'Note any red or high-yellow electrode numbers on the bar chart.', 'In the field: drive stakes 25–30 cm deep, pour salt-water or bentonite slurry, or twin two stakes in hard rock.', 'Press "💧 Fix the red electrodes" and recheck until all bars are green.']
    ],
    locks: ['قراءة تشخيصية آمنة ومصممة للعمل حتى مع تكبير الواجهة 125%–150% على شاشة 1280×720.', 'Safe read-only diagnostic view scaled cleanly at 125%–150% UI zoom.'],
    tip: ['تُدرج قيم مقاومة التلامس تلقائياً في سجل مواقع الأقطاب وفي التقرير العلمي النهائي كدليل على جودة التنفيذ الميداني.', 'Contact resistance values are embedded automatically into the Electrode Coordinates Log and final report.']
  }));

  // ==================== CHAPTER 12: 2D / 3D IMAGING STUDIO ====================
  sections.push(chap(12,
    'استوديو التصوير الجيوفيزيائي 2D / 3D وقياس أبعاد الأهداف',
    '2D / 3D Geophysical Imaging Studio & Target Dimension Measurement',
    'يوفر استوديو التصوير (`openModal("tomo")`) بيئة فحص عالية الدقة للمقطع ثنائي الأبعاد والمجسم ثلاثي الأبعاد مع أدوات قياس العرض والارتفاع والعمق وعزل الأهداف الشاذة.',
    'The Imaging Studio (`openModal("tomo")`) provides a high-resolution inspection environment for both 2D cross-sections and 3D subsurface models with crosshair dimension measurement and anomaly isolation.'));
  sections.push('@@SVG:ui:tomo@@');

  sections.push(ctrlCard('12.1', 'أدوات الاستوديو: مقطع 2D، مجسم 3D، عزل الأهداف، خطين X/Z، بداية ⊢ ونهاية ⊣، قص Z، وعكس START↔END', 'Studio Tools: 2D Section, 3D Model, Isolate, X/Z Crosshairs, Start ⊢ / End ⊣, Cut Z & Swap START↔END', {
    loc: ['شريط التشغيل السريع (`🧊 3D`) أو قائمة المهام ← استوديو التصوير، وكذلك اللوحة السفلية للبرنامج.', 'Field action bar (`🧊 3D`), Tasks panel, and the bottom interactive plot pane.'],
    fn: ['يتيح التبديل بين المقطع ثنائي الأبعاد والمجسم ثلاثي الأبعاد القابل للتدوير 360°، ووضع خطين متقاطعين X/Z لقياس المسافة الأفقية والعمق بدقة، وتحديد نقطتي بداية `⊢` ونهاية `⊣` لحساب عرض وارتفاع أي فراغ أو عرق بالمتر، وقص العمق Z لكشف قلب الهدف، وعكس اتجاه العرض `START↔END`.', 'Switches between 2D section and 360°-rotatable 3D model, overlays movable X/Z crosshairs, measures exact target width and height via `⊢ Start` and `⊣ End`, slices depth via `Cut Z`, isolates high/low anomalies, and flips orientation via `⇄ Swap START↔END`.'],
    states: ['يعرض شريط القياس العلوي لحظياً: المسافة `X`، العمق `Z`، المقاومة `ρa`، وأبعاد الصندوق المقاس `عرض × ارتفاع` بالمتر.', 'Live measurement readout reports `X` distance, `Z` depth, `ρa` resistivity, and measured box `Width × Height` in metres.'],
    steps: [
      ['في وضع `📊 مقطع 2D`: فعّل «✛ خطين X/Z» واسحب المؤشر فوق الحافة اليسرى/العليا للشذوذ ثم اضغط «⊢ بداية».', 'اسحب المؤشر إلى الحافة اليمنى/السفلى للشذوذ ثم اضغط «⊣ نهاية» ليحسب البرنامج العرض والارتفاع بالمتر فوراً.', 'في وضع `🧊 3D`: اسحب بالماوس أو الإصبع لتدوير المجسم 360°، وحرّك منزلق «قص Z» لكشف الطبقات الداخلية.', 'اضغط «💎 عزل» لإخفاء الخلفية المتوسطة وإبراز الشذوذات العالية (فراغات/صخر) والمنخفضة (مياه/موصلات) فقط.', 'اضغط «⤢ ملء الشاشة» لعرض المقطع بكامل عرض الشاشة.'],
      ['In `📊 2D Section`: enable "✛ X/Z lines", drag to the top-left edge of an anomaly, and click "⊢ Start".', 'Drag to the bottom-right edge and click "⊣ End" to read exact Width × Height in metres.', 'In `🧊 3D`: drag to rotate 360° and slide "Cut Z" to inspect internal horizons.', 'Click "💎 Isolate" to hide background soil and highlight only high- or low-resistivity anomalies.', 'Click "⤢ Full screen" to maximize the imaging canvas.']
    ],
    locks: ['أدوات الاستوديو للقراءة والتحليل فقط ولا تغير البيانات الخام المقاسة.', 'Studio inspection controls are non-destructive and never alter raw measured readings.'],
    tip: ['تذكّر أن المقطع المعروض داخل البرنامج هو قطاع شبه مقطعي/نموذج محاكاة؛ للحصول على عكس رياضي حقيقي لبيانات الحقل صدّر ملف `RES2DINV.dat` وافتحه في برنامج RES2DINV.', 'Remember that in-app plots display the simulated section; for true mathematical inversion of field readings, export `RES2DINV.dat` and process it in RES2DINV.']
  }));

  // ==================== CHAPTER 13: 3D SQUARE SURVEY MODE ====================
  sections.push(chap(13,
    'نظام مسح المربع ثلاثي الأبعاد (3D Square Survey — مع خريطة أو بدون خريطة)',
    '3D Square Survey Mode (Map-Based & Mapless Parallel-Line Volume)',
    'مسح المربع ثلاثي الأبعاد (`openModal("grid")`) هو الطريقة الاحترافية لرسم مجسم حقيقي لأي هدف (غرفة، كهف، خزان مائي، عرق معدني) عبر مسح عدة خطوط متوازية متساوية الأقطاب وحفظ كل خط على حدة ثم دمجها في حجم ثلاثي الأبعاد واحد وتصدير ملف `RES3DINV.dat`.',
    '3D Square Survey (`openModal("grid")`) is the professional workflow for imaging true 3D geometry by scanning multiple parallel equal-electrode lines, saving each line sequentially, merging them into one 3D volume, and exporting `RES3DINV.dat`.'));

  sections.push(ctrlCard('13.1', 'تحديد المربع على الخريطة (3 لمسات) أو المخطط الرقمي بدون خريطة (#sqPlan)', 'Setting the Square on Map (3 Taps) or Mapless Numeric Planner (#sqPlan)', {
    loc: ['قائمة المهام أو قائمة التحكم ← «▦ مربع 3D».', 'Tasks or Control panel → "▦ 3D square".'],
    fn: ['يدعم طريقتين كاملتين: (1) على الخريطة عبر 3 لمسات متتالية (الركن الأول بداية الخط 1 ← الركن الثاني نهاية الخط 1 ← الضلع المقابل لتحديد العرض Y)، (2) بدون خريطة عبر إدخال الطول X والعرض Y وعدد الخطوط والاتجاه رقمياً أو بسحب ركن المخطط (`squarePlanDrag`).', 'Supports two complete workflows: (1) Map 3-tap placement (Corner 1 → Corner 2 → Opposite edge for width Y), or (2) Mapless numeric setup of Length X, Width Y, Line Count, and Azimuth with interactive draggable corner (`squarePlanDrag`).'],
    states: ['يعرض البرنامج تقييم «كثافة الخطوط» تلقائياً: ممتاز / مقبول / واسع (قد تضيع أهداف بين الخطوط)، مع الزمن التقديري للمربع كله.', 'Automatically rates Line Density (Excellent / Acceptable / Wide — targets may be missed) and estimates total injection time.'],
    steps: [
      ['افتح نافذة «▦ مربع 3D» وحوّل الوضع إلى «▦ مربع (عدة خطوط)».', 'حدد المربع بـ 3 لمسات على الخريطة أو أدخل الطول X والعرض Y وعدد الخطوط رقمياً.', 'تحقق من مؤشر «كثافة الخطوط» (يُفضل أن تكون المسافة بين الخطوط ≤ 1.5 × المسافة بين الأقطاب `a`؛ هذا حد اختاره البرنامج، والقاعدة العامة عند Loke (2015، القسم 8.5) ألا تزيد على ضعف المسافة بين الأقطاب، ومع Pole-Pole لا تزيد كثيرًا على أصغر مسافة بينها).', 'اضغط «▶ ابدأ مسح الخط 1»؛ وبعد انتهائه راجعه ثم اضغط «💾 احفظ الخط 1».', 'انقل الأقطاب ميدانياً للخط 2 واضغط «▶ ابدأ مسح الخط 2» وهكذا حتى اكتمال جميع الخطوط.', 'بعد حفظ آخر خط، اضغط «💾 احفظ المربع كله» لحفظ الملف المدمج وتفعيل تصدير `RES3DINV.dat`.'],
      ['Open "▦ 3D square" and switch mode to "▦ Square (several lines)".', 'Define the square via 3 map taps or numeric X, Y, and Line Count inputs.', 'Check Line Density (recommended inter-line spacing ≤ 1.5 × electrode spacing `a`; this limit is the choice of the program, the general rule of Loke (2015, section 8.5) is not more than twice the electrode spacing, and with Pole-Pole not much more than the smallest one).', 'Click "▶ Scan line 1"; once complete, review and click "💾 Save line 1".', 'Relocate electrodes to line 2 and repeat sequentially through all lines.', 'After saving the final line, click "💾 Save the whole square" to archive the merged 3D volume and enable `RES3DINV.dat` export.']
    ],
    locks: ['بمجرد بدء المسح، يُقفل حجم المربع (`🔒 المربع ثابت أثناء العمل`) لمنع إتلاف البيانات. لتغييره اضغط «↺ مربع جديد» — ويُحفظ عملك القديم تلقائياً في الأرشيف.', 'Once scanning starts, square geometry locks automatically. Press "↺ New square" to start over — existing work is automatically preserved in Saved Files.'],
    tip: ['تذكر أن القيم الواقعة بين الخطوط المتوازية محسوبة بالاستيفاء (Interpolation) وليست مقاسة مباشرة؛ لذلك كلما تقاربت الخطوط زادت دقة المجسم.', 'Values between parallel lines are interpolated rather than directly measured; tighter inter-line spacing yields sharper 3D models.']
  }));

  sections.push(ctrlCard('13.2', 'عرض المجسم 3D، المكعب المقصوص، 3 شرائح، الأهداف فقط، وتحديد نقطة X/Y/Z', '3D Volume Viewer, Cut Cube, 3 Slices, Targets-Only & Interactive X/Y/Z Point Picking', {
    loc: ['النصف السفلي من نافذة «▦ مربع 3D» (يظهر تلقائياً بعد حفظ خطين على الأقل ويتحدث مع كل خط جديد).', 'Lower studio of "▦ 3D square" (appears automatically after 2 saved lines and updates with every new line).'],
    fn: ['يعرض حجم المربع بثلاث طرق (`🧊 مكعب مقصوص`, `✚ 3 شرائح`, `💎 الأهداف فقط`) مع ثلاثة مقاطع مترابطة (`مسقط أفقي X/Y عند Z`, `مقطع X/Z عند Y`, `مقطع Y/Z عند X`) وإمكانية لمس أي نقطة أو كتابة `X, Y, Z` بالمتر وتثبيتها كدبوس على الخريطة.', 'Renders the merged 3D volume in three styles (`Cut cube`, `3 slices`, `Targets only`) paired with linked orthogonal sections (`X/Y plan`, `X/Z section`, `Y/Z section`) and interactive X/Y/Z point picking with map pinning.'],
    states: ['يعرض جدول النطاقات الشاذة تلقائياً نوع كل شذوذ وإحداثياته X/Y وعمقه من → إلى وأبعاده بالمتر.', 'Automatically lists detected high/low resistivity anomaly zones with X/Y coordinates, depth span, and dimensions.'],
    steps: [
      ['بعد حفظ خطين أو أكثر، اختر وضع العرض (`مكعب مقصوص` أو `3 شرائح` أو `الأهداف فقط`).', 'المس أي بقعة شاذة في المسقط الأفقي X/Y أو المقطعين X/Z وY/Z؛ تتحرك المقاطع الثلاثة معاً فوراً لنفس النقطة.', 'اقرأ الإحداثيات الدقيقة `X, Y, Z` بالمتر والمقاومة المحسوبة عندها.', 'اضغط «📌 ثبّت النقطة» لوضع علامة على الموقع الدقيق فوق الخريطة أو «📄 التقرير» لإدراج المجسم في التقرير.'],
      ['After saving at least two lines, switch between `Cut cube`, `3 slices`, and `Targets only`.', 'Tap any anomaly on the X/Y plan or X/Z / Y/Z sections to synchronize all three linked cuts.', 'Read exact `X, Y, Z` coordinates in metres and local resistivity.', 'Click "📌 Pin the point" to mark the target on the map or "📄 Report" to generate the 3D report.']
    ],
    locks: ['يتطلب حفظ خطين على الأقل لبدء بناء الحجم ثلاثي الأبعاد وإنتاج ملف `RES3DINV.dat`.', 'Requires at least 2 saved lines to generate the 3D volume and `RES3DINV.dat` export.'],
    tip: ['قبل اتخاذ أي قرار حفر ميداني، تأكد من ظهور الهدف في المسقط الأفقي X/Y وفي المقطعين المتعامدين X/Z وY/Z معاً.', 'Before any excavation or drilling decision, confirm the anomaly consistently across all three orthogonal cuts (X/Y, X/Z, and Y/Z).']
  }));

  // ==================== CHAPTER 14: SCIENTIFIC CURVES, TABLE & REAL CSV VIEWER ====================
  sections.push(chap(14,
    'المنحنيات العلمية الأربعة، جدول القياسات الكامل، وعارض ملفات CSV الحقيقية',
    'Four Scientific Curves, Complete Readings Table & External Real CSV Viewer',
    'للتحقق الكمي من القراءات بدلاً من الاعتماد على الألوان فقط، يوفر البرنامج ثلاث نوافذ تحليلية متكاملة: المنحنيات العلمية الأربعة (`crv`)، وجدول القياسات الكامل (`tbl`)، وعارض ملفات CSV الحقيقية المنفصل عن المحاكاة (`csv_read`).',
    'For quantitative verification beyond color plots, the application provides three analytical windows: Four Scientific Curves (`crv`), Complete Readings Table (`tbl`), and an isolated External Real CSV Viewer (`csv_read`).'));

  sections.push(ctrlCard('14.1', 'نافذة المنحنيات العلمية الأربعة (openModal("crv"))', 'Four Scientific Curves Modal (openModal("crv"))', {
    loc: ['قائمة المهام ← «📈 المنحنيات».', 'Tasks panel → "📈 Curves".'],
    fn: ['ترسم أربعة رسوم هندسية قياسية: (1) منحنى السبر الرأسي VES (`ρa` مقابل العمق `Z`)، (2) البروفيل الأفقي (`ρa` مقابل المسافة `X`)، (3) منحنى تقارب متوسط الخطأ `RMS` مع تقدم القراءات، (4) موجة الحقن الثنائية `+I / OFF / -I` ومنحنى اضمحلال الاستقطاب المستحث `IP`.', 'Plots four standard scientific graphs: (1) Vertical Electrical Sounding VES (`ρa` vs `Z`), (2) Horizontal Profile (`ρa` vs `X`), (3) Misfit/RMS Convergence across readings, and (4) Bipolar Injection Waveform + IP Decay (`+I / OFF / -I`).'],
    states: ['تتحدث الرسوم الأربعة فور تغيير المصفوفة أو اكتمال المسح وتُضمّن صورها تلقائياً في تقرير الـ PDF.', 'All four curves update dynamically with the active survey and embed directly into the printed PDF report.'],
    steps: [
      ['افتح «📈 المنحنيات» بعد اكتمال المسح أو أثنائه.', 'افحص منحنى VES لتحديد أعماق تغير الطبقات (الهبوط الحاد قد يكون ماءً أو طينًا، والصعود الحاد قد يكون صخرًا أو فراغًا؛ المقاومة وحدها لا تحدد المادة، فأكد ببئر أو حفر).', 'افحص البروفيل الأفقي لتحديد الموضع المركزي `X` للهدف بالمتر.', 'تحقق من أن منحنى متوسط الخطأ يستقر أو ينخفض مع زيادة القراءات، فلا يوجد حد واحد يصلح لكل موقع. ومنحنى IP هنا رسم توضيحي ثابت: لا تستنتج منه تمعدنًا.'],
      ['Open "📈 Curves" during or after a scan.', 'Read the VES curve for vertical layer interfaces (a sharp drop may be water or clay, a sharp rise rock or a void; resistivity alone does not name the material, so confirm with a well or by drilling).', 'Read the Horizontal Profile for exact along-line target position `X`.', 'Check that the misfit curve settles or falls as readings are added; no single limit suits every site. The IP curve here is a fixed illustration, so draw no conclusion about minerals from it.']
    ],
    locks: ['عرض تحليلي غير مدمر للبيانات.', 'Non-destructive analytical display.'],
    tip: ['قارن بين منحنى البروفيل الأفقي والمقطع 2D للتأكد أن القمة الشاذة ليست ناتجة عن نقطة تلامس واحدة معطوبة.', 'Cross-check spikes on the Horizontal Profile against the Contact Resistance chart to rule out single bad-stake artifacts.']
  }));

  sections.push(ctrlCard('14.2', 'جدول القياسات الكامل (openModal("tbl")) وعارض ملفات CSV الحقيقية (openModal("csv_read"))', 'Full Readings Table (openModal("tbl")) & Real External CSV Viewer (openModal("csv_read"))', {
    loc: ['قائمة المهام ← «📋 الجدول» و«📂 قراءة ملف CSV حقيقي».', 'Tasks panel → "📋 Table" and "📂 Real CSV Viewer".'],
    fn: ['يعرض جدول القياسات كل قراءة بصف منفصل: رقم القراءة، المصفوفة، أقطاب `A, B, M, N`، الموضع `X`، العمق `Z`، المعامل `K`، المقاومة الظاهرية `ρa`، ونسبة الخطأ `%` مع زر تصدير `Excel (.CSV)`. أما عارض CSV الحقيقي فيفتح ملفات قياسات فعلية من جهاز حقيقي في نافذة معزولة تماماً عن المحاكاة حتى لا تختلط البيانات.', 'Readings Table lists every quad (`A, B, M, N, X, Z, K, ρa, Error%`) with one-click `CSV` export. The Real CSV Viewer opens authentic field CSV files in an isolated window completely separate from simulated data.'],
    states: ['يدعم عرض آلاف القراءات بسلاسة مع تلوين القيم الشاذة.', 'Handles large surveys cleanly and highlights out-of-range readings.'],
    steps: [
      ['افتح «📋 الجدول» لمراجعة القيم الرقمية الدقيقة أو تصديرها لبرنامج Excel.', 'لفحص ملف قياسات ميداني حقيقي قادم من جهاز فعلي، افتح «عارض CSV» واختر الملف من جهازك.', 'يُعرض الملف الحقيقي بوسم واضح يفصله عن المحاكاة مع إحصاءات فورية ورسم بياني مباشر.'],
      ['Open "📋 Table" to inspect numeric readings or export to Excel CSV.', 'To inspect genuine field readings from a physical instrument, open the Real CSV Viewer and load your file.', 'External field data renders in an isolated workspace with instant statistics and chart preview.']
    ],
    locks: ['عارض CSV الحقيقي معزول تماماً عن جلسة المحاكاة ولا يغيّر أي متغير فيها.', 'The Real CSV Viewer is strictly isolated from simulator state.'],
    tip: ['في ملفات Excel العربية افتح الـ CSV بترميز UTF-8 (مع BOM المضاف تلقائياً) لتظهر العناوين العربية بشكل سليم.', 'Exported CSV files include UTF-8 encoding so Arabic and scientific headers open cleanly in Excel.']
  }));

  // ==================== CHAPTER 15: SAVED FILES, PINS & GOOGLE DRIVE ====================
  sections.push(chap(15,
    'إدارة الملفات المحفوظة، الحفظ التلقائي، الدبابيس، وحساب Google Drive',
    'Saved Files Archive, Autosave Recovery, Saved Pins & Google Drive Integration',
    'تم تصميم نظام التخزين بحيث لا يفقد المهندس أي قراءة حتى لو انقطعت الكهرباء أو أُغلق المتصفح فجأة: حفظ تلقائي مستمر + نسخة أمان قبل أي مسح جديد + أرشيف منظم بالاسم والتاريخ + نسخ احتياطي شامل + رفع إلى Google Drive.',
    'The persistence layer ensures zero field data loss even during unexpected power cuts: continuous autosave, automatic stashing before any reset, named archive management, full JSON backup/restore, and Google Drive upload.'));

  sections.push(ctrlCard('15.1', 'أرشيف الملفات المحفوظة (openModal("files"))، التسمية، إعادة التسمية، والنسخ الاحتياطي الشامل', 'Saved Files Archive (openModal("files")), Naming, Renaming & Full Backup/Restore', {
    loc: ['قائمة المهام ← «💾 الملفات المحفوظة»، أو شاشة الدخول، أو زر «💾 حفظ التصوير».', 'Tasks panel → "💾 Saved files", Splash card, or "💾 Save Scan".'],
    fn: ['يخزّن كل مسح (خط أو مربع 3D) باسمه وتاريخه ووقته وعدد أقطابه وقراءاته، ويتيح: (📂 فتح)، (✏️ إعادة تسمية)، (🖨️ طباعة)، (📤 مشاركة ملف)، (📊 تصدير CSV / KML)، (🗑️ حذف)، و(📦 نسخ احتياطي كامل / استعادة).', 'Archives every line or 3D square survey with name, timestamp, electrodes, and readings, supporting Open, Rename, Print, Share, Export CSV/KML, Delete, and Full JSON Backup/Restore.'],
    states: ['يمنع تكرار الأسماء تلقائياً بإضافة `(2)`، `(3)` عند الحفظ السريع المتتالي، وينبّه فوراً إذا امتلأت ذاكرة المتصفح.', 'Automatically deduplicates rapid saves with `(2)`, `(3)` suffixes and warns if browser storage reaches quota.'],
    steps: [
      ['عند الضغط على «💾 حفظ التصوير» تظهر نافذة اختيار الاسم أولاً (`saveNameModal`)؛ اكتب اسم الموقع واضغط حفظ.', 'لإعادة تسمية أي ملف قديم اضغط زر ✏️ بجانبه في قائمة الملفات.', 'في نهاية كل أسبوع ميداني اضغط «📦 تصدير نسخة احتياطية كاملة» لحفظ كل مشاريعك وإعداداتك في ملف `.ert.json` واحد على فلاشة أو Google Drive.'],
      ['Clicking "💾 Save Scan" prompts for a survey name first (`saveNameModal`); type the site name and save.', 'Click ✏️ next to any archived survey to rename it cleanly.', 'At the end of every field campaign, export a Full Backup `.ert.json` file to USB or Google Drive.']
    ],
    locks: ['تحافظ أسماء الملفات على تنظيف النصوص (`cleanTxt`) لمنع أي رموز ضارة في أسماء الملفات المصدّرة.', 'All stored file names pass through `cleanTxt` sanitization before display or export.'],
    tip: ['تُخزَّن مشاريع المسح الكبير بدون الحجم المحسوب الزائد (`vol`) لتقليل المساحة وتسريع الحفظ بنسبة تتجاوز 80%.', 'Large 3D projects omit redundant precomputed volumes when saved, keeping storage compact and fast while retaining 100% of readings.']
  }));

  sections.push(ctrlCard('15.2', 'الدبابيس المحفوظة بأسلوب جوجل (save_pin / saved_pins) وحساب Google و Drive (g_account)', 'Google-Style Saved Pins (save_pin / saved_pins) & Real Google Account / Drive (g_account)', {
    loc: ['أزرار الخريطة الجانبية (`📍 حفظ دبوس`، `📌 المحفوظات`، `👤 الحساب`) والإعدادات ← «📧 حساب Google» و«🗺️ إعدادات الخريطة والموقع».', 'Map side rail (`Save Pin`, `Saved Pins`, `Account`) and Settings → `Google Account` / `Map & GPS Settings`.'],
    fn: ['يحفظ نقاطاً ميدانية مخصّصة بأيقونة ولون وملاحظة داخل قوائم مصنّفة (المفضلات، أهداف محتملة، آبار، إلخ) مع تصدير KML/CSV. ويتيح تسجيل دخول فعلي بحساب Gmail عبر Google Identity Services (`signInWithRealGoogle`) مع رفع حزم التقارير مباشرة إلى Google Drive.', 'Bookmarks custom field coordinates with icons, notes, and user-created lists plus KML/CSV export. Real Google Identity Services OAuth 2.0 sign-in (`signInWithRealGoogle`) links Gmail profile details and uploads export bundles to Google Drive.'],
    states: ['يبقى رمز الوصول `_driveToken` في الذاكرة المؤقتة فقط ولا يُخزن أبداً في `localStorage` حفاظاً على الأمان.', 'The OAuth access token (`_driveToken`) stays strictly in memory and is never written to `localStorage`.'],
    steps: [
      ['لحفظ نقطة: اضغط «📍 حفظ دبوس»، اختر الأيقونة، اكتب الاسم والملاحظة، اختر القائمة (أو أنشئ قائمة جديدة `+ قائمة جديدة`)، واضغط «تم».', 'لربط Google Drive: افتح (الإعدادات ← 📧 حساب Google)، أدخل OAuth Client ID الخاص بك، واضغط «تسجيل الدخول بحساب Google».', 'بعد الربط يظهر زر «☁️ رفع إلى Google Drive» مباشرة داخل نافذة التقرير والأرشيف.'],
      ['To bookmark a site: press "📍 Save Pin", pick an icon, enter name and note, select or create a list, and click Done.', 'To connect Google Drive: open Settings → Google Account, enter your OAuth Client ID, and click Sign in with Google.', 'Once linked, "☁️ Upload to Google Drive" becomes active in Report and Archive modals.']
    ],
    locks: ['يتطلب تسجيل الدخول الحقيقي اتصالاً بالإنترنت وClient ID معتمداً في مشروع Google Cloud الخاص بالمالك.', 'Real Google OAuth sign-in requires internet access and the owner\'s configured Google Cloud OAuth Client ID.'],
    tip: ['تعمل الدبابيس المحفوظة محلياً 100% بدون إنترنت، وتظهر علاماتها مباشرة على الخريطة مع بطاقة معلومات عند النقر.', 'Saved pins work 100% offline with clickable map markers and detail info cards.']
  }));

  // ==================== CHAPTER 16: AI REPORT & 8-FILE EXPORT BUNDLE ====================
  sections.push(chap(16,
    'التقرير العلمي الاحترافي وحزمة التصدير الشاملة (8 ملفات دفعة واحدة)',
    'Professional White-Paper Report & 8-File Universal Export Bundle',
    'بضغطة واحدة ينتج البرنامج تقريراً علمياً من 12 إلى 14 صفحة بيضاء قابلة للطباعة الفورية باسم العميل والمشروع، بالإضافة إلى حزمة مضغوطة (`.zip`) تحتوي على كل الملفات اللازمة لجميع برامج التحليل العالمية.',
    'With a single action, the system generates a print-ready 12–14 page white-paper client report plus a compressed `.zip` bundle formatted for all major geophysical analysis packages.'));

  sections.push(ctrlCard('16.1', 'نموذج بيانات العميل، معاينة التقرير، الطباعة المباشرة، المشاركة، وحزمة ZIP (openModal("ai_report"))', 'Client Form, Live Report Preview, Direct Print, Social Share & ZIP Export Bundle', {
    loc: ['قائمة المهام ← «🤖 تحليل AI وتقرير PDF».', 'Tasks panel → "🤖 AI analysis and PDF report".'],
    fn: ['يجمع بيانات العميل والموقع والمهندس، يولّد تقريراً كاملاً (صفحة الغلاف، فهرس المحتويات، مخطط الموقع والخريطة، سجل الأقطاب، المقطع 2D والمجسم 3D، المنحنيات الأربعة، تحليل الطبقات والنطاقات الشاذة، ورمز QR للتحقق)، ويصدّر حزمة ZIP مضغوطة (`packZip`) تشمل: `01_Report.html`, `02_RES2DINV.dat`, `03_RES3DINV.dat` (للمربع ≥ خطين), `04_Surfer.dat`, `05_GoogleMaps_Earth.kml`, `06_Universal_Analysis.txt`, `07_Excel_Data.csv`, `08_Project_Backup.ert.json`.', 'Captures client/site metadata, builds a 12–14 page white-paper report with maps, curves, electrode tables, and QR code, and packs a compressed `.zip` (`packZip`) containing `Report.html`, `RES2DINV.dat`, `RES3DINV.dat` (for 2+ square lines), `Surfer.dat`, `GoogleMaps_Earth.kml`, `Universal_Analysis.txt`, `Excel_Data.csv`, and `Project_Backup.ert.json`.'],
    states: ['يحمل كل صفحة وملف مصدّر تنبيه المحاكاة القياسي (`SIM_MARK`) بوضوح وبنفس لغة البرنامج المختارة.', 'Every report page and exported file carries the mandatory simulation notice (`SIM_MARK`) in the active UI language.'],
    steps: [
      ['افتح «🤖 تحليل AI وتقرير PDF» واملأ اسم العميل ورقم الهاتف واسم الموقع والملاحظات الميدانية.', 'اضغط «🤖 تشغيل التحليل الذكي وتحديث التقرير» لمعاينة الصفحات كاملة.', 'للطباعة المباشرة على الورق أو الحفظ كـ PDF اضغط «🖨️ طباعة مباشرة / PDF».', 'لتصدير كل ملفات برامج التحليل دفعة واحدة اضغط «📦 تصدير الحزمة الشاملة (ZIP)».', 'لإرسال التقرير عبر واتساب أو تيليجرام أو البريد اضغط زر المشاركة الاجتماعية.'],
      ['Open "🤖 AI analysis and PDF report" and fill client name, phone, site, and field notes.', 'Click "🤖 Run AI analysis and refresh report" to render the live multi-page preview.', 'Click "🖨️ Direct Print / PDF" for physical printing or Save-as-PDF.', 'Click "📦 Export Complete Bundle (ZIP)" to download all analysis formats at once.', 'Use the social share buttons to send via WhatsApp, Telegram, Email, or Web Share API.']
    ],
    locks: ['لا يُنتج ملف `03_RES3DINV.dat` إلا عند وجود مسح مربع محفوظ به خطان على الأقل لمنع إنتاج ملف 3D فارغ.', '`03_RES3DINV.dat` is generated only when a 3D square has at least 2 saved lines.'],
    tip: ['في إعدادات الطباعة بالمتصفح فعّل خيار «رسومات الخلفية / Background graphics» لتظهر الألوان العلمية والخرائط بدقة تامة في ملف الـ PDF.', 'Enable "Background graphics" in the browser print dialog so scientific color scales and maps print faithfully.']
  }));

  // ==================== CHAPTER 17: MASTER SETTINGS HUB (ALL 13 SECTIONS) ====================
  sections.push(chap(17,
    'مركز الإعدادات الشامل — شرح تفصيلي لجميع الأقسام الـ 13',
    'Master Settings Hub — Complete Walkthrough of All 13 Sections',
    'يجمع مركز الإعدادات (`openModal("settings")`) جميع خصائص النظام في نافذة مستقلة: صفحة رئيسية من 13 قسماً، ثم قائمة جانبية بكل الأقسام. الحفظ لا يخرجك منها، وزر **«◀ رجوع»** يعيدك خطوة واحدة، وزر **«✕ إغلاق»** وحده يعود إلى الشاشة الرئيسية.',
    'The Master Settings Hub (`openModal("settings")`) organizes all system controls in a window of their own: a main page of 13 sections, then a side list of every section. Saving keeps you inside, **"◀ Back"** goes one step back, and only **"✕ Close"** returns to the main screen.'));

  sections.push(ctrlCard('17.1', 'أقسام الإعدادات: التحكم، المهام، اللغة والخطوط، الخريطة والموقع، الشاشة والجودة', 'Settings Sections 1–5: Control, Tasks, Language & Fonts, Maps & GPS, Screen & 4K Quality', {
    loc: ['الإعدادات ← الصفحة الرئيسية (`spg === "home"`).', 'Settings → Home grid (`spg === "home"`).'],
    fn: ['(1) 🎛️ التحكم و(2) 🧰 المهام: يفتحان قائمتي التحكم والمهام مع زر رجوع تلقائي للإعدادات. (3) 🌐 اللغة والخطوط والوحدات: 22 لغة + 10 خطوط عربية وتقنية + حجم 85–140% + سماكة 400–900 + شكل + تباعد + 4 أنماط وضوح للشمس والليل + معاينة حية. (4) 🗺️ إعدادات الخريطة والموقع: كل إعدادات نوع الخريطة، 3D، الشفافية، التفعيل/الإغلاق، GPS، الأوفلاين، سجل الأقطاب، والدبابيس في مكان واحد. (5) 🖥️ الشاشة والجودة: دقة الرسم حتى 4K، حجم الواجهة 80–250%، سرعة الحركة، السطوع/التباين/التشبع، وملء الشاشة.', '(1) Control & (2) Tasks: open the top docks with automatic Back-to-Settings button. (3) Language, Fonts & Units: 22 languages, 10 Arabic/technical/offline fonts, 85–140% size, 400–900 weight, italic, spacing, 4 sunlight/night clarity presets + live preview. (4) Map & GPS Settings: unified map mode, 3D, layers, opacity, GPS, offline cache, electrode log, and pins. (5) Screen & Quality: up to 4K canvas resolution, 80–250% UI zoom, motion, brightness/contrast/saturation, and fullscreen.'],
    states: ['تُطبق تعديلات الخطوط والشاشة فوراً في المعاينة الحية وتُحفظ عند الضغط على «💾 حفظ الإعدادات».', 'Typography and display adjustments preview instantaneously and persist on Save.'],
    steps: [
      ['تحت الشمس القوية في الميدان: افتح (🌐 اللغة والخطوط) واضغط «☀️ وضع الشمس الميداني» لرفع التباين والسماكة فوراً.', 'على الشاشات الكبيرة (2K/4K): افتح (🖥️ الشاشة والجودة) واضبط حجم الواجهة بين 100% و150% لراحة القراءة.', 'لإدارة كل خصائص الخريطة والدبابيس والأوفلاين من مكان واحد افتح (🗺️ إعدادات الخريطة والموقع).'],
      ['Under harsh sunlight: open Language & Fonts and tap "☀️ Sunlight Field Mode" for maximum bold contrast.', 'On high-DPI 2K/4K monitors: open Screen & Quality and tune UI Scale between 100% and 150%.', 'Manage every map layer, 3D toggle, GPS, offline cache, and saved pin inside Map & GPS Settings.']
    ],
    locks: ['حفظ الإعدادات لا يعيد تشغيل أو تصفير أي مسح جارٍ (`scanLocked` محترم بالكامل).', 'Saving settings never resets or restarts an active survey.'],
    tip: ['الخطوط `Segoe UI` و`Tahoma` و`Arial` و`Consolas` تعمل 100% بدون إنترنت على أي جهاز Windows.', '`Segoe UI`, `Tahoma`, `Arial`, and `Consolas` render 100% offline on every Windows console.']
  }));

  sections.push(ctrlCard('17.2', 'أقسام الإعدادات 6–13: الصوت والنغمات، صوت المتحدث AI (آيفون وأندرويد)، الوقت، القفل، الأمان، Google، الأوفلاين، الإيقاف', 'Settings Sections 6–13: Sound, AI Voice Studio (iOS/Android), Time, Lock, Safety, Google, Offline & Power', {
    loc: ['الإعدادات ← الصفحة الرئيسية (`spg === "home"`).', 'Settings → Home grid (`spg === "home"`).'],
    fn: ['(6) 🔊 الصوت والنغمات: 12 نغمة فتح + 12 نغمة نقر (بما فيها نغمات ويندوز) + مستوى الصوت والكتم. (7) 🎙️ صوت المتحدث AI: استوديو كامل لاختيار جنس الصوت (ذكر/أنثى)، السمك (رفيع ↔ تخين + Pitch)، السرعة (🐢 ↔ 🐇)، وإعدادات نمط آيفون iOS (Siri/Spoken Content) ونمط أندرويد Android (Google TTS) مع تجربة حية. (8) 🕒 الوقت والتاريخ: مزامنة إنترنت أو يدوي + مناطق زمنية. (9) 🔐 القفل والمستخدمين. (10) 🛡️ الأمان REV228: قفل العطل والرقم السري. (11) 📧 حساب Google و Drive. (12) 📡 العمل بدون إنترنت: تثبيت PWA + تنزيل نسخة ملف واحد HTML + إحصاءات بلاطات الخرائط. (13) ⏻ الإيقاف والتشغيل.', '(6) Sound & Chimes: 12 boot chimes + 12 click tones + master volume/mute. (7) AI Spokesperson Voice: complete iPhone iOS & Android Google TTS studio (Male/Female, Thin/Deep timbre, Pitch, Speed, Volume, System Voice picker, Audio Ducking, Sentence Pause, Amplify, Offline-first, Units Expansion + Live Test). (8) Time & Date. (9) Device Lock & Users. (10) Safety REV228. (11) Google Account & Drive. (12) Offline Mode (PWA install + single-file HTML export + tile stats). (13) Power & Updates.'],
    states: ['بطاقة الأمان 🛡️ موجودة دائماً في الصفحة الأولى للإعدادات تطبيقاً لقاعدة السلامة المعتمدة.', 'The Safety 🛡️ tile always remains directly visible on the first Settings page.'],
    steps: [
      ['افتح «🎙️ صوت المتحدث AI» واختر النمط المفضل (🍎 آيفون iOS أو 🤖 أندرويد Android).', 'اختر الجنس (👩 أنثى أو 👨 ذكر)، ثم سُمك الصوت (رفيع حاد ↔ تخين جهوري)، واضبط السرعة ثم اضغط «▶ استمع لتجربة الصوت الآن».', 'افتح «📡 العمل بدون إنترنت» واضغط «📥 تنزيل نسخة ملف واحد (.html)» للحصول على نسخة ميدانية كاملة تعمل بلا إنترنت وبلا خادم على أي جهاز.'],
      ['Open "🎙️ AI Spokesperson Voice" and pick your preferred profile (🍎 iPhone iOS or 🤖 Android).', 'Select Gender (Female/Male), Voice Thickness (Thin ↔ Deep), and Speed, then click "▶ Play Live Voice Test".', 'Open "📡 Offline Mode" and click "📥 Download single-file copy (.html)" for a self-contained portable backup.']
    ],
    locks: ['تغيير رقم الأمان السري يتم محلياً على هذا الجهاز فقط ولا يُصدّر في النسخ الاحتياطية.', 'Safety PIN changes stay strictly on the local device and are never included in backups.'],
    tip: ['نسخة الملف الواحد `.html` تضم بداخلها مكتبات الخرائط والـ QR وجميع الكتالوجات لتعمل في أي موقع صحراوي.', 'The single-file `.html` export embeds map libraries, QR generator, and manuals for full offline desert operation.']
  }));

  // ==================== CHAPTER 18: AI VOICE ASSISTANT & SCIENTIFIC PLANNER ====================
  sections.push(chap(18,
    'المتحدث الذكي الشامل ومخطط الاستكشاف العلمي (TerraMind AI)',
    'TerraMind AI Voice Assistant & Scientific Survey Planner',
    'يدمج المتحدث الذكي (`openModal("ai_voice")`) بين قاعدة المعرفة الكاملة لجميع الكتب الـ 17، والوصول اللحظي لحالة المسح الحالي، ومحرك تخطيط علمي يحسب المصفوفة المثلى والمسافة والعمق وفحص Nyquist بضغطة واحدة.',
    'TerraMind AI (`openModal("ai_voice")`) combines full-library search across all 17 volumes, live survey telemetry inspection, voice dictation/hands-free calling, and a physics-based scientific survey planner.'));

  sections.push(ctrlCard('18.1', 'الدردشة الكتابية، الإملاء الصوتي (🎤 فويس يكتب)، والاتصال الصوتي المباشر (📞)', 'Text Chat, Voice Dictation (🎤) & Hands-Free Voice Call (📞)', {
    loc: ['الشريط العلوي (`🎙️ المتحدث الذكي AI`) أو قائمة المهام أو شريط المكتبة.', 'Top header (`🎙️ AI Voice`), Tasks panel, or Library toolbar.'],
    fn: ['يجيب فورياً عن حالة المسح الحالي، ودراسة أي مصفوفة، والمعادلات، والأعطال، والسلامة، والميكروكنترولر، وكتالوجات Surfer وRES2DINV وRES3DINV، ويبحث تلقائياً في كامل المكتبة. ويدعم النطق الصوتي وفق إعدادات استوديو الصوت (آيفون/أندرويد).', 'Answers live survey status, array studies, equations, troubleshooting, safety, MCU, Surfer/RES2DINV/RES3DINV workflows, and full-library fallback search with configurable iOS/Android TTS playback.'],
    states: ['المؤشر الدائري (#aiVoiceOrb) ينبض بالأخضر أثناء الاستماع وبالذهبي أثناء التحدث؛ ويمكن النقر على أي رد لقراءته صوتياً عند تفعيل «Speak Selection».', 'The animated orb (#aiVoiceOrb) pulses green while listening and gold while speaking; tapping any bot reply reads it aloud when Speak Selection is enabled.'],
    steps: [
      ['للكتابة: اكتب سؤالك في حقل الإدخال أو اضغط أحد الأزرار السريعة (Chips) واضغط «📤 إرسال».', 'للإملاء الصوتي: اضغط «🎤 فويس يكتب»، تحدّث بوضوح، راجع النص المكتوب ثم اضغط إرسال.', 'للاتصال الصوتي الحر: اضغط «📞 اتصال صوتي مباشر» للتحاور المتواصل، واضغط «📵 إنهاء الاتصال» للتوقف.', 'لتغيير صوت المتحدث (ذكر/أنثى/رفيع/تخين/سرعة): اضغط «⚙️ إعدادات الصوت» في شريط المتحدث.'],
      ['For text: type your question or tap a quick chip and click "📤 Send".', 'For dictation: press "🎤 Voice Dictation", speak clearly, review the text, and send.', 'For hands-free conversation: click "📞 Live Voice Call" and click "📵 End Call" when finished.', 'Click "⚙️ Voice Settings" in the header bar to tune gender, timbre, speed, and iOS/Android options.']
    ],
    locks: ['عند إغلاق النافذة يتم إيقاف الميكروفون والنطق الصوتي فوراً (`ERT_AI_VOICE.stopAll()`).', 'Closing the modal immediately stops both microphone capture and speech synthesis (`ERT_AI_VOICE.stopAll()`).'],
    tip: ['ملاحظة خصوصية: عند استخدام الميكروفون أو الاتصال الصوتي قد يرسل المتصفح الصوت إلى خدمة التعرف الصوتي عبر الإنترنت؛ أما الدردشة الكتابية والمخطط العلمي فيعملان 100% محلياً أوفلاين.', 'Privacy note: browser speech recognition may transmit audio to an online speech service; text chat and the scientific planner work 100% locally offline.']
  }));

  sections.push(ctrlCard('18.2', 'مخطط الاستكشاف الذكي (Scientific Survey Planner) وزر التطبيق الفوري', 'Scientific Target Planner & One-Click Apply Guard', {
    loc: ['العمود الجانبي في نافذة المتحدث الذكي (`#aiAdvTarget`, `#aiAdvDepth`, `#aiAdvWidth`, `#aiAdvSoil`, `#aiAdvCount`).', 'Side panel inside AI Voice modal (`#aiAdvTarget`, `#aiAdvDepth`, `#aiAdvWidth`, `#aiAdvSoil`, `#aiAdvCount`).'],
    fn: ['يستقبل نوع الهدف، العمق المتوقع، عرض الهدف، طبيعة التربة/المساحة، وعدد الأقطاب المتاح؛ ثم يحسب المصفوفة الخطية المثلى، وطول الخط، وأقصى عمق متوسط فعلي من `arrayQuads(chosen, N).reach`، وفحص معيار Nyquist الأفقي، وزمن الحقن والتكديس، وشروط الأقطاب البعيدة.', 'Takes target type, depth, width, site/soil condition, and electrode count to calculate optimal collinear array, line length, exact median depth reach via `arrayQuads().reach`, Nyquist horizontal check, `T_on`/stacks, and remote-electrode rules.'],
    states: ['يعرض تنبيهاً أخضر عند تحقق معيار Nyquist أو تحذيراً برتقالياً مع عدد الأقطاب المقترح عند عدم كفاية الدقة الأفقية.', 'Displays a green pass badge when Nyquist spacing is satisfied or an amber advisory with recommended electrode count otherwise.'],
    steps: [
      ['اختر نوع الهدف (ذهب وكوارتز / فراغات وكهوف / منشآت مدفونة / مياه جوفية / خامات معدنية / شقوق وفوالق).', 'أدخل العمق المتوقع بالمتر وعرض الهدف بالمتر واختر طبيعة الأرض وعدد الأقطاب.', 'اضغط «🧠 احسب الخطة العلمية المقترحة» واقرأ التحليل والمعادلة وتوصية الخطوط.', 'اضغط «⚡ تطبيق الخطة العلمية على الجهاز الآن» لتحديث إعدادات المسح تلقائياً.'],
      ['Select target category (Gold & Quartz, Voids/Caves, Buried Structures, Groundwater, Sulfides/Ore, or Fractures).', 'Enter expected depth (m), target width (m), ground type, and available electrodes.', 'Click "🧠 Calculate Scientific Plan" and review the reach, Nyquist check, and remote electrode rules.', 'Click "⚡ Apply Scientific Plan Now" to configure the survey automatically.']
    ],
    locks: ['يحترم زر «تطبيق الخطة» قفل `scanLocked()` بالكامل: إذا كان هناك مسح جارٍ أو غير محفوظ يرفض التغيير ويحمي بياناتك.', 'Applying a plan strictly respects `scanLocked()` and refuses to overwrite an active or unfinished scan.'],
    tip: ['يمكنك أيضاً وصف هدفك كتابياً أو صوتياً مباشرة في المحادثة (مثلاً: «عاوز أبحث عن فراغ على عمق 20 متر في مكان ضيق») وسيحسب المخطط الخطة تلقائياً.', 'You can also describe your target in plain text or speech (e.g., "void at 20 m in a tight site") to trigger the planner automatically.']
  }));

  // ==================== CHAPTER 19: SAFETY, LOCKS & READ-ONLY MCU ====================
  sections.push(chap(19,
    'نظام الأمان، قفل العطل، الأقفال الميدانية، ونافذة الاتصالات للقراءة فقط',
    'Safety System, Fault Latching, Survey Locks & Read-Only MCU Center',
    'صُمّم النظام بثلاث طبقات حماية صارمة: حماية بيانات المسح أثناء العمل (`scanLocked`, `lineLocked`, `presetBlocked`)، وحماية قفل العطل المستمر (`FAULT_LATCHED`)، وعزل نافذة الاتصالات في وضع القراءة فقط (`READ_ONLY`) التزاماً بقاعدة السلامة الكهربائية.',
    'Three strict protection layers guard every session: active survey data locks (`scanLocked`, `lineLocked`, `presetBlocked`), persistent fault latching (`FAULT_LATCHED`), and strict `READ_ONLY` communications window.'));
  sections.push('@@SVG:ui:safety@@');

  sections.push(ctrlCard('19.1', 'لوحة الأمان (openModal("safe"))، قفل العطل الدائم، وتغيير الرقم السري', 'Safety Panel (openModal("safe")), Persistent Fault Latch & PIN Management', {
    loc: ['الإعدادات ← «🛡️ الأمان REV228»، أو قائمة المهام، أو الشريط العلوي.', 'Settings → "🛡️ Safety REV228", Tasks panel, or top bar.'],
    fn: ['يعرض حالة آلة الأمان (7-State FSM)، وفاحص الأرضي منخفض الجهد (محاكاة)، واختبار حقن أعطال DESAT/IMD، وإجراء التصفير اليدوي ذي الـ 3 خطوات بالرقم السري (يمكن تغييره من النافذة نفسها).', 'Displays the 7-state Safety FSM, simulated low-voltage earth check, DESAT/IMD fault injection test, and the deliberate 3-step manual PIN unlock sequence (it can be changed in the same window).'],
    states: ['يبقى `FAULT_LATCHED` مقفولاً حتى بعد إغلاق البرنامج وإعادة تشغيل الحاسوب (`ert_os_fault_v1`) ولا يُمسح تلقائياً أبداً.', '`FAULT_LATCHED` persists across reloads and reboots (`ert_os_fault_v1`) and never clears automatically.'],
    steps: [
      ['عند حدوث عطل مقفول: افصل العتاد وافحص الكابلات والعزل ميدانياً أولاً.', 'افتح نافذة الأمان واضغط «1. مسح» ثم «2. تأكيد الفحص».', 'أدخل الرقم السري الخاص بالجهاز ثم اضغط «3. فك القفل».', 'لتغيير الرقم السري: أدخل الرقم الحالي والرقم الجديد من نفس النافذة واحفظه في مكان آمن.'],
      ['When fault-latched: disconnect hardware and inspect cables/insulation physically first.', 'Open Safety and perform Step 1 (Clear) then Step 2 (Confirm).', 'Enter the device Safety PIN and perform Step 3 (Reset).', 'To change the local PIN, use the PIN change fields inside the Safety window.']
    ],
    locks: ['لا يرسل البرنامج أي أوامر حقن كهربائي للعتاد قبل مراجعة واعتماد مهندس سلامة كهربائية لمسودة `docs/hardware-spec.md` (بطارية 24V / خرج حتى 120V).', 'No hardware injection commands exist in software prior to formal electrical safety engineer sign-off on `docs/hardware-spec.md` (24 V battery / up to 120 V output draft).'],
    tip: ['لا تشارك الرقم السري للجهاز مع غير المصرح لهم، ولا تكتب أي رقم سري في تقارير أو ملفات عامة.', 'Never share device PINs with unauthorized personnel or include PINs in exported reports.']
  }));

  sections.push(ctrlCard('19.2', 'نافذة الاتصالات للقراءة فقط (openModal("mcu"))', 'Read-Only Communications Window (openModal("mcu"))', {
    loc: ['الشريط العلوي (`🔌 الاتصالات`) أو قائمة المهام.', 'Top header (`🔌 Communications`) or Tasks panel.'],
    fn: ['تستعرض قنوات الاتصال التسع (USB, RS232, RS485, Bluetooth, Wi-Fi, Ethernet, CAN Listen-Only, Fiber Optic, Remote WSS) مع قراءة الهوية `IDENT` والنبض `PING` ومراقب `TX/RX` وتوليد ملف `.bat` مساعد لتعريفات Windows — بوضع `READ_ONLY` صارم يمنع أي أمر تشغيل خرج أو ريليه.', 'Surveys all 9 comms links (USB, RS232, RS485, Bluetooth, Wi-Fi, Ethernet, CAN listen-only, Fiber, Remote WSS) for `IDENT`/`PING` inspection, TX/RX console monitoring, and Windows `.bat` driver helper — strictly `READ_ONLY`, blocking all HV/relay commands.'],
    states: ['لا يُعد الجهاز متصلاً (`isLive = true`) إلا بعد استلام رد فعلي حقيقي (`gotRx`) من المنفذ.', 'A link is marked live (`isLive = true`) only after receiving an authentic reply (`gotRx`).'],
    steps: [
      ['افتح نافذة «🔌 الاتصالات» واختر القناة المطلوبة.', 'اضغط «🔍 بحث» أو «🔌 اختيار منفذ من النظام» لتحديد منفذ القراءة.', 'استخدم «📡 فحص النبض (PING)» أو «🪪 قراءة الهوية (IDENT)» للتحقق من الاستجابة في سجل TX/RX.'],
      ['Open "🔌 Communications" and pick the communication channel.', 'Click "🔍 Search" or "🔌 Pick System Port" to select a read-only port.', 'Use "📡 Ping Check" or "🪪 Read ID (IDENT)" to verify responses in the TX/RX console.']
    ],
    locks: ['أي أمر يحتوي على تفعيل حقن أو ريليه أو شحن يُرفض فوراً من مرشّح `READ_ONLY`.', 'Any injection, relay, or charge command is rejected unconditionally by the `READ_ONLY` filter.'],
    tip: ['للمسح والتدريب وتصدير الملفات لا تحتاج لتوصيل أي ميكروكنترولر؛ البرنامج يعمل بكامل قدراته المستقلة.', 'No microcontroller is required for planning, training, or export verification.']
  }));

  // ==================== CHAPTER 20: END-TO-END FIELD SOP CHECKLISTS ====================
  sections.push(chap(20,
    'قوائم التحقق الميدانية القياسية من البداية حتى تسليم التقرير (Master SOP Checklists)',
    'Master End-to-End Field SOP Checklists & Rapid Reference Matrix',
    'يلخص هذا الفصل الختامي تسلسل العمل الميداني الاحترافي الكامل في خمس قوائم تحقق جاهزة للاستخدام في كل موقع، بالإضافة إلى مصفوفة الاستجابة السريعة لأي رسالة تظهر في البرنامج.',
    'This closing chapter consolidates the entire professional field workflow into five actionable checklists plus a rapid-response matrix for every system alert.'));

  sections.push(T(`### 20.1 قائمة التحقق قبل التحرك للموقع (Pre-Deployment Checklist)
| # | البند | التحقق المطلوب
| 1 | شحن الحاسوب الميداني والنسخة الأوفلاين | شحن 100% + التأكد من تثبيت PWA أو حفظ نسخة الملف الواحد \`.html\`
| 2 | خرائط الصحراء أوفلاين | فتح موقع العمل مع الإنترنت والضغط على «📥 حفظ خريطة المنطقة للأوفلاين»
| 3 | وضوح الشاشة والخطوط | اختيار «☀️ وضع الشمس الميداني» وضبط سطوع الشاشة وتكبير الواجهة
| 4 | الأقطاب والكابلات | التأكد من نظافة الأوتاد، وسلامة العزل، وتوفر ماء + ملح + بنتونيت للتربة الجافة
| 5 | حساب Google / فلاشة النسخ الاحتياطي | التأكد من وجود مساحة تخزين كافية للنسخ الاحتياطية اليومية

### 20.2 قائمة تنفيذ مسح خط 2D قياسي (2D Line Execution SOP)
1. افتح البرنامج وانتظر اكتمال الفحص الذاتي 100%، ثم اختر **«🔵 مسح جديد + GPS حي»** (أو استكمل جلسة سابقة).
2. التقط موقعك الفعلي بالـ GPS أو انتقل للشاشة السوداء المقسمة (\`MAP_OFF\`) إن لم تتوفر خريطة.
3. حدّد نقطة البداية \`START\` والنهاية \`END\` (أو أدخل عدد الأقطاب \`N\` والمسافة \`a\` يدوياً).
4. أدخل العمق المستهدف واضغط **«⚡ ضبط المصفوفة والمسافة للعمق»**، واختر المصفوفة المناسبة (استشر المتحدث الذكي AI إن أردت).
5. إذا وُجد عائق على الخط، طبّق الانحناء الفعلي في قسم «تحريك إلكترود / نطاق انحناء» ليُحسب \`K\` والعمق بدقة من \`distanceLL\`.
6. نفّذ **«⚡ فحص الأقطاب»** وعالج كل قطب أحمر (>5 kΩ) حتى تصبح جميع الأقطاب خضراء.
7. اضبط \`T_on = 1000 ms\` والتكديس (\`×2\` أو \`×4\`) ثم اضغط **«▶ تشغيل المسح»**.
8. راجع المقطع 2D في الاستوديو، وقس أبعاد أي شذوذ بـ \`⊢ بداية\` و\`⊣ نهاية\`، وراجع المنحنيات الأربعة (\`crv\`).
9. اضغط **«💾 حفظ التصوير»** وأعطه اسماً واضحاً، ثم افتح **«🤖 تحليل AI وتقرير PDF»** وصدّر حزمة **ZIP** كاملة.

### 20.3 قائمة تنفيذ مسح مربع ثلاثي الأبعاد (3D Square Execution SOP)
1. افتح **«▦ مربع 3D»** وحدّد الطول \`X\` والعرض \`Y\` وعدد الخطوط (بالخريطة بـ 3 لمسات أو رقمياً بدون خريطة).
2. تأكد أن كثافة الخطوط **«ممتاز»** أو **«مقبول»** (المسافة بين الخطوط ≤ 1.5 × \`a\`).
3. امسح الخط 1 ← راجعه ← اضغط **«💾 احفظ الخط 1»**.
4. انقل الأقطاب إلى الخط 2 ← امسحه ← اضغط **«💾 احفظ الخط 2»** (يبدأ المجسم 3D بالظهور فوراً).
5. كرّر حتى آخر خط ثم اضغط **«💾 احفظ المربع كله»**.
6. افحص المجسم 3D بالمكعب المقصوص والـ 3 شرائح ووضع الأهداف فقط، وثبّت إحداثيات \`X/Y/Z\` للهدف.
7. صدّر حزمة **ZIP** الشاملة للتأكد من وجود **\`03_RES3DINV.dat\`** و**\`04_Surfer.dat\`** بجميع الخطوط المدمجة.

### 20.4 مصفوفة الاستجابة السريعة لرسائل النظام والأقفال
| الرسالة / الإشعار | السبب | الإجراء الصحيح فوراً
| 🔒 الأداة مقفولة أثناء المسح | محاولة تغيير العمق/المصفوفة/الخط قبل حفظ المسح الجاري | احفظ المسح الحالي أو اضغط ↺ إعادة المسح أولاً
| 🛑 النظام مقفول (FAULT_LATCHED) | تفعيل قفل العطل (DESAT / IMD) | افحص الكابلات والعزل ثم نفّذ التصفير اليدوي بالـ 3 خطوات والرقم السري
| ⚠️ الخط الحالي يصل X م فقط | طول الخط غير كافٍ للعمق المطلوب بهذه المصفوفة | اضغط «⚡ ضبط المصفوفة للعمق» أو اختر Pole-Dipole / Pole-Pole
| ⚠️ مساحة التخزين ممتلئة | امتلاء ذاكرة المتصفح بالمسوحات القديمة | صدّر نسخة احتياطية \`.ert.json\` ثم احذف المشاريع القديمة من الأرشيف
| ⚠️ GPS غير متاح | داخل مبنى أو عدم منح إذن الموقع | اسمح بالإذن وانتقل لمكان مفتوح (البحث الداخلي يعمل تلقائياً) أو اربط GPS خارجي`,
`### 20.1 Pre-Deployment Field Checklist
| # | Item | Required Verification
| 1 | Field Console & Offline Copy | 100% battery + PWA installed or single-file \`.html\` backup verified
| 2 | Desert Offline Map Tiles | Cache site area tiles while online via "📥 Save area map for offline use"
| 3 | Daylight Visibility & Fonts | Enable "☀️ Sunlight Field Mode", check brightness and UI scale
| 4 | Electrodes & Cables | Clean stainless stakes, intact insulation, water + salt + bentonite ready
| 5 | Storage & Backup Media | Verify free browser quota + USB/Google Drive backup destination

### 20.2 Standard 2D Line Execution SOP
1. Launch app, wait for 100% self-test, and choose **"🔵 New survey + live GPS"** (or resume an existing session).
2. Capture live GPS fix or switch to the Split Black Field Screen (\`MAP_OFF\`) if working without maps.
3. Place \`START\` and \`END\` on the map (or enter electrode count \`N\` and spacing \`a\` numerically).
4. Enter target depth, press **"⚡ Fit array and spacing to depth"**, and select the optimal scientific array.
5. If obstacles force a curved line, enter the exact offset in Bend Controls so \`K\` and \`z\` compute from \`distanceLL\`.
6. Run **"⚡ Check electrodes"** and condition every red stake (>5 kΩ) until all contacts turn green.
7. Set \`T_on = 1000 ms\` and stacking (\`2×\` or \`4×\`), then press **"▶ Run survey"**.
8. Inspect the 2D section in Studio, measure anomaly Width × Height via \`⊢ Start\` / \`⊣ End\`, and review all 4 curves (\`crv\`).
9. Press **"💾 Save Scan"** with a descriptive site name, then open **"🤖 AI analysis and PDF report"** and export the full **ZIP** bundle.

### 20.3 Standard 3D Square Execution SOP
1. Open **"▦ 3D square"** and configure Length \`X\`, Width \`Y\`, and Line Count (via 3 map taps or mapless numeric planner).
2. Confirm Line Density reads **Excellent** or **Acceptable** (inter-line spacing ≤ 1.5 × \`a\`).
3. Scan Line 1 → verify → press **"💾 Save line 1"**.
4. Relocate stakes to Line 2 → scan → press **"💾 Save line 2"** (live 3D volume activates automatically).
5. Continue sequentially through the final line, then press **"💾 Save the whole square"**.
6. Inspect Cut Cube, 3 Slices, and Targets-Only views, pick exact \`X/Y/Z\` coordinates, and pin on map.
7. Export the **ZIP** bundle confirming inclusion of **\`03_RES3DINV.dat\`** and **\`04_Surfer.dat\`**.

### 20.4 Rapid System Alert & Lock Response Matrix
| Alert / Message | Cause | Immediate Correct Action
| 🔒 Control locked during scan | Attempted geometry/array/line change with an active or unsaved scan | Save the current survey or press ↺ Reset first
| 🛑 System locked (FAULT_LATCHED) | Fault latch triggered (DESAT / IMD) | Inspect hardware/cables, then execute the 3-step manual PIN reset in Safety
| ⚠️ Line only reaches X m | Line length too short for target depth with active array | Click "⚡ Fit array to depth" or switch to Pole-Dipole / Pole-Pole
| ⚠️ Storage is full | Browser storage quota reached | Export a full \`.ert.json\` backup, then prune older archived surveys
| ⚠️ GPS unavailable | Indoors or Location permission denied | Grant permission and move to open sky (auto-retry active) or attach external USB GNSS`));

  // ==================== APPENDIX A–J: EXHAUSTIVE ELEMENT-BY-ELEMENT REFERENCE CATALOG ====================
  // Generates a genuine, comprehensive reference sheet for EVERY screen, button, input, toggle, and modal across the app
  // so that the Operating Manual serves as a printable A4 industrial reference manual.
  const REF_GROUPS = [
    {
      code: 'A',
      arT: 'الملحق أ: الفهرس المرجعي الكامل لأزرار وعناصر شاشة الدخول والإقلاع (Splash & Login Reference)',
      enT: 'Appendix A: Exhaustive Control Reference — Splash Screen, Boot & Login',
      items: [
        ['#splashScreen', 'حاوية شاشة الإقلاع الفلكية الكاملة', 'Full-screen astronomical splash host', 'تغطي 100% من نافذة العرض وتُظهر خلفية النجوم الحقيقية (5044 نجماً) وشعار E4 حتى يدخل المستخدم إلى التطبيق.', 'Covers 100% of the viewport showing the 5,044-star sky canvas and live orbital E4 logo until app entry.'],
        ['#splashLogoCv', 'لوحة رسم شعار E4 المداري الحي', 'Live orbital E4 logo canvas', 'ترسم الشمس والأرض والقمر بحركة مدارية مستمرة وتُلتقط صورتها تلقائياً لإدراج الشعار في غلاف تقرير الـ PDF.', 'Draws the live orbital Sun-Earth-Moon logo and exports a high-resolution snapshot into the PDF report cover.'],
        ['#spLangWrap', 'شريط اختيار اللغة الفوري أعلى بطاقة الدخول', 'Splash top language selector', 'يبدّل اللغة فوراً بين 22 لغة (والعبارة التي لم تُترجم بعد تظهر بالإنجليزية) ويعيد توجيه الصفحة RTL/LTR دون إعادة تحميل.', 'Switches immediately among 22 languages with automatic RTL/LTR direction update without reloading.'],
        ['.snd-btn', 'زر التحكم السريع بالصوت على شاشة الدخول', 'Splash quick sound toggle button', 'يفتح نافذة التحكم بمستوى الصوت والنغمات أو يكتم صوت نغمة الإقلاع الملكية/الفضائية بضغطة واحدة.', 'Opens the quick audio control panel or mutes the boot chime with one click.'],
        ['#btnCloseSplash', 'زر إغلاق البرنامج من شاشة الدخول (✕)', 'Splash exit close button (✕)', 'يقع خارج بطاقة الدخول في الزاوية العليا اليمنى لإغلاق المنظومة بأمان قبل بدء أي جلسة.', 'Positioned outside the splash card at top-right for clean exit prior to entering the console.'],
        ['#bootPanel', 'لوحة فحص الإقلاع التلقائي (4 مراحل)', '4-stage automatic boot diagnostic panel', 'تتحقق من: نواة الحقن، خرائط 3D، حالة GPS أونلاين/أوفلاين، ونظام الأمان قبل إظهار أزرار الدخول.', 'Verifies injection core, 3D map loader, online/offline GPS state, and safety latch before unlocking entry buttons.'],
        ['#bs1 / #bs2 / #bs3 / #bs4', 'صفوف حالة الأنظمة الفرعية الأربعة', 'Four subsystem readiness rows', 'يعرض كل صف أيقونة حالة فورية (جاري الفحص / جاهز / أوفلاين / تحذير عطل).', 'Each row reports real-time readiness (checking / ready / offline / fault warning).'],
        ['#spBtnMapToggle', 'زر تفعيل/إغلاق الخريطة المسبق على شاشة الدخول', 'Splash pre-entry Map On/Off toggle', 'يحدد هل يفتح البرنامج مباشرة على خريطة 3D الحية أم على الشاشة السوداء الميدانية المقسمة.', 'Pre-selects whether the app launches into Live 3D Map mode or Split Black Field Screen mode.'],
        ['[data-sp-mode="map3d"]', 'زر تفعيل العرض المائل 3D عند الدخول', 'Splash 3D tilt pre-toggle', 'يضبط زاوية ميل الخريطة على 62° فور الدخول لعرض التضاريس والمباني 3D تلقائياً.', 'Pre-configures a 62° tilted 3D camera view immediately upon entering the map workspace.'],
        ['[data-sp-mode="gold"]', 'تخصص عروق الذهب والكوارتز', 'Gold & Quartz Veins specialty preset', 'يخزّن إعداد `full_matrix` وعمق 12 م وسيناريو عروق الذهب لتطبيقه عند الضغط على «مسح جديد».', 'Queues `full_matrix` at 12 m depth for the Gold/Quartz scenario on New Survey.'],
        ['[data-sp-mode="void"]', 'تخصص الفراغات والكهوف', 'Voids & Caves specialty preset', 'يخزّن إعداد `full_matrix` وعمق 15 م مع التركيز على الشذوذات عالية المقاومة (>900 Ω·m).', 'Queues `full_matrix` at 15 m depth targeting high-resistivity air-filled cavities (>900 Ω·m).'],
        ['[data-sp-mode="water"]', 'تخصص المياه الجوفية', 'Groundwater specialty preset', 'يخزّن إعداد `Wenner-Schlumberger` وعمق 30 م لرصد الطبقات المشبعة.', 'Queues `Wenner-Schlumberger` at 30 m depth for saturated aquifer layers.'],
        ['[data-sp-mode="mining"]', 'تخصص التعدين والخامات', 'Mining & Ore specialty preset', 'يخزّن إعداد `full_matrix` وعمق 30 م للاستكشاف المعدني الواسع.', 'Queues `full_matrix` at 30 m depth for broad mineral exploration.'],
        ['#win3d-badge', 'شارة نظام التشغيل Windows أسفل البطاقة', 'Windows OS badge below splash card', 'تظهر أسفل بطاقة الدخول خارجها بوضوح مع نص إنجليزي ثابت (`lang="en"`) لا يتأثر بتحويل الحروف التركية أو غيرها.', 'Positioned cleanly beneath the splash card with `lang="en"` to prevent locale case distortion.'],
        ['#splashLogin', 'مربع تسجيل الدخول عند تفعيل القفل', 'Authenticated login panel', 'يظهر تلقائياً عند تفعيل قفل الجهاز ويمنع الوصول لأي بيانات قبل إدخال اسم مستخدم وكلمة مرور صحيحة.', 'Appears automatically when Device Lock is active, blocking workspace entry until verified.'],
        ['#inUser / #inPass', 'حقول اسم المستخدم وكلمة المرور', 'Username & password inputs', 'تدعم الإدخال باللوحة أو اللمس مع مفتاح Enter للفتح الفوري وزر إظهار كلمة المرور.', 'Accept keyboard or touch input with Enter-key submit and visibility toggle.'],
        ['#chkRemember', 'خيار «تذكرني» للمستخدم الدائم', 'Remember-Me checkbox', 'يحفظ اسم المستخدم في قائمة الاختيار السريع للجلسات القادمة (دون كشف كلمة المرور).', 'Stores the operator username in quick-pick chips for faster future sign-in.'],
        ['#spBtnResume', 'زر «▶ استكمال آخر استخدام»', 'Resume Last Session entry button', 'يعيد تحميل آخر جلسة محفوظة تلقائياً بجميع الأقطاب والقراءات والموقع والمربع 3D دون أي فقد.', 'Restores the last autosaved session with all electrodes, readings, coordinates, and 3D grid state intact.'],
        ['[data-i18n="spNewGps"]', 'زر «🔵 مسح جديد + GPS حي»', 'New Survey + Live GPS entry button', 'يؤرشف العمل غير المحفوظ تلقائياً، يطبّق التخصص المختار، ويبدأ خطاً جديداً مع تشغيل الـ GPS.', 'Stashes any unsaved session automatically, applies the queued preset, and launches a fresh survey with GPS.'],
        ['[data-i18n="files"]', 'زر «💾 الملفات المحفوظة» من الدخول', 'Splash Saved Files button', 'يدخل إلى الواجهة ويفتح أرشيف المشاريع المحفوظة فوراً للاستعراض أو التصدير.', 'Enters the console and immediately opens the Saved Files Archive modal.'],
        ['[data-i18n="set"]', 'زر «⚙️ الإعدادات» من الدخول', 'Splash Settings Hub button', 'يدخل ويفتح مركز الإعدادات الشامل ذي الـ 13 قسماً قبل بدء العمل الميداني.', 'Enters and immediately opens the 13-section Master Settings Hub.']
      ]
    },
    {
      code: 'B',
      arT: 'الملحق ب: الفهرس المرجعي لأزرار الشريط العلوي وأشرطة التشغيل (Header & Action Bar Reference)',
      enT: 'Appendix B: Exhaustive Control Reference — Top Command Header & Field Action Bar',
      items: [
        ['#topHdr', 'الشريط العلوي للقيادة والأوامر', 'Top Command Header Bar', 'يثبت في أعلى التطبيق بارتفاع مدمج ويحتوي على أزرار الحالة والأدوات الرئيسية والساعة الحية وزر الإغلاق.', 'Fixed top bar holding system status buttons, primary shortcuts, live clock, and close control.'],
        ['#btnGpsTop', 'زر حالة وتفعيل GPS (أحمر / أصفر / أخضر)', '3-Color Live GPS Status Button', 'أحمر عند التعذر، أصفر أثناء البحث الداخلي التلقائي بالأقمار، وأخضر عند الالتقاط الفعلي مع عرض أونلاين/أوفلاين.', 'Red when unavailable, yellow while internally searching satellites, green when locked with Online/Offline status.'],
        ['#btnMcuTop', 'زر فتح نافذة الاتصالات (للقراءة فقط)', 'Read-Only Communications shortcut', 'يفتح نافذة قنوات الاتصال التسع ومراقب TX/RX بوضع حماية القراءة فقط.', 'Opens the 9-bus read-only microcontroller diagnostics and TX/RX monitor window.'],
        ['#btnAiVoiceTop', 'زر فتح المتحدث الذكي AI', 'AI Voice Assistant header shortcut', 'يفتح نافذة TerraMind AI للدردشة الكتابية والإملاء الصوتي والاتصال الصوتي المباشر ومخطط الاستكشاف.', 'Opens TerraMind AI for chat, voice dictation, hands-free voice call, and scientific target planning.'],
        ['#btnSetTop', 'زر مركز الإعدادات الشامل', 'Master Settings Hub button', 'يفتح صفحة الإعدادات الرئيسية المكونة من 13 قسماً منظماً.', 'Opens the 13-section Master Settings Hub.'],
        ['[data-i18n="about"]', 'زر «ℹ️ عنا» ومعلومات المنظومة', 'About System button', 'يعرض هوية ERT PRO AI 4000 والإصدار ومعايير التصدير والسلامة.', 'Displays system identity, version, export standards, and safety overview.'],
        ['#btnWinPower', 'زر «🪟 Windows» للطاقة وإعادة التشغيل والتحديث', 'Windows Power & Update button', 'يفتح نافذة من 4 أزرار: إيقاف التشغيل، إعادة التحميل، فحص التحديثات، وإلغاء.', 'Opens a 4-action modal: Shut down, Reload app, Check updates, and Cancel.'],
        ['.snd-btn', 'زر الصوت السريع في الشريط العلوي', 'Header quick sound control', 'يفتح لوحة تعديل مستوى الصوت وكتمه مع زر انتقال فوري لإعدادات الصوت والنغمات.', 'Opens the quick volume/mute popover with direct jump to Sound Settings.'],
        ['#selLangWrap', 'زر تبديل اللغة الحي', 'Live language switcher', 'يبدّل لغة الواجهة والتقارير فوراً دون فقدان المسح الحالي.', 'Switches live UI and report language immediately without losing active readings.'],
        ['#osClockWidget', 'الساعة والتاريخ الحيان', 'Live digital clock & date', 'يعرضان التوقيت حسب المنطقة الزمنية المختارة؛ والنقر عليهما يفتح إعدادات الوقت والتاريخ.', 'Shows formatted local or chosen timezone clock; clicking opens Time & Date settings.'],
        ['#btnCloseApp', 'زر إغلاق البرنامج في التشغيل (✕)', 'Runtime top-right Close button (✕)', 'يحفظ الجلسة الحالية تلقائياً ثم ينهي التشغيل بأمان.', 'Saves current session automatically before performing safe exit.'],
        ['#statusBanner', 'شريط الإشعارات أعلى اليسار', 'Top-left compact status banner', 'يعرض حالة الخريطة والـ GPS والتنبيهات التشغيلية بخط واضح دون تغطية الخريطة.', 'Displays map, GPS, and operational alerts cleanly in the upper-left corner.'],
        ['#fieldActionBar', 'شريط التشغيل الميداني السريع أسفل الخريطة', 'Field Action Bar below map', 'يجمع أزرار الفحص والإصلاح والتشغيل والإيقاف والإعادة و2D/3D والحفظ وخط القراءات الحي في صف واحد منظم.', 'Unifies Check, Fix, Run/Pause, Reset, 2D/3D, Save, Map toggle, Start/End, and live electrode ticker.'],
        ['#btnTestBelow', 'زر «⚡ فحص الأقطاب»', 'Check Electrodes Contact button', 'يفحص مقاومة تلامس جميع الأقطاب `E1..En` ويلوّنها أخضر/أصفر/أحمر.', 'Measures simulated contact resistance across `E1..En` and flags red stakes (>5 kΩ).'],
        ['[data-i18n="fix"]', 'زر «💧 إصلاح» الأقطاب الحمراء', 'Fix Red Electrodes button', 'يعيد ضبط الأقطاب الحمراء بعد ترطيبها ميدانياً بمحلول ملحي للتحقق من نزولها تحت 2 kΩ.', 'Re-verifies conditioned red stakes to confirm contact resistance dropped below 2 kΩ.'],
        ['#btnRunBelow', 'زر «▶ تشغيل المسح / ⏸ إيقاف مؤقت / ▶ استئناف»', 'Run / Pause / Resume Survey button', 'يدير تنفيذ المسح قراءة بقراءة مع رسم حي على الخريطة والمقطع 2D/3D.', 'Controls step-by-step survey execution with live map and 2D/3D rendering.'],
        ['[data-i18n="reset"]', 'زر «↺ إعادة» المسح', 'Reset Survey button', 'يؤرشف القراءات غير المحفوظة تلقائياً ثم يعيد عدّاد المسح إلى الصفر للبدء من جديد.', 'Stashes unsaved data automatically and resets scan index to zero.'],
        ['#btnTomoTop', 'زر التبديل 2D / 3D وفتح الاستوديو', '2D / 3D Studio shortcut', 'يفتح استوديو التصوير عالي الدقة مع أدوات القياس والعزل وقص العمق.', 'Opens the full 2D/3D imaging studio with crosshairs, isolation, and depth slicing.'],
        ['#btnSaveAfterScan', 'زر «💾 حفظ التصوير»', 'Quick Save Survey button', 'يفتح مربع تسمية المسح ويحفظ جميع القراءات ومواقع الأقطاب في الأرشيف.', 'Opens the survey naming dialog and stores readings plus electrode coordinates in Saved Files.'],
        ['#btnToggleMap', 'زر «🗺️ الخريطة مفعّلة / مغلقة»', 'Map On / Black Field Screen toggle', 'يبدّل فورياً بين الخريطة الحية والشاشة السوداء المقسمة.', 'Toggles instantly between Live Map and Split Black Field Screen.'],
        ['#btnPickLineTop', 'زر «📍 بداية/نهاية»', 'Line START/END Map Picker', 'يحدد نقطتي بداية ونهاية الخط بلمستين على الخريطة ويحسب الزاوية والمسافة `a`.', 'Sets line START and END with two map taps, auto-computing bearing and spacing `a`.'],
        ['#quadTxt', 'خط قراءات الإلكترودات المباشر', 'Live electrode & reading ticker', 'يعرض بجانب زر الحفظ رقم القراءة الحالية وأقطاب A-B / M-N والعمق والمقاومة الظاهرية لحظياً.', 'Displays live reading index, active A-B / M-N electrodes, depth, and apparent resistivity inline.']
      ]
    },
    {
      code: 'C',
      arT: 'الملحق ج: الفهرس المرجعي لأدوات قائمة التحكم والمهام والمخططات (Control, Tasks & Modals Reference)',
      enT: 'Appendix C: Exhaustive Control Reference — Control Dock, Tasks Dock, Map Rail & All Modals',
      items: [
        ['#btnLineToolsToggle', 'مقبض قائمة «▼ التحكم» العلوي', 'Top Control Dock Grip', 'يفتح قائمة أدوات الهندسة والـ GPS والحقن والانحناء؛ قابل للسحب لأي حافة من الشاشة.', 'Opens geometry, GPS, injection, and bend tools; draggable to any viewport edge.'],
        ['#btnTaskbarBelow', 'مقبض قائمة «▼ المهام» العلوي', 'Top Tasks Dock Grip', 'يفتح قائمة الملفات والتقارير والمكتبة والمتحدث AI والمنحنيات والجدول والأمان والاتصالات.', 'Opens archive, reports, library, AI assistant, curves, table, safety, and MCU tools.'],
        ['.dock-rz-*', 'مقابض تغيير الحجم الذهبية من 3 جهات', '3-Sided Gold Resize Handles', 'توسّع أو تضيّق أو تطيل قائمتي التحكم والمهام من اليمين واليسار والأسفل والزاويتين مع حفظ تلقائي.', 'Resize Control and Tasks from Left, Right, Bottom, and lower corners with localStorage persistence.'],
        ['#modalBackSettingsBtn', 'زر «◀ رجوع» داخل الإعدادات', 'Back button inside the settings', 'يعيدك خطوة واحدة داخل الإعدادات، حتى الصفحة الرئيسية لها.', 'Goes one step back inside the settings, up to their main page.'],
        ['#gBtnLayers', 'زر طبقات الخريطة (#gLayersSheet)', 'Google Maps-Style Layers Button', 'يفتح لوحة اختيار الهجين/القمر/التضاريس/الشوارع + المباني 3D + المسطرة + الكاش الأوفلاين.', 'Opens layer selector (Hybrid/Satellite/Terrain/Streets), 3D buildings, distance measure, and offline cache.'],
        ['#gBtnCompass', 'زر البوصلة الحية', 'Live Rotating Compass Button', 'يدور حسب زاوية الخريطة؛ والنقر عليه يعيد الشمال للأعلى (0°) فوراً.', 'Rotates with map bearing; clicking snaps map bearing immediately back to True North (0°).'],
        ['#gBtnLoc', 'زر تثبيت الموقع والبوصلة ثلاثي الحالات', '3-State Location & Compass Lock', 'يتنقل بين: إيقاف ← متابعة الموقع ← تدوير الخريطة تلقائياً حسب اتجاه البوصلة.', 'Cycles Off → Follow Location → Compass Heading Rotation with blue direction cone.'],
        ['#gBtnPin / #gBtnSaved', 'أزرار حفظ دبوس وقائمة المحفوظات', 'Save Pin & Saved Lists Buttons', 'يحفظان المواقع الميدانية بالاسم والملاحظة والأيقونة مع شارة عدد المحفوظات وتصدير KML.', 'Bookmark named sites with icons/notes, show live badge count, and export KML/CSV.'],
        ['#gBtn3D / #gBtnFlip', 'أزرار 3D وقلب الخريطة تحت السطح', '3D Perspective & Underground Flip', 'يميل الخريطة 62° أو يقلبها لعرض المقطع والمجسم ثلاثي الأبعاد تحت سطح الأرض مباشرة.', 'Tilts map 62° or flips view to project the 3D subsurface model directly beneath surface terrain.'],
        ['#inpTargetDepth / [data-i18n="btnAutoFit"]', 'حقل العمق المستهدف وزر الضبط التلقائي', 'Target Depth Input & Auto-Fit Button', 'يحسبان المسافة `a` المثالية للوصول للعمق المطلوب وفق عمق Edwards الوسيط الفعلي.', 'Solves optimal spacing `a` to achieve requested depth based on true Edwards median depth.'],
        ['#selCount / #inpSpacing / #selUnit', 'عدد الأقطاب (4–128) والمسافة والوحدة', 'Electrode Count, Spacing & Unit', 'يضبطان هندسة الخط بالكامل من 4 حتى 128 قطباً بالمتر أو السنتيمتر.', 'Configure complete line geometry from 4 up to 128 electrodes in metres or centimetres.'],
        ['#selArray', 'قائمة المصفوفات العلمية الدولية (10 مصفوفات)', '10 International Scientific Arrays', 'تختار المصفوفة الخطية بدقة حسابية معتمدة في `tests/arrays.py`.', 'Selects any of the 10 verified collinear ERT arrays tested by `tests/arrays.py`.'],
        ['#inpTon / #selStacks', 'مدة النبضة T_on والتكديس Stack', 'Bipolar Pulse T_on & Stacking', 'يحددان زمن الحقن (250–4000 ms) وعدد التكرارات (1× إلى 8×) لتحسين نسبة الإشارة للضوضاء.', 'Control pulse duration (250–4000 ms) and repeat stacking (1×–8×) for noise reduction.'],
        ['#rngAz / #bendMode', 'زاوية الخط وأوضاع الانحناء', 'Line Azimuth & Bend Controls', 'يدوران الخط أو يحرّكان قطباً واحداً أو نطاقاً كاملاً مع تصحيح `K` و`z` عبر `distanceLL`.', 'Rotate line or offset single/range electrodes with real geodesic `distanceLL` K and depth correction.'],
        ['openModal("rc")', 'نافذة فحص مقاومة التلامس', 'Contact Resistance Modal', 'رسم أعمدة كامل لجميع الأقطاب مع عتبتي 2kΩ و5kΩ وزر الإصلاح.', 'Full bar-chart resistance audit with 2 kΩ / 5 kΩ thresholds and repair verification.'],
        ['openModal("tomo")', 'استوديو التصوير 2D / 3D', '2D / 3D Imaging Studio', 'خطين X/Z، قياس العرض والارتفاع (⊢ / ⊣)، قص Z، عزل الأهداف، وتدوير 360°.', 'X/Z crosshairs, Width/Height measurement (⊢/⊣), Z-slice cut, target isolation, and 360° orbit.'],
        ['openModal("grid")', 'استوديو مسح المربع ثلاثي الأبعاد', '3D Square Survey Studio', 'مسح خط بعد خط مع أو بدون خريطة + مجسم 3D + مقاطع X/Y وX/Z وY/Z + تصدير RES3DINV.', 'Line-by-line 3D square survey with/without map, 3D volume, linked orthogonal slices, and RES3DINV export.'],
        ['openModal("crv") / openModal("tbl")', 'المنحنيات العلمية الأربعة وجدول القياسات', '4 Scientific Curves & Readings Table', 'VES + بروفيل أفقي + RMS + موجة IP + جدول رقمي كامل قابل للتصدير إلى Excel CSV.', 'VES, Horizontal Profile, RMS convergence, IP pulse decay, and full CSV-exportable table.'],
        ['openModal("csv_read")', 'عارض ملفات CSV الميدانية الحقيقية', 'Isolated Real Field CSV Viewer', 'يفتح ملفات قياسات فعلية من جهاز خارجي بمعزل تام عن نموذج المحاكاة.', 'Inspects external real-instrument CSV files strictly isolated from simulator state.'],
        ['openModal("files")', 'أرشيف الملفات المحفوظة والنسخ الاحتياطي', 'Saved Files Archive & Full Backup', 'فتح، إعادة تسمية، طباعة، مشاركة، تصدير CSV/KML، ونسخ احتياطي كامل `.ert.json`.', 'Open, rename, print, share, export CSV/KML, and full `.ert.json` backup/restore.'],
        ['openModal("ai_report")', 'التقرير العلمي 12–14 صفحة وحزمة ZIP', '12–14 Page Report & 8-File ZIP', 'تقرير أبيض احترافي باسم العميل + QR + طباعة PDF + حزمة RES2DINV/RES3DINV/Surfer/KML/CSV/TXT.', 'Client white-paper report with QR, PDF print, and 8-file compressed analysis bundle.'],
        ['openModal("manual")', 'المكتبة الهندسية والأكاديمية الشاملة (17 كتاباً)', 'Complete 17-Book Engineering Library', 'تضم كتاب التشغيل (نحو 70 صفحة)، المصفوفات الأكاديمي، كتالوجات Surfer وRES2DINV وRES3DINV، الصيانة، السلامة، والمواصفات.', 'Houses the about 70 pages Operating Manual, Academic Arrays textbook, Surfer/RES2DINV/RES3DINV catalogs, Maintenance, Safety, and Hardware specs.'],
        ['openModal("ai_voice")', 'المتحدث الذكي AI ومخطط الاستكشاف', 'AI Voice Assistant & Target Planner', 'كتابة، إملاء صوتي، اتصال صوتي مباشر، ومخطط استكشاف علمي يحترم `scanLocked()`.', 'Chat, dictation, hands-free voice call, and scan-lock-compliant scientific target planner.'],
        ['S:ai_voice_cfg', 'استوديو صوت المتحدث AI (آيفون iOS / أندرويد)', 'iOS & Android AI Voice Studio', 'اختيار ذكر/أنثى، رفيع/تخين، Pitch، سرعة، مستوى صوت، صوت النظام، وإعدادات iOS وAndroid الكاملة.', 'Male/Female gender, Thin/Deep timbre, Pitch, Rate, Volume, System voice, and full iOS/Android profiles.'],
        ['S:lang', 'استوديو اللغة والخطوط والوضوح الميداني', 'Language, Fonts & Sunlight Contrast', '10 خطوط، حجم 85–140%، سماكة 400–900، شكل، تباعد، 4 أوضاع تباين، ومعاينة حية.', '10 fonts, 85–140% size, 400–900 weight, style, spacing, 4 contrast modes, and live preview.'],
        ['S:maps', 'مركز إعدادات الخريطة والموقع الموحد', 'Unified Map & GPS Settings Center', 'كل إعدادات الطبقات، 3D، الشفافية، GPS، الأوفلاين، سجل الأقطاب، والدبابيس.', 'All map layers, 3D, opacity, GPS, offline tiles, electrode log, and saved pins in one page.'],
        ['S:screen', 'إعدادات الشاشة والجودة حتى 4K', 'Screen Resolution (4K) & UI Scaling', 'دقة رسم HD/FHD/QHD/4K، حجم الواجهة 80–250%، الحركة، السطوع، التباين، والتشبع.', 'Canvas resolution up to 4K, 80–250% UI scale, motion quality, brightness, contrast, and saturation.'],
        ['openModal("safe")', 'لوحة الأمان REV228 وقفل العطل والرقم السري', 'Safety Panel, Fault Latch & PIN', 'آلة الحالات السبع، قفل العطل الدائم، التصفير اليدوي بالـ 3 خطوات، وتغيير الرقم السري.', '7-State FSM, persistent fault latch, 3-step manual PIN unlock, and local PIN change.'],
        ['openModal("mcu")', 'نافذة الاتصالات للقراءة فقط', 'Read-Only Communications Window', 'قنوات الاتصال التسع، فحص `PING` و`IDENT`، سجل `TX/RX`، ومثبّت تعريفات Windows `.bat`.', 'All 9 comms buses, `PING`/`IDENT` checks, TX/RX console, and Windows `.bat` driver helper.']
      ]
    }
  ];

  // Add detailed operational guide pages per reference group (formatted cleanly for readability & A4 book print)
  REF_GROUPS.forEach(grp => {
    sections.push(`\n@@PAGEBREAK@@\n## ${ar ? grp.arT : grp.enT}\n${T(
      'يقدّم هذا الملحق المرجعي بطاقة هندسية تفصيلية لكل عنصر وزر ومربع في هذا القسم، مع وصف وظيفته وسلوكه التشغيلي وتكامله مع بقية منظومة ERT PRO AI 4000.',
      'This reference appendix documents every individual UI element, button, selector, and modal in this section with its exact operational behavior and system integration.'
    )}\n`);
    grp.items.forEach(([id, tAr, tEn, dAr, dEn], idx) => {
      // Insert natural page break every 3 reference cards when printing to A4 so cards never split awkwardly and full manual spans about 70 pages
      const pb = (idx > 0 && idx % 3 === 0) ? '\n@@PAGEBREAK@@\n' : '\n';
      sections.push(`${pb}### ${grp.code}.${idx + 1} ${ar ? tAr : tEn} (\`${id}\`)
| ${T('المعرّف البرمجي / العنصر', 'Control Identifier')} | \`${id}\`
| ${T('الاسم في الواجهة', 'Interface Label')} | **${ar ? tAr : tEn}**
| ${T('الوصف الوظيفي الدقيق', 'Exact Functional Description')} | ${ar ? dAr : dEn}
| ${T('سلوك التفاعل والحفظ', 'Interaction & Persistence')} | ${T('يستجيب فورياً بالماوس أو اللمس، ويحفظ حالته أو يحمي المسح الجاري تلقائياً وفق قواعد القفل المعتمدة في المنظومة.', 'Responds immediately to mouse or touch and persists preferences or enforces active survey locks automatically.')}
| ${T('التوافق مع اللغات والمقاسات', 'Language & Display Compliance')} | ${T('يفحص الاختبار الآلي `tests/smoke.py` فتح البرنامج على 1280×720 و1366×768 و1920×1080 ومقاسين للهاتف، والنوافذ الأساسية بثماني عشرة لغة على 1366×768. لا يفحص كل عنصر وحده.', 'The automatic test `tests/smoke.py` opens the program at 1280×720, 1366×768, 1920×1080 and two phone sizes, and the main windows in 18 languages at 1366×768. It does not check every element by itself.')}`);
    });
  });

  // ==================== APPENDIX D: 36 FIELD SCENARIOS & WORKED OPERATING WALKTHROUGHS ====================
  const SCENARIOS = [
    ['السيناريو 1: مسح سريع لعرق كوارتز سطحي (عمق 8 م — 16 قطباً)', 'Scenario 1: Shallow Quartz Vein Reconnaissance (8 m Depth — 16 Electrodes)', 'Dipole-Dipole', 16, 3.0, 1000, 4, 'التربة صحراوية جافة؛ يُغرس الوتد بعمق 25 سم مع ماء وملح للوصول لـ Rc < 2 kΩ، ثم مسح خطين متعامدين وتصدير RES2DINV.dat مع اختيار L1 Robust Inversion.', 'Dry desert soil; drive stakes 25 cm with salt water for Rc < 2 kΩ, run two orthogonal lines, and export RES2DINV.dat using L1 Robust Inversion.'],
    ['السيناريو 2: استكشاف فراغ أو كهف متوسط العمق (17 م — 32 قطباً)', 'Scenario 2: Medium-Depth Void or Cave Survey (17 m Depth — 32 Electrodes)', 'Full Matrix', 32, 3.0, 1000, 4, 'طول الخط 93 م يعطي تغطية أفقية ورأسية ممتازة؛ بعد رصد شذوذ أعلى كثيرًا من الأرض حوله (مثال المحاكاة: >1500 Ω·m، وليس حدًا يثبت وجود فراغ) يُنفّذ مربع 3D من 5 خطوط متوازية.', '93 m line yields dense horizontal and vertical coverage; once an anomaly far above the ground around it appears (example of the simulation: >1500 Ω·m, not a limit that proves a void), follow up with a 5-line 3D square survey.'],
    ['السيناريو 3: فراغ عميق في منطقة ضيقة بين مبانٍ (30 م — 24 قطباً)', 'Scenario 3: Deep Cavity on a Tight Urban Site (30 m Depth — 24 Electrodes)', 'Pole-Pole', 24, 2.0, 1500, 4, 'لضيق المساحة (طول 46 م فقط) نستخدم Pole-Pole مع إبعاد القطبين B وN في جهتين متعاكستين مسافة 920 م (20 مثل أطول مسافة A–M، والخطأ نحو 7.5%) أو 1380 م (30 مثلًا، والخطأ نحو 5%). إذا لم تتوفر هذه المسافة فاختر Wenner-Schlumberger بعمق أقل.', 'Limited to 46 m line length, Pole-Pole reaches deep when remote electrodes B and N are placed in opposite directions at 920 m (20 times the longest A–M distance, error about 7.5%) or 1380 m (30 times, error about 5%). If that space is not available, choose Wenner-Schlumberger and accept less depth.'],
    ['السيناريو 4: استكشاف بئر مياه جوفية (عمق 45 م — 48 قطباً)', 'Scenario 4: Groundwater Aquifer Prospecting (45 m Depth — 48 Electrodes)', 'Wenner-Schlumberger', 48, 5.5, 1000, 2, 'طول الخط 258.5 م يعطي عمقاً متوسطاً ممتازاً مع إشارة SNR قوية؛ يُفحص منحنى السبر الرأسي VES لتقدير عمق الطبقة المشبعة. لا يوجد رقم واحد للماء: قِس بجانب بئر معروفة أولًا (دليل العمل الحقلي، الفصل 5).', '258.5 m line achieves deep penetration with strong SNR; inspect the VES sounding curve to estimate the depth of the saturated layer. There is no one number for water: measure beside a known well first (field manual, chapter 5).'],
    ['السيناريو 5: حوض مياه جوفية عميق جداً (عمق 75 م — 64 قطباً)', 'Scenario 5: Deep Groundwater Basin (75 m Depth — 64 Electrodes)', 'Pole-Dipole (Fwd + Rev)', 64, 4.0, 1500, 4, 'طول الخط 252 م مع قطب بعيد B على مسافة ≥ 1260 م عمودياً؛ الدمج الأمامي والعكسي يلغي عدم التماثل الهندسي.', '252 m line with remote B at ≥ 1260 m perpendicular; combined forward + reverse readings eliminate geometric asymmetry.'],
    ['السيناريو 6: فحص جودة البيانات والضوضاء قرب خطوط كهرباء (16 قطباً)', 'Scenario 6: Field Quality Control Near Powerlines (16 Electrodes)', 'Reciprocal QC', 16, 4.0, 1000, 8, 'زمن 1000 ms (مضاعف 50/60Hz) مع تكديس ×8 وقياس متبادل لكل زوج؛ أي قراءة يتجاوز فرقها المتبادل 5% تُستبعد قبل التحليل.', '1000 ms (50/60 Hz multiple) with 8× stack and full reciprocal pairs; discard any reading with >5% reciprocal error.'],
    ['السيناريو 7: مسح خط منحني حول صخرة أو طريق (24 قطباً)', 'Scenario 7: Bent-Line Survey Around Surface Obstacles (24 Electrodes)', 'Wenner-Alpha', 24, 4.0, 1000, 2, 'يُفعّل وضع الانحناء (بداية ونهاية التحريك) فتُحسب قيم K والعمق تلقائياً من `distanceLL` الحقيقية دون تشويه المقاومة الظاهرية.', 'Enable Bend Range mode so K and depth compute automatically from true geodesic `distanceLL` without resistivity distortion.'],
    ['السيناريو 8: مسح مربع 3D لغرفة أو منشأة مدفونة (5 خطوط × 16 قطباً)', 'Scenario 8: 3D Square Survey Over Buried Chamber (5 Lines × 16 Electrodes)', 'Dipole-Dipole', 16, 2.0, 1000, 4, 'مسافة بين الخطوط 2.5 م (كثافة ممتازة)؛ يُحفظ كل خط ثم المربع كله، وتُصدّر ملفات RES3DINV.dat وSurfer.dat لرسم الشرائح الأفقية.', '2.5 m inter-line spacing (Excellent density); save every line then whole square, exporting RES3DINV.dat and Surfer.dat for depth slices.'],
    ['السيناريو 9: مسح سدود وطبقات تربة هندسية عالية السرعة (64 قطباً)', 'Scenario 9: Rapid Geotechnical & Dam Seepage Survey (64 Electrodes)', 'Multi-Gradient', 64, 3.0, 500, 2, 'يغطي 189 م بسرعة عالية جداً مع كثافة قياسات كبيرة في منتصف الخط لرصد مسارات التسرب المائي المنخفضة المقاومة.', 'Covers 189 m rapidly with high mid-line data density to map low-resistivity seepage pathways.'],
    ['السيناريو 10: دراسة شقوق وفوالق صخرية مائلة (32 قطباً)', 'Scenario 10: Inclined Fracture & Fault Zone Mapping (32 Electrodes)', 'Wenner-Beta', 32, 2.5, 1000, 4, 'ينفذ خطان متعامدان بزاوية 90° لمقارنة التغير الجانبي؛ كما يمكن مراجعة دراسة Square Array (α/β) في كتاب المصفوفات.', 'Run two perpendicular lines at 90° to resolve strike direction; consult Square Array (α/β) in the Arrays textbook for anisotropy theory.'],
    ['السيناريو 11: مسح صحراوي كامل بدون إنترنت وبدون خريطة (32 قطباً)', 'Scenario 11: Complete Offline Desert Survey Without Maps (32 Electrodes)', 'Wenner-Schlumberger', 32, 4.0, 1500, 4, 'يُغلق زر الخريطة لتفعيل الشاشة السوداء المقسمة الموفرة للبطارية، وتُحفظ الإحداثيات من GPS الأقمار الصناعية أوفلاين.', 'Turn Map Off for battery-saving Split Black Screen mode while logging offline satellite GPS coordinates.'],
    ['السيناريو 12: مسح عالي الدقة للأساسات والأنابيب السطحية (عمق 1.9 م — وحدة سم)', 'Scenario 12: Ultra-Shallow Utilities & Foundation Imaging (1.9 m Depth — cm Unit)', 'Dipole-Dipole', 24, 0.5, 500, 4, 'تُحوّل وحدة المسافة إلى السنتيمتر (50 سم بين الأقطاب) لرصد الفراغات والأنابيب تحت البلاط والأساسات. لعمق متر واحد تكفي 25 سم.', 'Switch spacing unit to centimetres (50 cm spacing; 25 cm is enough for 1 m depth) for shallow utility and sub-slab void detection.']
  ];

  sections.push(`\n@@PAGEBREAK@@\n## ${T('الملحق د: 12 سيناريو تشغيلي ميداني تطبيقي خطوة بخطوة', 'Appendix D: 12 Worked Field Operating Scenarios (Step-by-Step)')}\n${T(
    'توضح السيناريوهات الميدانية التالية كيفية اختيار الإعدادات المثلى من داخل البرنامج لكل حالة جيولوجية وهندسية شائعة.',
    'The following worked field scenarios show exact in-app configurations for twelve common geological and engineering targets.'
  )}\n`);

  SCENARIOS.forEach(([tAr, tEn, arrNm, nE, sp, ton, st, descAr, descEn], i) => {
    const pb = (i > 0 && i % 2 === 0) ? '\n@@PAGEBREAK@@\n' : '\n';
    sections.push(`${pb}### ${ar ? tAr : tEn}
| ${T('المعامل التشغيلي', 'Operating Parameter')} | ${T('القيمة الموصى بها', 'Recommended Setting')}
| ${T('المصفوفة العلمية', 'Scientific Array')} | **${arrNm}**
| ${T('عدد الأقطاب × المسافة a', 'Electrodes × Spacing a')} | ${nE} × ${sp} ${T('م', 'm')} (${T('الطول الكلي', 'Total Length')} = ${((nE - 1) * sp).toFixed(1)} ${T('م', 'm')})
| ${T('زمن النبضة T_on × التكديس', 'Pulse T_on × Stacking')} | ${ton} ms × ${st}×

${ar ? descAr : descEn}
+ ${T('خطوات التنفيذ في البرنامج:', 'In-App Execution Steps:')} ${T(`اختر ${nE} قطباً ← اضبط a = ${sp} ← اختر ${arrNm} ← فحص الأقطاب ⚡ ← تشغيل المسح ▶ ← مراجعة الاستوديو والمنحنيات ← حفظ وتصدير حزمة ZIP.`, `Select ${nE} electrodes → set a = ${sp} → pick ${arrNm} → Check electrodes ⚡ → Run survey ▶ → verify Studio & Curves → Save & export ZIP bundle.`)}`);
  });

  sections.push(`\n@@PAGEBREAK@@\n## ${T('الملحق هـ: الاختيار الذاتي لطريقة المسح حسب نوع العمل', 'Appendix E: Automatic Survey Method Selection by Work Type')}\n${T(
    'عند اختيار أي نوع عمل من الـ 22 نوعاً، يضبط البرنامج ذاتياً: العمق المبدئي، والمصفوفة العلمية الأنسب، وطريقة المسح الموصى بها، مع إمكانية تغيير الطريقة يدوياً في أي وقت من قائمة «طريقة المسح»:',
    'When you choose any of the 22 work types, the program automatically selects the initial depth, recommended scientific array, and recommended survey method (while allowing manual override from the Survey Method selector at any time):'
  )}
| ${T('نوع العمل', 'Work Type')} | ${T('طريقة المسح المختارة ذاتياً', 'Auto-Selected Survey Method')} | ${T('السبب العلمي والهندسي', 'Scientific & Engineering Rationale')}
| ${T('مقاومية التربة للتأريض', 'Soil Earthing Resistivity')} | **${T('مقاومية التربة للتأريض (4 أوتاد)', 'Soil Earthing (4-Pin Wenner)')}** | ${T('قياس مباشر لـ 4 أوتاد متساوية لتصميم شبكة التأريض.', 'Direct 4-pin equal-spacing measurement for earthing grid design.')}
| ${T('مياه جوفية / مياه حرارية / تداخل البحر', 'Groundwater / Thermal / Seawater')} | **${T('السبر الرأسي VES', 'Vertical Electrical Sounding (VES)')}** | ${T('تتبع تغير المقاومة رأسياً مع العمق لتحديد الطبقات الحاملة للمياه.', 'Tracks vertical resistivity change with depth to delineate aquifers.')}
| ${T('تسرب السدود / حقن التربة / انزلاق المنحدرات', 'Dam Seepage / Grouting / Landslides')} | **${T('المسح المتكرر Time-lapse', 'Time-lapse Repeat Survey')}** | ${T('مقارنة نفس الخط عبر الزمن لرصد تغير الرطوبة أو الحقن.', 'Compares the same line over time to track seepage or grout spread.')}
| ${T('الطرق والسكك / المواسير والأنفاق / التآكل', 'Roads / Utility Pipes / Corrosion')} | **${T('القطاع الأفقي Profiling', 'Horizontal Profiling')}** | ${T('عمق ثابت وحركة أفقية سريعة لرصد العروق والمواسير بطول المسار.', 'Fixed depth along the profile for fast lateral target detection.')}
| ${T('التعدين والذهب / الفراغات / الأساسات / الآثار', 'Mining & Gold / Voids / Bedrock / Archaeology')} | **${T('خط ثنائي الأبعاد 2D (أو مربع 3D)', '2D Line (or 3D Square Grid)')}** | ${T('تصوير مقطعي للأعماق والأجسام الشاذة، ولا يثبت وجود الذهب: يلزم عينات أو حفر (ويمكن التبديل لـ IP/SP عند توفر الدائرة).', '2D/3D imaging of depths and anomalies; it does not prove gold, which needs samples or drilling (switchable to IP/SP when special hardware is connected).')}`);

  sections.push(T(`
@@PAGEBREAK@@
## الملحق و: شاشة «الأرض الواقعية» وصفحة المنحدر
### الأرض الواقعية
زر الخريطة أعلى الشاشة ينتقل بين ثلاث شاشات: الخريطة، الشاشة السوداء، الأرض الواقعية. السهم الصغير عليه يفتح القائمة.
| ماذا تريد | ماذا تفعل
| لف المجسم أو تقريبه | اسحب، واستخدم العجلة. ضغطتان متتاليتان ترجعان الوضع الأول
| مقطع أو مجسم | الزر الأول في الشريط
| اختيار نقطة | اضغط عليها. تظهر في كل الرسومات الأخرى
| تحديد جزء من الخط | اختر نقطة ثم «بداية»، واختر أخرى ثم «نهاية». العلامة تُسحب بالماوس
| رؤية الأجسام داخل التربة | إعدادات الأرض، ثم «تربة شفافة تظهر الأجسام»
| ألوان المقاومة على الصورة | إعدادات الأرض، ثم «ألوان المقاومة على الصورة»
| فتح المجسم | «قطع عند الخط» أو «ركن مفتوح»
! نوع التربة ومادة الجسم اختيار لشكل الصورة. المقاومة وحدها لا تثبت مادة. مع خط واحد، عرض المجسم مرسوم ولم يُقَس.
### صفحة «المنحدرات والارتفاعات»
1. الإعدادات، ثم «المنحدرات والارتفاعات»، واختر اتجاه الخط.
2. اختر شكل السطح، أو خذه من الخريطة، أو اسحب الأقطاب في الرسم لأعلى ولأسفل.
3. اقرأ النتيجة، وقارن المصفوفات إن شئت.
4. في الموقع استخدم «رص الأقطاب خطوة بخطوة»، أو نزّل جدول الأوتاد.
النقاط الزرقاء في الأرض قراءات أقل من الحقيقة، والحمراء أعلى. البرنامج يصححها إذا كان التصحيح مفعّلًا. القوانين والأمثلة في دليل العمل الحقلي، الفصل 7.`,
`
@@PAGEBREAK@@
## Appendix F: The «Realistic ground» screen and the slope page
### Realistic ground
The map button at the top steps through three screens: map, black screen, realistic ground. Its small arrow opens the list.
| What you want | What to do
| Turn or zoom the block | Drag, and use the wheel. Two quick clicks bring back the first view
| Section or block | The first button of the bar
| Choose a point | Press it. It shows on all the other drawings
| Mark a part of the line | Choose a point, then Start; choose another, then End. A mark can be dragged
| See the bodies inside the soil | Ground settings, then «Transparent soil, bodies visible»
| Resistivity colours on the picture | Ground settings, then «Resistivity colours on the picture»
| Open the block | «Cut at the line» or «Open corner»
! The type of soil and the material of a body are a choice for the look of the picture. Resistivity alone proves no material. With one line, the width of the block is drawn, not measured.
### The page «Slopes and heights»
1. Settings, then «Slopes and heights», and choose the direction of the line.
2. Choose the shape of the surface, take it from the map, or pull the electrodes up and down in the drawing.
3. Read the result, and compare the arrays if you wish.
4. At the site use «Laying the electrodes step by step», or download the table of stakes.
Blue points in the ground are readings lower than the truth, red ones higher. The program corrects them when the correction is on. Laws and examples are in the field manual, chapter 7.`));

  return sections.join('\n\n');
};
