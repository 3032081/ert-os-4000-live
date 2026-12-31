// The makers' own manuals: opened from the maker's address. The files are not copied here, because they are not ours to publish;
// the user can keep a copy of his own on this device (IndexedDB) and read it inside the program, without internet too.
window.ERT_BOOKS = window.ERT_BOOKS || {};
window.ERT_BOOKS.ORIG = [
  { id:'res2dinv', t:'RES2DINV 5.0 — Manual', by:'Seequent · 2023', n:'', u:'https://help.seequent.com/ResXDinv/en-GB/Content/Resources/DownloadableAssets/Res2DInv_Manual.pdf',
    d:['الدليل الأحدث: تجهيز ملف القراءات، وإعدادات المعالجة، وعرض المقاطع.', 'The newest manual: preparing the data file, inversion settings, showing the sections.'], at:'res2dinv_manual' },
  { id:'res2dinv4', t:'RES2DINVx64 4.05 — Manual', by:'Geotomo Software · 2015', n:135, u:'https://web.gps.caltech.edu/classes/ge111/Docs/Res2dinvx32x64.pdf',
    d:['نسخة أقدم مشروحة بالتفصيل. القسم 14.2: فواصل الألوان، القسم 14.3: نظام الألوان، الشكل 29: الفرق بين المعالجة الناعمة والحادة.', 'An older version explained in detail. Section 14.2: contour intervals, section 14.3: colours, Figure 29: smooth against robust inversion.'], at:'res2dinv_manual' },
  { id:'res3dinv', t:'RES3DINVx64 3.19 — Manual', by:'Seequent · 2022', n:144, u:'https://help.seequent.com/ResXDinv/en-GB/Content/Resources/DownloadableAssets/Res3dinvx64.pdf',
    d:['لمسح المربعات. القسم 7.1.1: شبكة القياس، القسم 11.3: الألوان والعرض.', 'For square surveys. Section 7.1.1: survey grid, section 11.3: colours and display.'], at:'res3dinv_manual' },
  { id:'agi2d', t:'EarthImager 2D 2.2.5 — Instruction Manual', by:'Advanced Geosciences, Inc. · 2008', n:136, u:'https://arf.berkeley.edu/files/attachments/equipment/EarthImager2DManual.pdf',
    d:['القسم 6.7: الألوان وحدودها (صفحة 93). صفحة 102: أمثلة لمسح داخل الماء.', 'Section 6.7: colours and their limits (page 93). Page 102: settings for surveys on water.'], at:'cat_earthimager_aarhus' },
  { id:'agi3d', t:'EarthImager 3D 1.4.1 — Instruction Manual', by:'Advanced Geosciences, Inc. · 2007', n:'', u:'https://arf.berkeley.edu/files/attachments/equipment/EarthImager3DManual.pdf',
    d:['المجسم والشرائح والأسطح المتساوية في المقاومة.', 'The 3D volume, slices and surfaces of equal resistivity.'], at:'cat_earthimager_aarhus' },
  { id:'zond', t:'ZondRes2D — User Manual', by:'Zond Software', n:153, u:'https://geodevice.fr/upload/iblock/301/apzmyo8md14r2k0er9w2wmbylmmgbmvr/ZondRes2D_eng.pdf',
    d:['صفحة 143: نافذة الألوان، ويحفظها ويفتحها بصيغة CLR الخاصة ببرنامج Surfer.', 'Page 143: the colour window; it saves and opens the CLR format of Surfer.'], at:'aux_software' },
  { id:'surfer', web:1, t:'Surfer Help', by:'Golden Software', n:'', u:'https://surferhelp.goldensoftware.com/topics/color_spectrum_file_format.htm',
    d:['المساعدة الرسمية على الموقع. تبدأ من صفحة ملفات الألوان، والقائمة الجانبية فيها كل الموضوعات. الكتاب الكامل تبيعه الشركة.', 'The official help on the web. It starts at the colour files; the side list holds every topic. The full book is sold by the maker.'], at:'surfer_manual' },
  { id:'voxler', web:1, t:'Voxler Help', by:'Golden Software', n:'', u:'https://voxlerhelp.goldensoftware.com/Voxler/Voxler_Documentation.htm',
    d:['المساعدة الرسمية. أوقفت الشركة بيع Voxler ونقلت أغلب أدواته إلى Surfer. الكتاب الكامل تبيعه الشركة.', 'The official help. The maker has retired Voxler and moved most of its tools to Surfer. The full book is sold by the maker.'], at:'cat_voxler_paraview' },
  { id:'pygimli', web:1, t:'pyGIMLi — User Guide and Tutorials', by:'pyGIMLi Development Team', n:'', u:'https://www.pygimli.org/',
    d:['دليل مجاني مفتوح: التثبيت ودروس وأمثلة جاهزة.', 'A free, open guide: installation, tutorials and ready examples.'], at:'cat_pygimli_resipy' },
  { id:'simpeg', web:1, t:'SimPEG Documentation', by:'SimPEG', n:'', u:'https://docs.simpeg.xyz/latest/',
    d:['دليل مجاني مفتوح لمكتبة المعالجة بلغة Python.', 'A free, open guide to the Python inversion library.'], at:'cat_simpeg_e4d' },
  { id:'e4d', web:1, t:'E4D User Guide', by:'Pacific Northwest National Laboratory', n:'', u:'https://e4d-userguide.pnnl.gov/',
    d:['دليل مجاني: ملفات الإدخال والإخراج، وعرض النتائج في VisIt.', 'A free guide: input and output files, and showing the results in VisIt.'], at:'cat_simpeg_e4d' },
  { id:'paraview', web:1, t:"ParaView User's Guide", by:'ParaView Developers', n:'', u:'https://docs.paraview.org/en/latest/',
    d:['دليل مجاني مفتوح. الفصل 4 من المرجع: خرائط الألوان.', 'A free, open guide. Chapter 4 of its reference: colour maps.'], at:'cat_voxler_paraview' },
  { id:'qgis', web:1, t:'QGIS Desktop User Guide', by:'QGIS Project', n:'', u:'https://docs.qgis.org/latest/en/docs/user_manual/',
    d:['دليل مجاني مفتوح. الفصل 14: طبقات الشبكة، والفصل 20: العمل مع GPS.', 'A free, open guide. Chapter 14: mesh layers, chapter 20: working with GPS.'], at:'cat_qgis_earth' }
];
window.ERT_ORIG = (() => {
  const KEY = 'ert_os_orig_books_v1', all = () => window.ERT_BOOKS.ORIG, isA = () => (document.documentElement.lang || 'ar') === 'ar', T = (a, e) => isA() ? a : e;
  let have = {}; try{ have = JSON.parse(localStorage.getItem(KEY)) || {}; }catch(_){}
  const keep = () => { try{ localStorage.setItem(KEY, JSON.stringify(have)); }catch(_){} };
  const db = () => new Promise((ok, no) => { const r = indexedDB.open('ert_orig_books', 1); r.onupgradeneeded = () => r.result.createObjectStore('b'); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
  const run = async (mode, f) => { const d = await db(); return new Promise((ok, no) => { const t = d.transaction('b', mode), q = f(t.objectStore('b')); t.oncomplete = () => { d.close(); ok(q && q.result); }; t.onerror = t.onabort = () => { d.close(); no(t.error); }; }); };
  const say = m => { if(typeof guardNote === 'function') guardNote(m); };
  async function add(id, inp){
    const f = inp.files && inp.files[0]; inp.value = ''; if(!f) return false;
    if(new TextDecoder('latin1').decode(await f.slice(0, 1024).arrayBuffer()).indexOf('%PDF-') < 0){ say('⚠️ هذا الملف ليس PDF'); return false; }
    try{ await run('readwrite', s => s.put(f.slice(0, f.size, 'application/pdf'), id)); }catch(_){ say('⚠️ لا توجد مساحة كافية على هذا الجهاز'); return false; }
    try{ navigator.storage?.persist?.(); }catch(_){}
    have[id] = { n:String(f.name).slice(0, 90), mb:+(f.size / 1048576).toFixed(1) }; keep(); ERT_LIBRARY.select('originals'); say('✅ حُفظت نسختك على هذا الجهاز'); return true;
  }
  let url = '';
  async function read(id){
    const b = await run('readonly', s => s.get(id)).catch(() => null), el = document.getElementById('libDocBody'); if(!b || !el){ delete have[id]; keep(); say('⚠️ لم نجد النسخة على هذا الجهاز. أضفها مرة أخرى'); ERT_LIBRARY.select('originals'); return; }
    if(url) URL.revokeObjectURL(url); url = URL.createObjectURL(b); const o = all().find(x => x.id === id); el.innerHTML = '';
    const bar = document.createElement('div'); bar.className = 'row'; bar.style.cssText = 'gap:8px;align-items:center;margin-bottom:8px;flex-wrap:wrap'; bar.innerHTML = `<button type="button" class="btn btn-sky" onclick="ERT_LIBRARY.select('originals')">◀ ${T('رجوع للأدلة', 'Back to the manuals')}</button><a class="btn btn-gold" target="_blank" href="${url}">⛶ ${T('افتحه في نافذة', 'Open in a window')}</a><b dir="ltr"></b>`; bar.querySelector('b').textContent = o ? o.t : '';
    const f = document.createElement('iframe'); f.src = url; f.title = o ? o.t : 'PDF'; f.style.cssText = 'width:100%;height:calc(74dvh / var(--ui,1));border:1px solid rgba(56,189,248,.4);border-radius:10px;background:#fff'; el.append(bar, f); el.scrollTop = 0;
  }
  async function drop(id){ await run('readwrite', s => s.delete(id)).catch(() => {}); delete have[id]; keep(); ERT_LIBRARY.select('originals'); }
  return { add, read, drop, has:id => have[id], all };
})();
window.ERT_BOOKS.originals = ({ T, isAr }) => {
  const i = isAr() ? 0 : 1, esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
  const card = o => { const h = ERT_ORIG.has(o.id); return `@<div class="lib-ref"><p class="lib-ref-t"><bdi dir="ltr">${esc(o.t)}</bdi></p><p class="lib-ref-by"><bdi dir="ltr">${esc(o.by)}</bdi>${o.n ? ` · ${o.n} ${T('صفحة', 'pages')}` : ''}</p><p>${o.d[i]}</p>${h ? `<p style="color:#86efac">✅ ${T('نسختك على هذا الجهاز', 'Your copy on this device')}: <bdi dir="ltr">${esc(h.n)}</bdi> (${h.mb} MB)</p>` : ''}<div class="lib-ref-go">${h ? `<button type="button" class="btn btn-green" onclick="ERT_ORIG.read('${o.id}')">📗 ${T('اقرأ نسختي', 'Read my copy')}</button>` : ''}<a class="btn btn-gold" href="${esc(o.u)}" target="_blank" rel="noopener noreferrer">🔗 ${T('افتح الكتاب الأصلي', 'Open the original')}</a>${o.web ? '' : `<label class="btn" style="cursor:pointer">📥 ${h ? T('استبدل نسختي', 'Replace my copy') : T('أضف نسختي (PDF)', 'Add my copy (PDF)')}<input type="file" accept="application/pdf,.pdf" hidden onchange="ERT_ORIG.add('${o.id}',this)"></label>`}${h ? `<button type="button" class="btn btn-red" onclick="ERT_ORIG.drop('${o.id}')">🗑 ${T('احذف نسختي', 'Delete my copy')}</button>` : ''}<button type="button" class="btn btn-sky" onclick="ERT_LIBRARY.select('${o.at}')">📖 ${T('شرحنا له بالعربي', 'Our own guide to it')}</button></div></div>`; };
  const L = window.ERT_BOOKS.ORIG;
  return `## ${T('1. كيف تضيف كتابًا إلى مكتبتك', '1. How to add a book to your library')}
${T('الكتب هنا هي أدلة الشركات نفسها، وأغلبها بالإنجليزية. زر «افتح الكتاب الأصلي» يفتحه من موقعه. ولتقرأه داخل البرنامج ومن غير إنترنت: افتحه، احفظه عندك من زر التنزيل، ثم اضغط «أضف نسختي».', 'These are the makers’ own manuals, most of them in English. «Open the original» opens the book at its own address. To read it inside the program and without internet: open it, save it with its download button, then press «Add my copy».')}
! ${T('الكتب ملك شركاتها، ولذلك لا ننشر نسخًا منها داخل البرنامج. نسختك تبقى على هذا الجهاز فقط، ولا تدخل في النسخة الاحتياطية.', 'The books belong to their makers, so the program does not publish copies of them. Your copy stays on this device only and is not part of the backup.')}
## ${T('2. كتب برامج المعالجة (PDF)', '2. Manuals of the inversion programs (PDF)')}
${L.filter(o => !o.web).map(card).join('\n')}
## ${T('3. أدلة رسمية على الإنترنت', '3. Official guides on the web')}
${L.filter(o => o.web).map(card).join('\n')}`;
};
