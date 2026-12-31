// ================= ERT OS 4000 — ILLUSTRATED ENCYCLOPEDIA & SCIENTIFIC VECTOR DIAGRAMS =================
// Print-ready vector SVG plate engine for the University Library (dark screen & A4 PDF print).
// Exposes window.ERT_BOOK_DIAGRAMS with:
//   - uiPlate(id, lang)   : 7 annotated UI & architecture plates (header, actionbar, mapoff, agfloat, tomo, maps, safety)
//   - arrayPlate(key, lang): 10 physics diagrams (full_matrix, wenner, wenner_beta, wenner_gamma, schlumberger, dipole, pole_dipole, pole_pole, gradient, square)
// Scientific references: Edwards (1977), Loke (2004/2022), Habberjam & Watkins (1967).
// Safety alignment: 24 V battery / up to 120 V draft output cap, NO 1200 V commands, persistent FAULT_LATCHED with 3-step manual clear + PIN.
(function(){
  'use strict';

  const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const normLang = l => {
    const raw = (l || (typeof document !== 'undefined' ? document.documentElement.lang : '') || 'ar').toLowerCase();
    return raw.startsWith('ar') ? 'ar' : 'en';
  };
  const pick = (pair, lang) => Array.isArray(pair) ? pair[lang === 'ar' ? 0 : 1] : String(pair ?? '');
  const oneLine = s => String(s).replace(/\s*\n\s*/g, ' ').replace(/>\s+</g, '><').trim();
  const FONT = 'Segoe UI,Cairo,Tahoma,sans-serif';
  const MONO = 'Consolas,ui-monospace,monospace';

  // Common SVG definitions: gradients, arrowheads, subtle grid pattern
  const DEFS = `<defs>
    <linearGradient id="ertBg" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#0b1528"/><stop offset="100%" stop-color="#060c18"/></linearGradient>
    <linearGradient id="ertEarth" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#1e293b"/><stop offset="35%" stop-color="#172033"/><stop offset="100%" stop-color="#0b1120"/></linearGradient>
    <linearGradient id="ertHdr" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#0f2544"/><stop offset="50%" stop-color="#132e54"/><stop offset="100%" stop-color="#0f2544"/></linearGradient>
    <linearGradient id="ertGold" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#f59e0b"/><stop offset="100%" stop-color="#fde047"/></linearGradient>
    <linearGradient id="ertTomo" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#1d4ed8"/><stop offset="22%" stop-color="#06b6d4"/><stop offset="48%" stop-color="#22c55e"/><stop offset="72%" stop-color="#facc15"/><stop offset="100%" stop-color="#dc2626"/></linearGradient>
    <marker id="ertArrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="#f87171"/></marker>
    <marker id="ertArrG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="#facc15"/></marker>
    <marker id="ertArrC" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="#38bdf8"/></marker>
    <marker id="ertArrM" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0,1 L10,5 L0,9 z" fill="#4ade80"/></marker>
    <pattern id="ertGrid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0 L0 0 0 24" fill="none" stroke="rgba(148,163,184,0.08)" stroke-width="0.8"/></pattern>
  </defs>`;

  // Numbered callout badge (① ② ③ ...)
  const badge = (cx, cy, n, color = '#facc15', textCol = '#060c18') =>
    `<g><circle cx="${cx}" cy="${cy}" r="10" fill="${color}" stroke="#060c18" stroke-width="1.6"/><text x="${cx}" y="${cy + 3.6}" text-anchor="middle" font-size="10.5" font-weight="900" fill="${textCol}" font-family="${FONT}">${n}</text></g>`;

  // Rounded box helper
  const rbox = (x, y, w, h, fill, stroke, r = 6, sw = 1.2) =>
    `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;

  // Legend grid rendered inside bottom of SVG (2 or 3 columns)
  function svgLegend(items, x, y, width, cols, lang){
    const ar = lang === 'ar';
    const gap = 10;
    const colW = (width - gap * (cols - 1)) / cols;
    const rowH = 19;
    let out = '';
    items.forEach((it, idx) => {
      const col = idx % cols;
      const row = Math.floor(idx / cols);
      const bx = ar ? (x + width - (col + 1) * colW - col * gap) : (x + col * (colW + gap));
      const by = y + row * rowH;
      const bcx = ar ? bx + colW - 9 : bx + 9;
      const tx = ar ? bx + colW - 22 : bx + 22;
      const anchor = ar ? 'end' : 'start';
      const label = esc(pick(it.t, lang));
      out += `<g><circle cx="${bcx}" cy="${by + 6}" r="7.5" fill="${it.c || '#facc15'}"/><text x="${bcx}" y="${by + 9.2}" text-anchor="middle" font-size="8.5" font-weight="900" fill="#060c18" font-family="${FONT}">${it.n}</text><text x="${tx}" y="${by + 9.5}" text-anchor="${anchor}" direction="${ar ? 'rtl' : 'ltr'}" font-size="9.5" font-weight="700" fill="#dbeafe" font-family="${FONT}">${label}</text></g>`;
    });
    return out;
  }

  // Wrap SVG in figure for both screen and A4 PDF print
  function wrapPlate(kind, key, lang, titlePair, capPair, viewBox, innerSvg, maxW = 860){
    const ar = lang === 'ar';
    const title = esc(pick(titlePair, lang));
    const cap = esc(pick(capPair, lang));
    const svg = `<svg class="lib-svg ert-plate-svg" data-raw="1" viewBox="${viewBox}" width="100%" style="max-width:${maxW}px;height:auto;display:block;margin:0 auto;border-radius:9px;border:1px solid rgba(56,189,248,.38);background:#060c18;-webkit-print-color-adjust:exact;print-color-adjust:exact" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${title}">${DEFS}${innerSvg}</svg>`;
    return oneLine(`<figure class="ert-plate ert-plate-${kind}" data-raw="1" data-plate="${kind}:${key}" dir="${ar ? 'rtl' : 'ltr'}" style="margin:12px auto;padding:10px 10px 8px;border-radius:11px;background:linear-gradient(180deg,#081224,#050a14);border:1px solid rgba(251,191,36,.32);break-inside:avoid;page-break-inside:avoid;-webkit-print-color-adjust:exact;print-color-adjust:exact"><div style="font-size:12px;font-weight:900;color:#fde047;margin-bottom:6px;display:flex;justify-content:space-between;align-items:center;gap:8px"><span>${title}</span><span style="font-size:10px;color:#7dd3fc;font-family:${MONO}" dir="ltr">ERT OS 4000</span></div>${svg}<figcaption style="font-size:11px;color:#cbd5e1;margin-top:6px;line-height:1.5;text-align:center">${cap}</figcaption></figure>`);
  }

  // ==================== 7 ANNOTATED UI & ARCHITECTURE PLATES ====================
  const UI_PLATES = {
    header(lang){
      const ar = lang === 'ar';
      const title = ['الشكل 4.1 — تشريح الشريط العلوي للقيادة (#topHdr)', 'Plate 4.1 — Top Command Header Bar Anatomy (#topHdr)'];
      const cap = ['مخطط مرجعي كامل لجميع أزرار ومؤشرات الشريط العلوي مع أرقام النداء (①–⑫) دون تداخل عند مقاس 1280×720 وحتى 4K.', 'Complete annotated layout of every top header indicator and command button (①–⑫), compact-safe from 1280×720 to 4K.'];
      const body = `
        <rect x="0" y="0" width="880" height="258" rx="8" fill="url(#ertBg)"/>
        <rect x="0" y="0" width="880" height="258" rx="8" fill="url(#ertGrid)"/>
        <!-- Simulated Top Header Bar -->
        ${rbox(18, 42, 844, 58, 'url(#ertHdr)', 'rgba(56,189,248,0.55)', 10, 1.5)}
        <!-- 1: Close button -->
        ${rbox(28, 54, 30, 34, '#7f1d1d', '#ef4444', 7)}
        <text x="43" y="75" text-anchor="middle" font-size="14" font-weight="900" fill="#fecaca" font-family="${FONT}">✕</text>
        <!-- 2: Power / Windows -->
        ${rbox(63, 54, 30, 34, '#1e293b', '#64748b', 7)}
        <text x="78" y="75" text-anchor="middle" font-size="14" font-weight="900" fill="#e2e8f0" font-family="${FONT}">⏻</text>
        <!-- 3: Clock / TZ -->
        ${rbox(99, 52, 74, 38, '#0b1930', '#334155', 7)}
        <text x="136" y="69" text-anchor="middle" font-size="11" font-weight="900" fill="#fde047" font-family="${MONO}" direction="ltr">14:32:08</text>
        <text x="136" y="83" text-anchor="middle" font-size="8" font-weight="700" fill="#94a3b8" font-family="${MONO}" direction="ltr">UTC+2 · EET</text>
        <!-- 4: MCU TX/RX LEDs -->
        ${rbox(179, 52, 76, 38, '#0b1930', '#475569', 7)}
        <circle cx="195" cy="65" r="4" fill="#22c55e"/><text x="205" y="68" font-size="8.5" font-weight="800" fill="#86efac" font-family="${MONO}">TX</text>
        <circle cx="228" cy="65" r="4" fill="#38bdf8"/><text x="237" y="68" font-size="8.5" font-weight="800" fill="#7dd3fc" font-family="${MONO}">RX</text>
        <text x="217" y="83" text-anchor="middle" font-size="7.5" font-weight="700" fill="#cbd5e1" font-family="${MONO}">MCU READ_ONLY</text>
        <!-- 5: Battery -->
        ${rbox(261, 54, 62, 34, '#0b1930', '#22c55e', 7)}
        <rect x="270" y="65" width="24" height="12" rx="2" fill="none" stroke="#86efac" stroke-width="1.3"/>
        <rect x="272" y="67" width="16" height="8" rx="1" fill="#22c55e"/>
        <rect x="294" y="68" width="2.5" height="6" rx="1" fill="#86efac"/>
        <text x="311" y="74.5" text-anchor="middle" font-size="9" font-weight="900" fill="#86efac" font-family="${MONO}">24V</text>
        <!-- 6: GPS Button -->
        ${rbox(329, 54, 66, 34, '#14532d', '#4ade80', 7)}
        <text x="362" y="69" text-anchor="middle" font-size="9.5" font-weight="900" fill="#dcfce7" font-family="${FONT}">GPS ✓</text>
        <text x="362" y="81" text-anchor="middle" font-size="7.5" font-weight="700" fill="#86efac" font-family="${MONO}">±1.8m</text>
        <!-- 7: Living Logo Center -->
        ${rbox(403, 48, 174, 46, '#081529', '#facc15', 9, 1.4)}
        <circle cx="426" cy="71" r="14" fill="#0c2444" stroke="#38bdf8" stroke-width="1.2"/>
        <circle cx="426" cy="71" r="6" fill="url(#ertGold)"/>
        <circle cx="436" cy="64" r="2.6" fill="#38bdf8"/>
        <text x="506" y="67" text-anchor="middle" font-size="10.5" font-weight="900" fill="#fde047" font-family="${FONT}" direction="ltr">NORTH NAVIGER P</text>
        <text x="506" y="82" text-anchor="middle" font-size="9" font-weight="800" fill="#7dd3fc" font-family="${MONO}" direction="ltr">ERT PRO AI 4000</text>
        <!-- 8: Search -->
        ${rbox(585, 54, 48, 34, '#1e293b', '#64748b', 7)}
        <text x="609" y="75" text-anchor="middle" font-size="13" font-weight="900" fill="#e2e8f0" font-family="${FONT}">🔍</text>
        <!-- 9: AI Assistant -->
        ${rbox(639, 54, 52, 34, '#3b0764', '#c084fc', 7)}
        <text x="665" y="74" text-anchor="middle" font-size="9.5" font-weight="900" fill="#f3e8ff" font-family="${FONT}">AI 🎙</text>
        <!-- 10: Manual / Library -->
        ${rbox(697, 54, 48, 34, '#0c4a6e', '#38bdf8', 7)}
        <text x="721" y="75" text-anchor="middle" font-size="13" font-weight="900" fill="#bae6fd" font-family="${FONT}">📚</text>
        <!-- 11: Language -->
        ${rbox(751, 54, 52, 34, '#1e293b', '#fbbf24', 7)}
        <text x="777" y="74" text-anchor="middle" font-size="9.5" font-weight="900" fill="#fde047" font-family="${MONO}">AR/EN</text>
        <!-- 12: Map Toggle -->
        ${rbox(809, 54, 44, 34, '#064e3b', '#34d399', 7)}
        <text x="831" y="74" text-anchor="middle" font-size="12" font-weight="900" fill="#a7f3d0" font-family="${FONT}">🗺</text>
        <!-- Callout leaders above -->
        ${badge(43, 24, 1, '#ef4444', '#fff')}
        ${badge(78, 24, 2, '#94a3b8')}
        ${badge(136, 24, 3, '#fde047')}
        ${badge(217, 24, 4, '#4ade80')}
        ${badge(292, 24, 5, '#22c55e')}
        ${badge(362, 24, 6, '#34d399')}
        ${badge(490, 24, 7, '#facc15')}
        ${badge(609, 24, 8, '#cbd5e1')}
        ${badge(665, 24, 9, '#c084fc')}
        ${badge(721, 24, 10, '#38bdf8')}
        ${badge(777, 24, 11, '#fbbf24')}
        ${badge(831, 24, 12, '#34d399')}
        <!-- Subtle vertical ticks -->
        <g stroke="rgba(250,204,21,0.55)" stroke-width="1" stroke-dasharray="2,2">
          <line x1="43" y1="34" x2="43" y2="54"/><line x1="78" y1="34" x2="78" y2="54"/><line x1="136" y1="34" x2="136" y2="52"/>
          <line x1="217" y1="34" x2="217" y2="52"/><line x1="292" y1="34" x2="292" y2="54"/><line x1="362" y1="34" x2="362" y2="54"/>
          <line x1="490" y1="34" x2="490" y2="48"/><line x1="609" y1="34" x2="609" y2="54"/><line x1="665" y1="34" x2="665" y2="54"/>
          <line x1="721" y1="34" x2="721" y2="54"/><line x1="777" y1="34" x2="777" y2="54"/><line x1="831" y1="34" x2="831" y2="54"/>
        </g>
        <!-- Legend Panel -->
        ${rbox(18, 118, 844, 124, 'rgba(15,23,42,0.88)', 'rgba(148,163,184,0.32)', 8)}
        ${svgLegend([
          { n:1, c:'#ef4444', t:['إغلاق آمن وحفظ الجلسة (✕)', 'Safe close & autosave (✕)'] },
          { n:2, c:'#94a3b8', t:['إيقاف/إعادة تشغيل النظام (⏻)', 'System power / restart (⏻)'] },
          { n:3, c:'#fde047', t:['الساعة والمنطقة الزمنية (قابلة للنقر)', 'Live clock & TZ settings'] },
          { n:4, c:'#4ade80', t:['مؤشرات MCU TX/RX (قراءة فقط)', 'MCU TX/RX LEDs (READ_ONLY)'] },
          { n:5, c:'#22c55e', t:['مؤشر بطارية العتاد (24V مسودة)', 'Battery monitor (24V draft)'] },
          { n:6, c:'#34d399', t:['زر GPS الحي (±دقة / أونلاين/أوفلاين)', 'Live GPS button (±acc / offline)'] },
          { n:7, c:'#facc15', t:['الشعار الحي NORTH NAVIGER P (E4)', 'Living E4 logo & product ID'] },
          { n:8, c:'#cbd5e1', t:['بحث فوري داخل البرنامج', 'Quick global search'] },
          { n:9, c:'#c084fc', t:['المتحدث الذكي AI واستوديو الصوت', 'AI Voice assistant & studio'] },
          { n:10, c:'#38bdf8', t:['المكتبة الهندسية الكاملة والكتالوجات', 'Engineering library & manuals'] },
          { n:11, c:'#fbbf24', t:['اختيار اللغة (22 لغة / RTL-LTR)', 'Language picker (22 langs)'] },
          { n:12, c:'#34d399', t:['تشغيل/إغلاق الخريطة (MAP_OFF)', 'Map On / Black Screen toggle'] }
        ], 30, 134, 820, 3, lang)}
        <text x="440" y="232" text-anchor="middle" font-size="9" font-weight="700" fill="#94a3b8" font-family="${FONT}">${esc(pick(['ملاحظة: الأسماء التجارية (NORTH NAVIGER P, ERT PRO AI 4000) تبقى بالإنجليزية في جميع اللغات.', 'Note: Brand identifiers (NORTH NAVIGER P, ERT PRO AI 4000) remain in English across all locales.'], lang))}</text>
      `;
      return wrapPlate('ui', 'header', lang, title, cap, '0 0 880 258', body);
    },

    actionbar(lang){
      const title = ['الشكل 10.1 — شريط التشغيل الميداني السريع (#fieldActionBar)', 'Plate 10.1 — Field Run Action Bar (#fieldActionBar)'];
      const cap = ['تسلسل أزرار التشغيل الميداني من فحص التلامس وحتى بدء المسح، الإيقاف المؤقت، مؤقت الجلسة، الإحصاءات الحية، والحفظ السريع.', 'Operational workflow across #fieldActionBar: contact test, auto-fix, run, 3D grid, start/end pick, pause, reset, timer, stats, and quick save.'];
      const body = `
        <rect x="0" y="0" width="880" height="248" rx="8" fill="url(#ertBg)"/>
        <rect x="0" y="0" width="880" height="248" rx="8" fill="url(#ertGrid)"/>
        <!-- Action Bar container -->
        ${rbox(18, 44, 844, 56, '#0d1d36', '#f59e0b', 10, 1.4)}
        <!-- 1: Test Contacts -->
        ${rbox(28, 55, 86, 34, '#1e3a5f', '#38bdf8', 7)}
        <text x="71" y="75.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#e0f2fe" font-family="${FONT}">${esc(pick(['فحص التلامس', 'Test RC'], lang))}</text>
        <!-- 2: Fix -->
        ${rbox(120, 55, 62, 34, '#422006', '#facc15', 7)}
        <text x="151" y="75.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#fef08a" font-family="${FONT}">${esc(pick(['إصلاح', 'Fix'], lang))}</text>
        <!-- 3: Run -->
        ${rbox(188, 54, 82, 36, '#14532d', '#4ade80', 7, 1.6)}
        <text x="229" y="76" text-anchor="middle" font-size="10.5" font-weight="900" fill="#dcfce7" font-family="${FONT}">${esc(pick(['▶ تشغيل', '▶ Run'], lang))}</text>
        <!-- 4: 3D Grid toggle -->
        ${rbox(276, 55, 76, 34, '#1e1b4b', '#818cf8', 7)}
        <text x="314" y="75.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#e0e7ff" font-family="${FONT}">${esc(pick(['مربع 3D', '3D Grid'], lang))}</text>
        <!-- 5: Start/End pick -->
        ${rbox(358, 55, 92, 34, '#0f2f4a', '#22d3ee', 7)}
        <text x="404" y="75.5" text-anchor="middle" font-size="9.2" font-weight="800" fill="#cffafe" font-family="${FONT}">${esc(pick(['بداية / نهاية', 'Start / End'], lang))}</text>
        <!-- 6: Pause -->
        ${rbox(456, 55, 66, 34, '#713f12', '#fbbf24', 7)}
        <text x="489" y="75.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#fef3c7" font-family="${FONT}">${esc(pick(['⏸ إيقاف', '⏸ Pause'], lang))}</text>
        <!-- 7: Reset -->
        ${rbox(528, 55, 66, 34, '#7f1d1d', '#f87171', 7)}
        <text x="561" y="75.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#fecaca" font-family="${FONT}">${esc(pick(['↺ تصفير', '↺ Reset'], lang))}</text>
        <!-- 8: Timer badge -->
        ${rbox(602, 54, 86, 36, '#050b16', '#38bdf8', 7)}
        <text x="645" y="69" text-anchor="middle" font-size="7.5" font-weight="700" fill="#7dd3fc" font-family="${MONO}">#scanTimerBadge</text>
        <text x="645" y="83" text-anchor="middle" font-size="11" font-weight="900" fill="#fde047" font-family="${MONO}">00:04:18</text>
        <!-- 9: Section stats -->
        ${rbox(694, 54, 92, 36, '#050b16', '#34d399', 7)}
        <text x="740" y="69" text-anchor="middle" font-size="7.5" font-weight="700" fill="#6ee7b7" font-family="${MONO}">#secStats</text>
        <text x="740" y="83" text-anchor="middle" font-size="9.5" font-weight="900" fill="#e2e8f0" font-family="${MONO}">24 EL · 148 rd</text>
        <!-- 10: Quick Save -->
        ${rbox(792, 55, 60, 34, '#065f46', '#34d399', 7)}
        <text x="822" y="75.5" text-anchor="middle" font-size="9.2" font-weight="900" fill="#d1fae5" font-family="${FONT}">${esc(pick(['💾 حفظ', '💾 Save'], lang))}</text>
        <!-- Callout badges -->
        ${badge(71, 24, 1, '#38bdf8')}
        ${badge(151, 24, 2, '#facc15')}
        ${badge(229, 24, 3, '#4ade80')}
        ${badge(314, 24, 4, '#818cf8')}
        ${badge(404, 24, 5, '#22d3ee')}
        ${badge(489, 24, 6, '#fbbf24')}
        ${badge(561, 24, 7, '#f87171')}
        ${badge(645, 24, 8, '#38bdf8')}
        ${badge(740, 24, 9, '#34d399')}
        ${badge(822, 24, 10, '#10b981')}
        <!-- Flow arrows under bar -->
        <line x1="71" y1="108" x2="225" y2="108" stroke="#4ade80" stroke-width="1.6" marker-end="url(#ertArrM)"/>
        <text x="148" y="121" text-anchor="middle" font-size="8.5" font-weight="700" fill="#86efac" font-family="${FONT}">${esc(pick(['تسلسل الفحص ثم البدء', 'Pre-check → Start'], lang))}</text>
        <line x1="604" y1="108" x2="784" y2="108" stroke="#38bdf8" stroke-width="1.5" stroke-dasharray="4,3"/>
        <text x="694" y="121" text-anchor="middle" font-size="8.5" font-weight="700" fill="#7dd3fc" font-family="${FONT}">${esc(pick(['مراقبة الزمن والإحصاءات الحية', 'Live timing & reading telemetry'], lang))}</text>
        <!-- Legend -->
        ${rbox(18, 132, 844, 100, 'rgba(15,23,42,0.88)', 'rgba(148,163,184,0.32)', 8)}
        ${svgLegend([
          { n:1, c:'#38bdf8', t:['فحص مقاومة التلامس (RC)', 'Test electrode contact resistance'] },
          { n:2, c:'#facc15', t:['معالجة الأقطاب عالية المقاومة', 'Auto-fix / guide poor stakes'] },
          { n:3, c:'#4ade80', t:['بدء المسح (محاكاة نموذج أرضي)', 'Start simulated survey scan'] },
          { n:4, c:'#818cf8', t:['تبديل وضع مسح المربع 3D', 'Toggle 3D parallel-grid mode'] },
          { n:5, c:'#22d3ee', t:['تحديد نقطتي البداية والنهاية', 'Pick line Start / End on map'] },
          { n:6, c:'#fbbf24', t:['إيقاف مؤقت مع حفظ الموضع', 'Pause scan preserving index'] },
          { n:7, c:'#f87171', t:['تصفير الخط (يحمي العمل غير المحفوظ)', 'Reset with unsaved-work guard'] },
          { n:8, c:'#38bdf8', t:['#scanTimerBadge — عداد زمن الجلسة', '#scanTimerBadge — elapsed timer'] },
          { n:9, c:'#34d399', t:['#secStats — عدد الأقطاب والقراءات', '#secStats — live electrode/reading counts'] },
          { n:10, c:'#10b981', t:['حفظ سريع للأرشيف المحلي', 'Quick save to local archive'] }
        ], 30, 146, 820, 2, lang)}
      `;
      return wrapPlate('ui', 'actionbar', lang, title, cap, '0 0 880 248', body);
    },

    mapoff(lang){
      const title = ['الشكل 7.1 — الشاشة السوداء الميدانية المقسمة (#mapOff)', 'Plate 7.1 — Black Screen Split View (#mapOff)'];
      const cap = ['تخطيط الألواح الأربعة القابلة لتغيير الحجم بالسحب (الأقطاب، المنحنيات، القراءات، المخطط) مع نافذة دليل المصفوفة العائمة #agFloat.', 'Four resizable field panes (Electrodes, Curves, Readings, Plan) with horizontal/vertical splitters and floating #agFloat overlay.'];
      const body = `
        <rect x="0" y="0" width="880" height="360" rx="8" fill="#030711"/>
        <!-- Outer window -->
        ${rbox(16, 16, 848, 224, '#050b16', '#334155', 8, 1.5)}
        <!-- Top-left: Electrodes -->
        ${rbox(24, 24, 408, 98, '#0b162a', '#38bdf8', 6, 1.2)}
        <text x="38" y="42" font-size="10" font-weight="900" fill="#7dd3fc" font-family="${FONT}">${esc(pick(['لوحة الأقطاب (Electrodes)', 'Electrodes Pane'], lang))}</text>
        <line x1="40" y1="74" x2="412" y2="74" stroke="#64748b" stroke-width="2"/>
        ${[0,1,2,3,4,5,6,7].map(i => `<circle cx="${52 + i*50}" cy="74" r="7" fill="${i===2||i===5?'#ef4444':i===3||i===4?'#38bdf8':'#334155'}" stroke="#e2e8f0" stroke-width="1"/><text x="${52 + i*50}" y="92" text-anchor="middle" font-size="8" fill="#cbd5e1" font-family="${MONO}">E${i+1}</text>`).join('')}
        ${badge(410, 40, 1, '#38bdf8')}
        <!-- Top-right: Curves -->
        ${rbox(448, 24, 408, 98, '#0b162a', '#4ade80', 6, 1.2)}
        <text x="462" y="42" font-size="10" font-weight="900" fill="#86efac" font-family="${FONT}">${esc(pick(['المنحنيات العلمية (Curves)', 'Scientific Curves Pane'], lang))}</text>
        <polyline points="468,104 510,92 555,74 600,82 650,58 705,68 765,50 830,62" fill="none" stroke="#4ade80" stroke-width="2"/>
        <polyline points="468,96 520,86 580,94 640,66 710,78 780,62 830,72" fill="none" stroke="#facc15" stroke-width="1.6" stroke-dasharray="4,3"/>
        ${badge(834, 40, 2, '#4ade80')}
        <!-- Bottom-left: Readings table -->
        ${rbox(24, 134, 408, 98, '#0b162a', '#facc15', 6, 1.2)}
        <text x="38" y="152" font-size="10" font-weight="900" fill="#fde047" font-family="${FONT}">${esc(pick(['جدول القراءات الحية (Readings)', 'Live Readings Table'], lang))}</text>
        <g font-family="${MONO}" font-size="8.5" fill="#cbd5e1">
          <rect x="34" y="160" width="388" height="16" fill="#1e293b"/>
          <text x="42" y="171" fill="#fde047">#   A-B   M-N    K(m)    ρa(Ω·m)   QC</text>
          <text x="42" y="188">01  1-4   2-3    18.85   142.4     OK</text>
          <text x="42" y="203">02  2-5   3-4    18.85   138.9     OK</text>
          <text x="42" y="218">03  3-6   4-5    18.85   289.2     ★</text>
        </g>
        ${badge(410, 150, 3, '#facc15')}
        <!-- Bottom-right: Plan view -->
        ${rbox(448, 134, 408, 98, '#0b162a', '#c084fc', 6, 1.2)}
        <text x="462" y="152" font-size="10" font-weight="900" fill="#e9d5ff" font-family="${FONT}">${esc(pick(['مخطط الموقع 2D (Plan)', 'Survey Plan Pane'], lang))}</text>
        <rect x="470" y="162" width="364" height="58" rx="4" fill="#081224" stroke="#475569" stroke-width="0.9"/>
        <rect x="612" y="178" width="54" height="26" rx="4" fill="rgba(250,204,21,0.22)" stroke="#facc15" stroke-dasharray="3,2"/>
        <line x1="490" y1="191" x2="814" y2="191" stroke="#38bdf8" stroke-width="1.5"/>
        ${badge(834, 150, 4, '#c084fc')}
        <!-- Vertical & Horizontal splitters -->
        <rect x="436" y="24" width="8" height="208" rx="3" fill="#f59e0b" opacity="0.85"/>
        <rect x="24" y="124" width="832" height="8" rx="3" fill="#f59e0b" opacity="0.85"/>
        ${badge(440, 128, 5, '#f59e0b')}
        <!-- Floating Array Guide overlay -->
        ${rbox(316, 102, 198, 72, 'rgba(7,16,33,0.96)', '#22d3ee', 8, 1.8)}
        <rect x="316" y="102" width="198" height="20" rx="7" fill="#0e7490"/>
        <text x="326" y="115.5" font-size="8.5" font-weight="900" fill="#ecfeff" font-family="${FONT}">#agFloat · Wenner-Alpha</text>
        <text x="504" y="115.5" text-anchor="end" font-size="9" font-weight="900" fill="#ecfeff" font-family="${MONO}">− + ▾ ⤢</text>
        <line x1="334" y1="146" x2="496" y2="146" stroke="#64748b" stroke-width="1.5"/>
        <circle cx="352" cy="146" r="5.5" fill="#ef4444"/><circle cx="396" cy="146" r="5.5" fill="#38bdf8"/><circle cx="436" cy="146" r="5.5" fill="#38bdf8"/><circle cx="478" cy="146" r="5.5" fill="#ef4444"/>
        <text x="415" y="164" text-anchor="middle" font-size="8" font-weight="700" fill="#fde047" font-family="${MONO}">K = 2πna · z_e ≈ 0.173L</text>
        ${badge(316, 102, 6, '#22d3ee')}
        <!-- Legend -->
        ${rbox(16, 254, 848, 92, 'rgba(15,23,42,0.88)', 'rgba(148,163,184,0.32)', 8)}
        ${svgLegend([
          { n:1, c:'#38bdf8', t:['لوحة الأقطاب (ترقيم وتوزيع ABMN)', 'Electrodes & active ABMN layout'] },
          { n:2, c:'#4ade80', t:['المنحنيات الحية (ρa / الجهد / المقاومة)', 'Live curves (ρa / V / R)'] },
          { n:3, c:'#facc15', t:['جدول القراءات الحية وحالة QC', 'Readings table & QC flags'] },
          { n:4, c:'#c084fc', t:['مخطط الخط أو المربع 3D', '2D survey line / 3D grid plan'] },
          { n:5, c:'#f59e0b', t:['فواصل السحب لتغيير عرض/ارتفاع الألواح', 'Draggable row/col splitters'] },
          { n:6, c:'#22d3ee', t:['دليل المصفوفة العائم #agFloat', 'Floating array guide (#agFloat)'] }
        ], 28, 274, 824, 2, lang)}
      `;
      return wrapPlate('ui', 'mapoff', lang, title, cap, '0 0 880 360', body);
    },

    agfloat(lang){
      const title = ['الشكل 7.2 — نافذة دليل المصفوفة العائمة (#agFloat)', 'Plate 7.2 — Floating Resizable Array Guide (#agFloat)'];
      const cap = ['تشريح أدوات التحكم في نافذة الدليل العائمة: شريط السحب، اسم المصفوفة، التكبير/التصغير، الطي، التوسيع الكامل، ومقبض تغيير الحجم بالزاوية.', 'Detailed controls of the floating #agFloat overlay: drag header, array name, zoom controls, collapse toggle, expand, and corner resize grip.'];
      const body = `
        <rect x="0" y="0" width="880" height="270" rx="8" fill="url(#ertBg)"/>
        <rect x="0" y="0" width="880" height="270" rx="8" fill="url(#ertGrid)"/>
        <!-- Floating Card -->
        ${rbox(190, 32, 500, 128, '#081427', '#22d3ee', 10, 2)}
        <!-- Header Bar -->
        <rect x="190" y="32" width="500" height="34" rx="9" fill="#0c4a6e"/>
        <text x="208" y="53" font-size="11.5" font-weight="900" fill="#bae6fd" font-family="${FONT}">⋮⋮  ${esc(pick(['دليل المصفوفة العائم', 'Floating Array Guide'], lang))}</text>
        ${rbox(384, 39, 134, 20, '#07243b', '#38bdf8', 5)}
        <text x="451" y="52.5" text-anchor="middle" font-size="10" font-weight="900" fill="#fde047" font-family="${MONO}">Dipole-Dipole</text>
        <!-- Header buttons -->
        ${rbox(534, 39, 28, 20, '#0f2942', '#7dd3fc', 4)}<text x="548" y="53" text-anchor="middle" font-size="12" font-weight="900" fill="#e0f2fe" font-family="${MONO}">−</text>
        ${rbox(567, 39, 28, 20, '#0f2942', '#7dd3fc', 4)}<text x="581" y="53" text-anchor="middle" font-size="12" font-weight="900" fill="#e0f2fe" font-family="${MONO}">+</text>
        ${rbox(600, 39, 28, 20, '#0f2942', '#facc15', 4)}<text x="614" y="53" text-anchor="middle" font-size="11" font-weight="900" fill="#fde047" font-family="${MONO}">▾</text>
        ${rbox(633, 39, 28, 20, '#0f2942', '#4ade80', 4)}<text x="647" y="53" text-anchor="middle" font-size="11" font-weight="900" fill="#86efac" font-family="${MONO}">⤢</text>
        <!-- Body diagram preview -->
        <line x1="226" y1="108" x2="654" y2="108" stroke="#64748b" stroke-width="2"/>
        <circle cx="268" cy="108" r="10" fill="#ef4444" stroke="#fff" stroke-width="1.4"/><text x="268" y="111.5" text-anchor="middle" font-size="10" font-weight="900" fill="#fff">B</text>
        <circle cx="338" cy="108" r="10" fill="#ef4444" stroke="#fff" stroke-width="1.4"/><text x="338" y="111.5" text-anchor="middle" font-size="10" font-weight="900" fill="#fff">A</text>
        <circle cx="538" cy="108" r="10" fill="#38bdf8" stroke="#fff" stroke-width="1.4"/><text x="538" y="111.5" text-anchor="middle" font-size="10" font-weight="900" fill="#060c18">M</text>
        <circle cx="608" cy="108" r="10" fill="#38bdf8" stroke="#fff" stroke-width="1.4"/><text x="608" y="111.5" text-anchor="middle" font-size="10" font-weight="900" fill="#060c18">N</text>
        <text x="303" y="92" text-anchor="middle" font-size="9" font-weight="800" fill="#fde047" font-family="${MONO}">a</text>
        <text x="438" y="92" text-anchor="middle" font-size="9" font-weight="800" fill="#fde047" font-family="${MONO}">n·a</text>
        <text x="573" y="92" text-anchor="middle" font-size="9" font-weight="800" fill="#fde047" font-family="${MONO}">a</text>
        <text x="440" y="142" text-anchor="middle" font-size="10" font-weight="800" fill="#7dd3fc" font-family="${MONO}">K = π·n(n+1)(n+2)·a  |  z_e ≈ 0.416·a (n=1)</text>
        <!-- Corner resize grip -->
        <path d="M674,154 L686,142 M679,154 L686,147 M684,154 L686,152" stroke="#facc15" stroke-width="2" stroke-linecap="round"/>
        <!-- Badges -->
        ${badge(208, 22, 1, '#38bdf8')}
        ${badge(451, 22, 2, '#fde047')}
        ${badge(565, 22, 3, '#7dd3fc')}
        ${badge(614, 22, 4, '#facc15')}
        ${badge(647, 22, 5, '#4ade80')}
        ${badge(702, 150, 6, '#facc15')}
        <!-- Legend -->
        ${rbox(18, 178, 844, 76, 'rgba(15,23,42,0.88)', 'rgba(148,163,184,0.32)', 8)}
        ${svgLegend([
          { n:1, c:'#38bdf8', t:['شريط السحب لنقل النافذة بحرية', 'Drag header to reposition anywhere'] },
          { n:2, c:'#fde047', t:['اسم المصفوفة النشطة ومعامل K', 'Active array name & K formula'] },
          { n:3, c:'#7dd3fc', t:['أزرار − / + لتكبير وتصغير الرسم', '− / + diagram zoom controls'] },
          { n:4, c:'#facc15', t:['زر ▾ / ▴ لطيّ وفتح النافذة', '▾ / ▴ collapse / expand toggle'] },
          { n:5, c:'#4ade80', t:['زر ⤢ للتوسيع إلى لوحة كاملة', '⤢ expand to full reference panel'] },
          { n:6, c:'#facc15', t:['مقبض الزاوية لتغيير الحجم بالسحب', 'Corner drag handle for resizing'] }
        ], 30, 194, 820, 3, lang)}
      `;
      return wrapPlate('ui', 'agfloat', lang, title, cap, '0 0 880 270', body);
    },

    tomo(lang){
      const title = ['الشكل 12.1 — استوديو التصوير الجيوفيزيائي 2D / 3D', 'Plate 12.1 — 2D / 3D Tomography & Inversion Studio'];
      const cap = ['تشريح شاشة المقطع المقطعي: المحور الأفقي X، محور العمق Z، خطوط الكونتور الشاذة، علامة العمق المستهدف، شريط المقاومية (Ω·m)، ومنزلقات الشرائح.', 'Annotated tomography viewport: X distance axis, Z depth axis, anomaly contours, target depth marker, resistivity colorbar (Ω·m), and slice sliders.'];
      const body = `
        <rect x="0" y="0" width="880" height="340" rx="8" fill="url(#ertBg)"/>
        <!-- Tomography Plot Area -->
        ${rbox(72, 28, 690, 178, '#0c192c', '#38bdf8', 6, 1.4)}
        <!-- Layered background gradient bands -->
        <rect x="74" y="30" width="686" height="44" fill="#1e3a5f" opacity="0.65"/>
        <rect x="74" y="74" width="686" height="58" fill="#065f46" opacity="0.45"/>
        <rect x="74" y="132" width="686" height="72" fill="#1e293b" opacity="0.72"/>
        <!-- Resistive Void / Anomaly Contours -->
        <ellipse cx="420" cy="122" rx="112" ry="44" fill="rgba(250,204,21,0.22)" stroke="#facc15" stroke-width="1.4" stroke-dasharray="4,3"/>
        <ellipse cx="420" cy="122" rx="74" ry="30" fill="rgba(249,115,22,0.34)" stroke="#fb923c" stroke-width="1.4"/>
        <ellipse cx="420" cy="122" rx="40" ry="18" fill="rgba(220,38,38,0.62)" stroke="#fef08a" stroke-width="1.6"/>
        <text x="420" y="125" text-anchor="middle" font-size="9.5" font-weight="900" fill="#fef9c3" font-family="${MONO}">1,450 Ω·m</text>
        <!-- Conductive Water Lens -->
        <ellipse cx="220" cy="166" rx="82" ry="20" fill="rgba(37,99,235,0.45)" stroke="#38bdf8" stroke-width="1.2"/>
        <text x="220" y="169" text-anchor="middle" font-size="8.5" font-weight="800" fill="#bae6fd" font-family="${MONO}">24 Ω·m</text>
        <!-- Electrodes along X surface -->
        ${[0,1,2,3,4,5,6,7,8,9,10].map(i => `<rect x="${92 + i*64}" y="22" width="6" height="10" rx="1" fill="#fde047"/>`).join('')}
        <!-- Target depth line -->
        <line x1="72" y1="122" x2="762" y2="122" stroke="#facc15" stroke-width="1.2" stroke-dasharray="6,4"/>
        <text x="756" y="116" text-anchor="end" font-size="8.5" font-weight="900" fill="#fde047" font-family="${MONO}">Target Z = 15.0 m</text>
        <!-- X axis ticks -->
        <g font-family="${MONO}" font-size="9" fill="#94a3b8" text-anchor="middle">
          <text x="95" y="18">0m</text><text x="223" y="18">10m</text><text x="351" y="18">20m</text>
          <text x="479" y="18">30m</text><text x="607" y="18">40m</text><text x="735" y="18">50m</text>
        </g>
        <!-- Z axis ticks -->
        <g font-family="${MONO}" font-size="9" fill="#94a3b8" text-anchor="end">
          <text x="64" y="36">0m</text><text x="64" y="79">7.5m</text><text x="64" y="125">15m</text><text x="64" y="168">22.5m</text><text x="64" y="206">30m</text>
        </g>
        <!-- Color scale bar -->
        <rect x="782" y="34" width="22" height="168" rx="4" fill="url(#ertTomo)" stroke="#cbd5e1" stroke-width="1" transform="rotate(180 793 118)"/>
        <g font-family="${MONO}" font-size="8.5" fill="#e2e8f0">
          <text x="812" y="42">2000</text><text x="812" y="84">400</text><text x="812" y="124">100</text><text x="812" y="164">25</text><text x="812" y="201">5 Ω·m</text>
        </g>
        <!-- Slicing sliders -->
        ${rbox(72, 214, 690, 34, '#0f172a', '#475569', 6)}
        <text x="86" y="234" font-size="9" font-weight="800" fill="#7dd3fc" font-family="${FONT}">${esc(pick(['شريحة X', 'X Slice'], lang))}</text>
        <line x1="146" y1="231" x2="296" y2="231" stroke="#334155" stroke-width="4" stroke-linecap="round"/><circle cx="232" cy="231" r="6" fill="#38bdf8"/>
        <text x="320" y="234" font-size="9" font-weight="800" fill="#fde047" font-family="${FONT}">${esc(pick(['عمق Z', 'Z Depth'], lang))}</text>
        <line x1="376" y1="231" x2="526" y2="231" stroke="#334155" stroke-width="4" stroke-linecap="round"/><circle cx="446" cy="231" r="6" fill="#facc15"/>
        <text x="550" y="234" font-size="9" font-weight="800" fill="#86efac" font-family="${FONT}">${esc(pick(['شفافية', 'Opacity'], lang))}</text>
        <line x1="606" y1="231" x2="740" y2="231" stroke="#334155" stroke-width="4" stroke-linecap="round"/><circle cx="696" cy="231" r="6" fill="#4ade80"/>
        <!-- Badges -->
        ${badge(420, 14, 1, '#38bdf8')}
        ${badge(34, 122, 2, '#94a3b8')}
        ${badge(420, 92, 3, '#f87171')}
        ${badge(682, 122, 4, '#facc15')}
        ${badge(793, 18, 5, '#fb923c')}
        ${badge(232, 248, 6, '#38bdf8')}
        <!-- Legend -->
        ${rbox(16, 260, 848, 68, 'rgba(15,23,42,0.88)', 'rgba(148,163,184,0.32)', 8)}
        ${svgLegend([
          { n:1, c:'#38bdf8', t:['محور المسافة X ومواقع الأقطاب', 'X distance axis & electrodes'] },
          { n:2, c:'#94a3b8', t:['محور العمق الفعلي Z (متر)', 'Z depth axis (meters)'] },
          { n:3, c:'#f87171', t:['خطوط كونتور الشذوذ (فراغ/هدف)', 'Anomaly contour shells'] },
          { n:4, c:'#facc15', t:['خط العمق المستهدف للمقارنة', 'Target depth reference line'] },
          { n:5, c:'#fb923c', t:['شريط المقاومية اللوني (Ω·m)', 'Resistivity color scale (Ω·m)'] },
          { n:6, c:'#38bdf8', t:['منزلقات شرائح X / Z والشفافية', 'X / Z slicing & opacity sliders'] }
        ], 28, 274, 824, 3, lang)}
      `;
      return wrapPlate('ui', 'tomo', lang, title, cap, '0 0 880 340', body);
    },

    maps(lang){
      const title = ['الشكل 6.1 — نافذة مصادر الخرائط والصور التاريخية', 'Plate 6.1 — Map Sources & Historical Imagery Modal'];
      const cap = ['مصادر الخرائط المدعومة للعمل أونلاين/أوفلاين، مع الخط الزمني لصور Esri Wayback (2014–2025) وأرشيف CORONA Atlas الفضائي التاريخي.', 'Supported online/offline basemap providers with the Esri Wayback (2014–2025) timeline and CORONA Atlas historical archive.'];
      const body = `
        <rect x="0" y="0" width="880" height="312" rx="8" fill="url(#ertBg)"/>
        <rect x="0" y="0" width="880" height="312" rx="8" fill="url(#ertGrid)"/>
        <!-- Modal Frame -->
        ${rbox(22, 18, 836, 198, '#081427', '#38bdf8', 10, 1.5)}
        <rect x="22" y="18" width="836" height="30" rx="9" fill="#0f2942"/>
        <text x="40" y="37" font-size="11" font-weight="900" fill="#fde047" font-family="${FONT}">${esc(pick(['🗺️ مصادر الخرائط والصور التاريخية', '🗺️ Map Sources & Historical Imagery'], lang))}</text>
        <!-- Row 1 Provider Cards -->
        ${[
          { x:36, t:'Google Maps', s:'Hybrid / Sat', c:'#22c55e', n:1 },
          { x:198, t:'Google Earth 3D', s:'Tilt 62° / KML', c:'#38bdf8', n:2 },
          { x:360, t:'Esri Imagery', s:'World Satellite', c:'#818cf8', n:3 },
          { x:522, t:'OpenStreetMap', s:'Streets / Vector', c:'#fbbf24', n:4 },
          { x:684, t:'Sentinel-2', s:'10m Multispec', c:'#2dd4bf', n:5 }
        ].map(p => `${rbox(p.x, 60, 152, 46, '#0d1f3a', p.c, 7, 1.3)}<text x="${p.x+12}" y="80" font-size="10" font-weight="900" fill="#f8fafc" font-family="${FONT}">${p.t}</text><text x="${p.x+12}" y="95" font-size="8.5" font-weight="700" fill="#94a3b8" font-family="${MONO}">${p.s}</text>${badge(p.x+138, 60, p.n, p.c)}`).join('')}
        <!-- Row 2 Provider Cards -->
        ${[
          { x:36, t:'Carto Dark/Pos', s:'Minimal Base', c:'#94a3b8', n:6 },
          { x:198, t:'Relief / DEM', s:'Topo Shaded', c:'#a78bfa', n:7 },
          { x:360, t:'NASA GIBS', s:'Earth Obs', c:'#f87171', n:8 },
          { x:522, t:'Esri Wayback', s:'2014 – 2025', c:'#facc15', n:9 },
          { x:684, t:'CORONA Atlas', s:'1960–1972 BW', c:'#fb923c', n:10 }
        ].map(p => `${rbox(p.x, 118, 152, 46, '#0d1f3a', p.c, 7, 1.3)}<text x="${p.x+12}" y="138" font-size="10" font-weight="900" fill="#f8fafc" font-family="${FONT}">${p.t}</text><text x="${p.x+12}" y="153" font-size="8.5" font-weight="700" fill="#94a3b8" font-family="${MONO}">${p.s}</text>${badge(p.x+138, 118, p.n, p.c)}`).join('')}
        <!-- Wayback Timeline Bar -->
        ${rbox(36, 174, 800, 32, '#050b16', '#facc15', 6, 1)}
        <text x="50" y="193" font-size="9" font-weight="900" fill="#fde047" font-family="${MONO}">Wayback:</text>
        <line x1="118" y1="190" x2="770" y2="190" stroke="#475569" stroke-width="3" stroke-linecap="round"/>
        ${[2014,2016,2018,2020,2022,2024,2025].map((yr, i) => {
          const cx = 132 + i * 102;
          return `<circle cx="${cx}" cy="190" r="${i===6?6:4}" fill="${i===6?'#facc15':'#38bdf8'}"/><text x="${cx}" y="203" text-anchor="middle" font-size="7.5" font-weight="700" fill="#cbd5e1" font-family="${MONO}">${yr}</text>`;
        }).join('')}
        <text x="822" y="193" text-anchor="end" font-size="8" font-weight="800" fill="#86efac" font-family="${MONO}">CACHE≤1600</text>
        <!-- Legend -->
        ${rbox(22, 226, 836, 74, 'rgba(15,23,42,0.88)', 'rgba(148,163,184,0.32)', 8)}
        ${svgLegend([
          { n:1, c:'#22c55e', t:['Google Maps (هجين/قمر صناعي)', 'Google Maps (Hybrid / Sat)'] },
          { n:2, c:'#38bdf8', t:['Google Earth 3D (تمييل 62°)', 'Google Earth 3D (Tilt / KML)'] },
          { n:3, c:'#818cf8', t:['Esri World Imagery عالية الدقة', 'Esri World Imagery satellite'] },
          { n:4, c:'#fbbf24', t:['OSM شوارع وطرق ومسارات', 'OpenStreetMap streets & tracks'] },
          { n:5, c:'#2dd4bf', t:['Sentinel-2 متعدد الأطياف (10 م)', 'Sentinel-2 multispectral (10 m)'] },
          { n:9, c:'#facc15', t:['خط زمني تاريخي 2014–2025', 'Historical timeline 2014–2025'] }
        ], 34, 240, 812, 3, lang)}
      `;
      return wrapPlate('ui', 'maps', lang, title, cap, '0 0 880 312', body);
    },

    safety(lang){
      const title = ['الشكل 19.1 — معمارية السلامة REV228 وقفل العطل FAULT_LATCHED', 'Plate 19.1 — REV228 Safety Architecture & FAULT_LATCHED Interlock'];
      const cap = ['مسار الحماية من بطارية 24 فولت وحتى حد مسودة الخرج 120 فولت (بدون أي أوامر 1200 فولت) مع خطوات الفك اليدوي الثلاثية + رمز PIN.', 'Safety chain from 24 V battery to 120 V draft output cap (NO 1200 V commands) with persistent FAULT_LATCHED and 3-step manual PIN clear.'];
      const body = `
        <rect x="0" y="0" width="880" height="304" rx="8" fill="url(#ertBg)"/>
        <rect x="0" y="0" width="880" height="304" rx="8" fill="url(#ertGrid)"/>
        <!-- Block 1: 24V Battery -->
        ${rbox(24, 54, 136, 72, '#064e3b', '#4ade80', 8, 1.6)}
        <text x="92" y="80" text-anchor="middle" font-size="12" font-weight="900" fill="#dcfce7" font-family="${MONO}">24 V DC</text>
        <text x="92" y="97" text-anchor="middle" font-size="9" font-weight="800" fill="#86efac" font-family="${FONT}">${esc(pick(['بطارية العتاد (مسودة)', 'Battery Source (Draft)'], lang))}</text>
        <text x="92" y="112" text-anchor="middle" font-size="8" fill="#a7f3d0" font-family="${MONO}">LiFePO₄ / Fuse + BMS</text>
        ${badge(92, 42, 1, '#4ade80')}
        <!-- Arrow -->
        <line x1="160" y1="90" x2="196" y2="90" stroke="#4ade80" stroke-width="2" marker-end="url(#ertArrM)"/>
        <!-- Block 2: Draft HV Regulator <=120V -->
        ${rbox(200, 54, 166, 72, '#1e3a5f', '#38bdf8', 8, 1.6)}
        <text x="283" y="79" text-anchor="middle" font-size="11.5" font-weight="900" fill="#e0f2fe" font-family="${MONO}">≤ 120 V MAX</text>
        <text x="283" y="96" text-anchor="middle" font-size="8.8" font-weight="800" fill="#7dd3fc" font-family="${FONT}">${esc(pick(['حد مسودة الخرج المعتمد', 'Draft Output Cap (HW)'], lang))}</text>
        <text x="283" y="112" text-anchor="middle" font-size="8.5" font-weight="900" fill="#fca5a5" font-family="${MONO}">${esc(pick(['ممنوع 1200V نهائياً', 'NO 1200V COMMANDS'], lang))}</text>
        ${badge(283, 42, 2, '#38bdf8')}
        <!-- Arrow -->
        <line x1="366" y1="90" x2="402" y2="90" stroke="#facc15" stroke-width="2" marker-end="url(#ertArrG)"/>
        <!-- Block 3: Hardware Interlocks -->
        ${rbox(406, 54, 174, 72, '#422006', '#facc15', 8, 1.6)}
        <text x="493" y="79" text-anchor="middle" font-size="10" font-weight="900" fill="#fef08a" font-family="${FONT}">${esc(pick(['حماية عتادية ومراقبة', 'HW Interlocks & Watchdog'], lang))}</text>
        <text x="493" y="96" text-anchor="middle" font-size="8.2" font-weight="700" fill="#fde047" font-family="${MONO}">OVP · OCP · E-STOP · GFD</text>
        <text x="493" y="112" text-anchor="middle" font-size="8" font-weight="700" fill="#fef3c7" font-family="${MONO}">REV228 · READ_ONLY UI</text>
        ${badge(493, 42, 3, '#facc15')}
        <!-- Arrow -->
        <line x1="580" y1="90" x2="616" y2="90" stroke="#f87171" stroke-width="2" marker-end="url(#ertArrR)"/>
        <!-- Block 4: FAULT_LATCHED -->
        ${rbox(620, 54, 236, 72, '#450a0a', '#ef4444', 8, 2)}
        <text x="738" y="80" text-anchor="middle" font-size="11.5" font-weight="900" fill="#fecaca" font-family="${MONO}">FAULT_LATCHED</text>
        <text x="738" y="97" text-anchor="middle" font-size="8.8" font-weight="800" fill="#fca5a5" font-family="${FONT}">${esc(pick(['قفل عطل دائم — لا يُفك تلقائياً', 'Persistent — NO Auto-Clear'], lang))}</text>
        <text x="738" y="112" text-anchor="middle" font-size="8" fill="#fecaca" font-family="${MONO}">Persists across reboot/refresh</text>
        ${badge(738, 42, 4, '#ef4444', '#fff')}
        <!-- 3-Step Manual Clear Flow -->
        ${rbox(24, 146, 832, 64, '#0f172a', '#ef4444', 8, 1.2)}
        <text x="440" y="164" text-anchor="middle" font-size="9.5" font-weight="900" fill="#fca5a5" font-family="${FONT}">${esc(pick(['بروتوكول فك قفل العطل اليدوي الإلزامي (3 خطوات + PIN)', 'Mandatory 3-Step Manual Fault Clear Protocol (+ PIN)'], lang))}</text>
        ${rbox(56, 173, 224, 28, '#1e293b', '#facc15', 5)}<text x="168" y="191" text-anchor="middle" font-size="9" font-weight="800" fill="#fef08a" font-family="${FONT}">${esc(pick(['1) تأمين الموقع وفحص السبب', '1) Inspect & resolve fault cause'], lang))}</text>
        <line x1="280" y1="187" x2="318" y2="187" stroke="#facc15" stroke-width="1.6" marker-end="url(#ertArrG)"/>
        ${rbox(322, 173, 228, 28, '#1e293b', '#38bdf8', 5)}<text x="436" y="191" text-anchor="middle" font-size="9" font-weight="800" fill="#bae6fd" font-family="${FONT}">${esc(pick(['2) تأكيد الخطوة اليدوية وإدخال PIN', '2) Manual confirm + safety PIN'], lang))}</text>
        <line x1="550" y1="187" x2="588" y2="187" stroke="#38bdf8" stroke-width="1.6" marker-end="url(#ertArrC)"/>
        ${rbox(592, 173, 232, 28, '#064e3b', '#4ade80', 5)}<text x="708" y="191" text-anchor="middle" font-size="9" font-weight="800" fill="#dcfce7" font-family="${FONT}">${esc(pick(['3) تسجيل الواقعة + فحص ذاتي', '3) Audit log + clean self-test'], lang))}</text>
        ${badge(44, 187, 5, '#fb923c')}
        <!-- Legend -->
        ${rbox(24, 222, 832, 68, 'rgba(15,23,42,0.88)', 'rgba(148,163,184,0.32)', 8)}
        ${svgLegend([
          { n:1, c:'#4ade80', t:['تغذية 24V DC مع فيوز وحماية BMS', '24 V DC battery with fuse & BMS'] },
          { n:2, c:'#38bdf8', t:['حد مسودة 120V (لا توجد أوامر 1200V)', '120 V draft cap (NO 1200 V cmds)'] },
          { n:3, c:'#facc15', t:['OVP/OCP/E-STOP ومراقبة قراءة فقط', 'HW interlocks & READ_ONLY monitor'] },
          { n:4, c:'#ef4444', t:['FAULT_LATCHED محفوظ عبر إعادة التشغيل', 'FAULT_LATCHED survives power cycle'] },
          { n:5, c:'#fb923c', t:['لا يُفك القفل إلا يدوياً بـ 3 خطوات وPIN', '3-step manual clear + PIN only'] }
        ], 36, 236, 808, 2, lang)}
      `;
      return wrapPlate('ui', 'safety', lang, title, cap, '0 0 880 304', body);
    }
  };

  // ==================== 10 UNIVERSITY-GRADE ARRAY PHYSICS DIAGRAMS ====================
  // Helper: draw electrode stake + badge + role
  const stake = (x, y, code, roleAr, roleEn, lang) => {
    const isCurr = code === 'A' || code === 'B';
    const isPos = code === 'A' || code === 'M';
    const fill = isCurr ? '#ef4444' : '#38bdf8';
    const txtC = isCurr ? '#ffffff' : '#060c18';
    const lblC = isCurr ? '#fca5a5' : '#bae6fd';
    const role = lang === 'ar' ? roleAr : roleEn;
    return `<g>
      <polygon points="${x-3},${y} ${x+3},${y} ${x},${y+18}" fill="#94a3b8" stroke="#0f172a" stroke-width="0.6"/>
      <circle cx="${x}" cy="${y-14}" r="11" fill="${fill}" stroke="#ffffff" stroke-width="1.6"/>
      <text x="${x}" y="${y-10}" text-anchor="middle" font-size="11.5" font-weight="900" fill="${txtC}" font-family="${FONT}">${code}</text>
      <text x="${x}" y="${y-30}" text-anchor="middle" font-size="11" font-weight="900" fill="${lblC}" font-family="${MONO}">${isPos ? '+' : '−'}</text>
      <text x="${x}" y="${y-42}" text-anchor="middle" font-size="8.5" font-weight="800" fill="${lblC}" font-family="${FONT}">${esc(role)}</text>
    </g>`;
  };

  // Helper: dimension bracket above surface
  const dim = (x1, x2, y, lbl) => `<g>
    <line x1="${x1}" y1="${y}" x2="${x2}" y2="${y}" stroke="#facc15" stroke-width="1.3" marker-start="url(#ertArrG)" marker-end="url(#ertArrG)"/>
    <rect x="${(x1+x2)/2 - 18}" y="${y-8}" width="36" height="15" rx="3" fill="#081427"/>
    <text x="${(x1+x2)/2}" y="${y+3}" text-anchor="middle" font-size="9.5" font-weight="900" fill="#fde047" font-family="${MONO}" direction="ltr">${esc(lbl)}</text>
  </g>`;

  // Helper: subsurface current flow lines (red dashed) between xA and xB
  const currentArcs = (xA, xB, ySurf, depthScale = 1) => {
    const mid = (xA + xB) / 2;
    const span = Math.abs(xB - xA);
    const depths = [0.22, 0.42, 0.64, 0.88].map(f => span * f * 0.55 * depthScale);
    return depths.map(d => `<path d="M${xA},${ySurf+6} C${xA},${ySurf+d} ${xB},${ySurf+d} ${xB},${ySurf+6}" fill="none" stroke="#f87171" stroke-width="1.35" stroke-dasharray="5,3" opacity="0.88"/>`).join('');
  };

  // Helper: equipotential contours (blue dotted) around xA and xB
  const equipotentials = (xA, xB, ySurf, rMax = 78) => {
    const radii = [0.32, 0.58, 0.86].map(f => Math.round(rMax * f));
    let out = '';
    radii.forEach(r => {
      out += `<path d="M${xA-r},${ySurf} A${r},${r*0.92} 0 0,0 ${xA+r},${ySurf}" fill="none" stroke="#38bdf8" stroke-width="1.15" stroke-dasharray="2,3" opacity="0.82"/>`;
      out += `<path d="M${xB-r},${ySurf} A${r},${r*0.92} 0 0,0 ${xB+r},${ySurf}" fill="none" stroke="#38bdf8" stroke-width="1.15" stroke-dasharray="2,3" opacity="0.82"/>`;
    });
    return out;
  };

  // Shared cross-section builder for 1D-line arrays
  function buildArraySvg(cfg, lang){
    const ar = lang === 'ar';
    const ySurf = 104;
    const yZe = cfg.yZe || 192;
    const zeTxt = pick(cfg.zeLabel, lang);
    const body = `
      <rect x="0" y="0" width="840" height="316" rx="8" fill="url(#ertBg)"/>
      <!-- Sky band -->
      <rect x="20" y="16" width="800" height="${ySurf-16}" rx="6" fill="#081427"/>
      <!-- Subsurface Earth -->
      <rect x="20" y="${ySurf}" width="800" height="142" fill="url(#ertEarth)"/>
      <line x1="20" y1="${ySurf}" x2="820" y2="${ySurf}" stroke="#94a3b8" stroke-width="2.2"/>
      <!-- Subtle depth ticks -->
      <g font-family="${MONO}" font-size="8" fill="#64748b">
        <text x="28" y="${ySurf+14}">0</text><text x="28" y="${ySurf+56}">z₁</text><text x="28" y="${ySurf+100}">z₂</text><text x="28" y="${ySurf+136}">z₃</text>
      </g>
      <!-- Clip inside earth -->
      <g>${cfg.fieldSvg(ySurf)}</g>
      <!-- Median depth of investigation z_e (Edwards 1977) -->
      <line x1="56" y1="${yZe}" x2="784" y2="${yZe}" stroke="#facc15" stroke-width="1.5" stroke-dasharray="7,4"/>
      <rect x="598" y="${yZe-10}" width="180" height="19" rx="4" fill="#060c18" stroke="#facc15" stroke-width="1"/>
      <text x="688" y="${yZe+3}" text-anchor="middle" font-size="8.8" font-weight="900" fill="#fde047" font-family="${MONO}" direction="ltr">${esc(zeTxt)}</text>
      <!-- Electrodes -->
      ${cfg.electrodes.map(([x, code, rAr, rEn]) => stake(x, ySurf, code, rAr, rEn, lang)).join('')}
      <!-- Spacing brackets -->
      ${cfg.dims.map(([x1, x2, lbl]) => dim(x1, x2, 54, lbl)).join('')}
      <!-- Remote marker if any -->
      ${cfg.remoteNote ? `<text x="${cfg.remoteX || 740}" y="86" text-anchor="middle" font-size="10.5" font-weight="900" fill="#facc15" font-family="${MONO}" direction="ltr">${esc(cfg.remoteNote)}</text>` : ''}
      <!-- Formula & Legend Box -->
      ${rbox(20, 254, 800, 50, 'rgba(15,23,42,0.92)', 'rgba(56,189,248,0.42)', 7)}
      <text x="42" y="276" font-size="11" font-weight="900" fill="#fde047" font-family="${MONO}" direction="ltr">${esc(cfg.kFormula)}</text>
      <text x="42" y="293" font-size="9" font-weight="700" fill="#cbd5e1" font-family="${FONT}">${esc(pick(cfg.note, lang))}</text>
      <!-- Field line key -->
      <line x1="560" y1="272" x2="594" y2="272" stroke="#f87171" stroke-width="1.8" stroke-dasharray="5,3"/>
      <text x="602" y="275" font-size="9" font-weight="800" fill="#fca5a5" font-family="${FONT}">${esc(pick(['خطوط التيار', 'Current flow'], lang))}</text>
      <line x1="690" y1="272" x2="724" y2="272" stroke="#38bdf8" stroke-width="1.8" stroke-dasharray="2,3"/>
      <text x="732" y="275" font-size="9" font-weight="800" fill="#bae6fd" font-family="${FONT}">${esc(pick(['تساوي الجهد', 'Equipotential'], lang))}</text>
      <line x1="560" y1="291" x2="594" y2="291" stroke="#facc15" stroke-width="1.6" stroke-dasharray="6,3"/>
      <text x="602" y="294" font-size="9" font-weight="800" fill="#fde047" font-family="${FONT}">${esc(pick(['عمق التحقيق الوسطي z_e (Edwards 1977)', 'Median depth z_e (Edwards 1977)'], lang))}</text>
    `;
    return wrapPlate('arr', cfg.key, lang, cfg.title, cfg.caption, '0 0 840 316', body, 820);
  }

  const ARRAY_DEFS = {
    full_matrix: {
      key:'full_matrix',
      title:['مخطط فيزيائي: Full Matrix (المصفوفة الهجينة الشاملة)', 'Physics Diagram: Full Matrix (Composite Array)'],
      caption:['تجمع أربع مصفوفات قياسية (WN + DP + SC + GR) دون تكرار نفس الأقطاب لتحقيق أقصى تغطية أفقية ورأسية.', 'Combines WN + DP + SC + GR without duplicate quadrupoles for maximum horizontal and vertical sensitivity.'],
      kFormula:'K = 2π / |1/AM − 1/BM − 1/AN + 1/BN|',
      zeLabel:['z_e ≈ 0.17–0.22 L', 'z_e ≈ 0.17–0.22 L'],
      yZe:194,
      electrodes:[[150,'A','حقن +','Curr +'],[330,'M','قياس +','Pot +'],[510,'N','قياس −','Pot −'],[690,'B','حقن −','Curr −']],
      dims:[[150,330,'WN/SC'],[330,510,'a / na'],[510,690,'DP/GR']],
      fieldSvg:y => currentArcs(150,690,y,0.44) + equipotentials(150,690,y,95),
      note:['ترتيب الأقطاب متغير حسب القراءة (ABMN) بدون تكرار.', 'Variable ABMN electrode ordering with deduplicated quadrupoles.']
    },
    wenner: {
      key:'wenner',
      title:['مخطط فيزيائي: Wenner-Alpha (وينر ألفا)', 'Physics Diagram: Wenner-Alpha'],
      caption:['أربع مسافات متساوية (a–a–a) مع أقوى إشارة وأفضل حساسية للطبقات الأفقية ومنسوب المياه (Edwards 1977).', 'Equal spacing (a–a–a) providing maximum signal strength and optimal sensitivity for horizontal layering (Edwards 1977).'],
      kFormula:'K = 2π n a   (L = 3 n a)',
      zeLabel:['z_e ≈ 0.519 a (0.173 L)', 'z_e ≈ 0.519 a (0.173 L)'],
      yZe:188,
      electrodes:[[150,'A','حقن +','Curr +'],[330,'M','قياس +','Pot +'],[510,'N','قياس −','Pot −'],[690,'B','حقن −','Curr −']],
      dims:[[150,330,'n·a'],[330,510,'n·a'],[510,690,'n·a']],
      fieldSvg:y => currentArcs(150,690,y,0.42) + equipotentials(150,690,y,90),
      note:['ترتيب: A — M — N — B  |  أصغر معامل هندسي K وأعلى نسبة إشارة/ضوضاء.', 'Order: A — M — N — B  |  Smallest K factor and highest SNR.']
    },
    wenner_beta: {
      key:'wenner_beta',
      title:['مخطط فيزيائي: Wenner-Beta (وينر بيتا)', 'Physics Diagram: Wenner-Beta'],
      caption:['تطابق Dipole-Dipole عند المستوى n=1 بترتيب B–A–M–N؛ حساسية جانبية أعلى وإشارة ثلث Wenner-Alpha.', 'Equivalent to Dipole-Dipole at n=1 (B–A–M–N); improved lateral resolution with one-third the signal of alpha.'],
      kFormula:'K = 6π n a   (L = 3 n a)',
      zeLabel:['z_e ≈ 0.416 a (0.139 L)', 'z_e ≈ 0.416 a (0.139 L)'],
      yZe:178,
      electrodes:[[150,'B','حقن −','Curr −'],[330,'A','حقن +','Curr +'],[510,'M','قياس +','Pot +'],[690,'N','قياس −','Pot −']],
      dims:[[150,330,'n·a'],[330,510,'n·a'],[510,690,'n·a']],
      fieldSvg:y => currentArcs(330,150,y,0.95) + equipotentials(330,150,y,68),
      note:['ترتيب: B — A — M — N  |  تساوي Dipole-Dipole عند n = 1.', 'Order: B — A — M — N  |  Identical to Dipole-Dipole at n = 1.']
    },
    wenner_gamma: {
      key:'wenner_gamma',
      title:['مخطط فيزيائي: Wenner-Gamma (وينر جاما)', 'Physics Diagram: Wenner-Gamma'],
      caption:['تبادل قطبي التيار والجهد (A–M–B–N) لتحقيق عمق تحقيق وسطي أعمق قليلاً من ألفا على نفس الطول.', 'Alternating current/potential order (A–M–B–N) achieving slightly deeper median depth than alpha for equal length.'],
      kFormula:'K = 3π n a   (L = 3 n a)',
      zeLabel:['z_e ≈ 0.594 a (0.198 L)', 'z_e ≈ 0.594 a (0.198 L)'],
      yZe:198,
      electrodes:[[150,'A','حقن +','Curr +'],[330,'M','قياس +','Pot +'],[510,'B','حقن −','Curr −'],[690,'N','قياس −','Pot −']],
      dims:[[150,330,'n·a'],[330,510,'n·a'],[510,690,'n·a']],
      fieldSvg:y => currentArcs(150,510,y,0.58) + equipotentials(150,510,y,78),
      note:['ترتيب: A — M — B — N  |  أعمق نسبياً لكنها نادراً ما تُستخدم بمفردها.', 'Order: A — M — B — N  |  Slightly deeper; typically paired with alpha/beta.']
    },
    schlumberger: {
      key:'schlumberger',
      title:['مخطط فيزيائي: Wenner-Schlumberger (وينر-شلمبرجير)', 'Physics Diagram: Wenner-Schlumberger'],
      caption:['زوج الجهد M–N متقارب في المنتصف بينما يتباعد قطبا التيار A و B؛ توازن مثالي بين العمق والدقة الجانبية.', 'Compact central potential pair (M–N) with expanding current pair (A–B); ideal balance of depth and lateral detail.'],
      kFormula:'K = π n (n + 1) a   (L = (2n+1)a)',
      zeLabel:['z_e ≈ 0.190 L (Edwards)', 'z_e ≈ 0.190 L (Edwards)'],
      yZe:195,
      electrodes:[[120,'A','حقن +','Curr +'],[375,'M','قياس +','Pot +'],[465,'N','قياس −','Pot −'],[720,'B','حقن −','Curr −']],
      dims:[[120,375,'n·a'],[375,465,'a'],[465,720,'n·a']],
      fieldSvg:y => currentArcs(120,720,y,0.40) + equipotentials(120,720,y,92),
      note:['ترتيب: A — M — N — B  |  ممتازة للسبر الرأسي VES والمياه الجوفية.', 'Order: A — M — N — B  |  Excellent for VES & groundwater mapping.']
    },
    dipole: {
      key:'dipole',
      title:['مخطط فيزيائي: Dipole-Dipole (ثنائي القطب-ثنائي القطب)', 'Physics Diagram: Dipole-Dipole'],
      caption:['أفضل دقة أفقية لكشف الفراغات والكهوف والعروق الرأسية؛ تضعف الإشارة بسرعة مع مكعب المستوى n.', 'Superior horizontal resolution for voids, cavities, and vertical dikes; signal decays rapidly with n³.'],
      kFormula:'K = π n (n + 1) (n + 2) a',
      zeLabel:['z_e ≈ 0.416–0.962 a', 'z_e ≈ 0.416–0.962 a'],
      yZe:184,
      electrodes:[[140,'B','حقن −','Curr −'],[240,'A','حقن +','Curr +'],[590,'M','قياس +','Pot +'],[690,'N','قياس −','Pot −']],
      dims:[[140,240,'a'],[240,590,'n·a'],[590,690,'a']],
      fieldSvg:y => currentArcs(240,140,y,1.45) + equipotentials(240,140,y,64),
      note:['ترتيب: B — A — M — N  |  تحتاج تلامساً جيداً وتكديساً إضافياً (Stacking).', 'Order: B — A — M — N  |  Requires low contact resistance and extra stacking.']
    },
    pole_dipole: {
      key:'pole_dipole',
      title:['مخطط فيزيائي: Pole-Dipole (أحادي القطب-ثنائي القطب)', 'Physics Diagram: Pole-Dipole'],
      caption:['قطب التيار B بعيد جداً (B → ∞، ≥ 5×AM عمودياً على الخط) لتحقيق عمق كبير مع إشارة أقوى من Dipole-Dipole.', 'Remote current stake B → ∞ (≥ 5×AM perpendicular) delivering deep reach with stronger SNR than Dipole-Dipole.'],
      kFormula:'K = 2π n (n + 1) a',
      zeLabel:['z_e ≈ 0.195–0.22 L', 'z_e ≈ 0.195–0.22 L'],
      yZe:200,
      electrodes:[[180,'A','حقن +','Curr +'],[480,'M','قياس +','Pot +'],[590,'N','قياس −','Pot −']],
      dims:[[180,480,'n·a'],[480,590,'a']],
      remoteNote:'B → ∞  (≥ 5×AM)',
      remoteX:735,
      fieldSvg:y => `<g fill="none" stroke="#f87171" stroke-width="1.35" stroke-dasharray="5,3" opacity="0.88">
        <path d="M180,${y+6} Q300,${y+120} 760,${y+110}"/>
        <path d="M180,${y+6} Q260,${y+78} 760,${y+68}"/>
        <path d="M180,${y+6} Q220,${y+38} 760,${y+34}"/>
      </g>` + [34,64,96].map(r => `<path d="M${180-r},${y} A${r},${r*0.92} 0 0,0 ${180+r},${y}" fill="none" stroke="#38bdf8" stroke-width="1.15" stroke-dasharray="2,3"/>`).join(''),
      note:['يُفضل المسح الأمامي والعكسي لإلغاء عدم التماثل الهندسي.', 'Forward + reverse passes recommended to cancel geometric asymmetry.']
    },
    pole_pole: {
      key:'pole_pole',
      title:['مخطط فيزيائي: Pole-Pole (أحادي القطب-أحادي القطب)', 'Physics Diagram: Pole-Pole'],
      caption:['قطبان بعيدان (B, N → ∞) في جهتين متعاكستين؛ أكبر عمق تحقيق وأوسع تغطية أفقية لكن بأعلى حساسية للضوضاء.', 'Two remote stakes (B, N → ∞) on opposite sides; greatest depth and coverage but highest telluric noise pickup.'],
      kFormula:'K = 2π n a   (B, N → ∞)',
      zeLabel:['z_e ≈ 0.867 a (Edwards)', 'z_e ≈ 0.867 a (Edwards)'],
      yZe:210,
      electrodes:[[260,'A','حقن +','Curr +'],[520,'M','قياس +','Pot +']],
      dims:[[260,520,'n·a']],
      remoteNote:'B, N → ∞  (≥ 20–30×AM)',
      remoteX:720,
      fieldSvg:y => `<g fill="none" stroke="#f87171" stroke-width="1.35" stroke-dasharray="5,3" opacity="0.88">
        <path d="M260,${y+6} Q380,${y+128} 760,${y+120}"/>
        <path d="M260,${y+6} Q340,${y+82} 760,${y+78}"/>
        <path d="M260,${y+6} Q290,${y+42} 760,${y+38}"/>
        <path d="M260,${y+6} Q160,${y+96} 60,${y+88}"/>
      </g>` + [38,76,114].map(r => `<path d="M${260-r},${y} A${r},${r*0.9} 0 0,0 ${260+r},${y}" fill="none" stroke="#38bdf8" stroke-width="1.15" stroke-dasharray="2,3"/>`).join(''),
      note:['عند بُعد القطبين 20×AM يبقى خطأ ≈ 7.5% وعند 30×AM ينخفض إلى ≈ 5%.', 'At 20×AM remote distance ~7.5% residual error remains; at 30×AM ~5%.']
    },
    gradient: {
      key:'gradient',
      title:['مخطط فيزيائي: Multi-Gradient (متعدد التدرج)', 'Physics Diagram: Multi-Gradient'],
      caption:['ثبات قطبي التيار A و B المتباعدين مع انزلاق زوج الجهد M–N بينهما؛ سرعة عالية وإشارة أقوى من Dipole-Dipole.', 'Fixed wide current electrodes (A, B) with sliding potential pair (M–N); fast multi-channel acquisition and strong SNR.'],
      kFormula:'K = 2π / |1/AM − 1/BM − 1/AN + 1/BN|',
      zeLabel:['z_e ≈ 0.14–0.21 AB', 'z_e ≈ 0.14–0.21 AB'],
      yZe:192,
      electrodes:[[110,'A','حقن +','Curr +'],[300,'M','قياس +','Pot +'],[390,'N','قياس −','Pot −'],[730,'B','حقن −','Curr −']],
      dims:[[110,730,'AB (ثابت)'],[300,390,'a (متحرك)']],
      fieldSvg:y => currentArcs(110,730,y,0.38) + equipotentials(110,730,y,90) + `<line x1="415" y1="86" x2="540" y2="86" stroke="#22d3ee" stroke-width="1.8" stroke-dasharray="4,2" marker-end="url(#ertArrC)"/>`,
      note:['يتغير العمق مع موقع زوج الجهد: الأكبر في المنتصف والأقل قرب A و B.', 'Depth peaks near the midpoint and decreases near current stakes A & B.']
    },
    square(lang){
      const title = ['مخطط فيزيائي: Square Array (المصفوفة المربعة 3D)', 'Physics Diagram: Square Array (3D Plan & Depth)'];
      const cap = ['توضع الأقطاب الأربعة على رؤوس مربع طول ضلعه (a) لقياس الاتجاهية الكهربائية (Anisotropy) ثلاثية الأبعاد — Habberjam & Watkins (1967).', 'Four electrodes on the corners of a square of side (a) to characterize 3D electrical anisotropy — Habberjam & Watkins (1967).'];
      const body = `
        <rect x="0" y="0" width="840" height="316" rx="8" fill="url(#ertBg)"/>
        <!-- Left: Plan View Square -->
        ${rbox(24, 24, 380, 214, '#081427', '#38bdf8', 8, 1.3)}
        <text x="214" y="46" text-anchor="middle" font-size="11" font-weight="900" fill="#7dd3fc" font-family="${FONT}">${esc(pick(['مسقط أفقي (Plan View)', 'Plan View (α / β / γ)'], lang))}</text>
        <rect x="134" y="76" width="160" height="128" fill="rgba(56,189,248,0.08)" stroke="#facc15" stroke-width="2" stroke-dasharray="5,3"/>
        <!-- Current flow arcs in plan -->
        <path d="M134,76 Q214,108 294,76" fill="none" stroke="#f87171" stroke-width="1.4" stroke-dasharray="4,3"/>
        <path d="M134,76 Q214,142 294,76" fill="none" stroke="#f87171" stroke-width="1.2" stroke-dasharray="4,3"/>
        <!-- Equipotentials -->
        <circle cx="134" cy="76" r="34" fill="none" stroke="#38bdf8" stroke-width="1.1" stroke-dasharray="2,3"/>
        <circle cx="294" cy="76" r="34" fill="none" stroke="#38bdf8" stroke-width="1.1" stroke-dasharray="2,3"/>
        <!-- Corner Electrodes -->
        <circle cx="134" cy="76" r="12" fill="#ef4444" stroke="#fff" stroke-width="1.5"/><text x="134" y="80" text-anchor="middle" font-size="11" font-weight="900" fill="#fff">A+</text>
        <circle cx="294" cy="76" r="12" fill="#ef4444" stroke="#fff" stroke-width="1.5"/><text x="294" y="80" text-anchor="middle" font-size="11" font-weight="900" fill="#fff">B−</text>
        <circle cx="134" cy="204" r="12" fill="#38bdf8" stroke="#fff" stroke-width="1.5"/><text x="134" y="208" text-anchor="middle" font-size="11" font-weight="900" fill="#060c18">M+</text>
        <circle cx="294" cy="204" r="12" fill="#38bdf8" stroke="#fff" stroke-width="1.5"/><text x="294" y="208" text-anchor="middle" font-size="11" font-weight="900" fill="#060c18">N−</text>
        <text x="214" y="68" text-anchor="middle" font-size="9.5" font-weight="900" fill="#fde047" font-family="${MONO}">a</text>
        <text x="116" y="143" text-anchor="middle" font-size="9.5" font-weight="900" fill="#fde047" font-family="${MONO}">a</text>
        <text x="214" y="228" text-anchor="middle" font-size="9" font-weight="700" fill="#94a3b8" font-family="${MONO}">α: AB ∥ MN  |  β: 90°  |  γ: diag</text>
        <!-- Right: Vertical Cross Section -->
        ${rbox(426, 24, 390, 214, '#081427', '#4ade80', 8, 1.3)}
        <text x="621" y="46" text-anchor="middle" font-size="11" font-weight="900" fill="#86efac" font-family="${FONT}">${esc(pick(['مقطع عمقي (z_e)', 'Depth Section (z_e)'], lang))}</text>
        <rect x="444" y="102" width="354" height="120" fill="url(#ertEarth)"/>
        <line x1="444" y1="102" x2="798" y2="102" stroke="#94a3b8" stroke-width="2"/>
        ${currentArcs(510,732,102,0.75)}
        ${equipotentials(510,732,102,68)}
        <line x1="464" y1="184" x2="778" y2="184" stroke="#facc15" stroke-width="1.5" stroke-dasharray="7,4"/>
        <rect x="528" y="174" width="186" height="19" rx="4" fill="#060c18" stroke="#facc15" stroke-width="1"/>
        <text x="621" y="187" text-anchor="middle" font-size="8.8" font-weight="900" fill="#fde047" font-family="${MONO}">z_e ≈ 0.451 a (Edwards)</text>
        ${stake(510,102,'A','حقن +','Curr +',lang)}
        ${stake(732,102,'B','حقن −','Curr −',lang)}
        ${dim(510,732,66,'a')}
        <!-- Formula Box -->
        ${rbox(24, 252, 792, 50, 'rgba(15,23,42,0.92)', 'rgba(56,189,248,0.42)', 7)}
        <text x="44" y="274" font-size="11" font-weight="900" fill="#fde047" font-family="${MONO}" direction="ltr">K(α,β) = 2πa / (2 − √2) ≈ 10.725 a</text>
        <text x="44" y="291" font-size="9" font-weight="700" fill="#cbd5e1" font-family="${FONT}">${esc(pick(['تُستخدم لتحديد اتجاهية الشقوق والكسور الصخرية في المسح ثلاثي الأبعاد.', 'Used to quantify fracture strike & electrical anisotropy in 3D surveys.'], lang))}</text>
      `;
      return wrapPlate('arr', 'square', lang, title, cap, '0 0 840 316', body, 820);
    }
  };

  function uiPlate(id, lang){
    const L = normLang(lang);
    const fn = UI_PLATES[id];
    if(typeof fn !== 'function') return '';
    return fn(L);
  }

  function arrayPlate(key, lang){
    const L = normLang(lang);
    const def = ARRAY_DEFS[key];
    if(!def) return '';
    if(typeof def === 'function') return def(L);
    return buildArraySvg(def, L);
  }

  function renderDirective(token, lang){
    const m = String(token || '').match(/^(ui|arr):([a-z0-9_]+)$/);
    if(!m) return '';
    return m[1] === 'ui' ? uiPlate(m[2], lang) : arrayPlate(m[2], lang);
  }

  window.ERT_BOOK_DIAGRAMS = {
    uiPlate,
    arrayPlate,
    renderDirective,
    uiList: Object.keys(UI_PLATES),
    arrayList: Object.keys(ARRAY_DEFS)
  };
})();
