// ERT PRO AI 4000 — the references booklet: every source, the part of it that was used, where that part is in the program, and its link.
// Add a source here when a number, an equation or a file format is taken from it. `read` says honestly what was read:
//   part = the named part was read; abstract = only the abstract; named = the books name it, its text was not read; tool = part of the program
// at:[booklet id, chapter] gives the button to that chapter. A link must be opened once before it is added. No text is copied from a source.
window.ERT_BOOKS = window.ERT_BOOKS || {};
window.ERT_BOOKS.REFS = [
  { g:['المصفوفات والعمق والحساسية', 'Arrays, depth and sensitivity'], list:[
    { t:'Tutorial: 2-D and 3-D electrical imaging surveys', by:'M.H. Loke', y:'2015', read:'part', u:'https://www.geomatrix.co.uk/cms/resources/downloads/dc-resistivity-notes-2015.pdf',
      p:['الجدول 2.1، والأقسام 2.4 و2.5', 'Table 2.1, sections 2.4 and 2.5'],
      w:['جدول المعامل K والعمق المتوسط لكل المصفوفات، وخرائط الحساسية، وقواعد القطب البعيد.', 'The table of K and median depth of every array, the sensitivity maps, and the rules for remote electrodes.'], at:['arrays', 3] },
    { t:'A modified pseudosection for resistivity and IP', by:'L.S. Edwards', y:'1977', in:'Geophysics 42(5), 1020–1036', read:'abstract', u:'https://scilit.com/publications/b278dff00535c6fe4e2c68461a2dbdb5',
      p:['تعريف العمق المتوسط. جدول الأعماق أُخذ عن Loke (2015).', 'The definition of median depth. Its table of depths was taken through Loke (2015).'],
      w:['عمق كل قراءة في الشاشة والتقرير والملفات.', 'The depth of every reading on the screen, in the report and in the files.'], at:['arrays', 2] },
    { t:'Depth of investigation of collinear symmetrical four-electrode arrays', by:'R.D. Barker', y:'1989', in:'Geophysics 54(8), 1031–1037', read:'abstract', u:'https://scilit.com/publications/7b38e1df28dd6c56005843d5afcb1ebc',
      p:['الملخص: لماذا يُستخدم العمق المتوسط', 'The abstract: why the median depth is used'],
      w:['شرح اختيار العمق المتوسط في كتاب المصفوفات.', 'The explanation of the choice of median depth in the arrays book.'], at:['arrays', 2] },
    { t:'Depth of investigation in direct current methods', by:'A. Roy, A. Apparao', y:'1971', in:'Geophysics 36(5), 943–959', read:'abstract', u:'https://scilit.com/publications/1bcd9165573353d1803c4b050129e194',
      p:['الملخص: تعريف أقدم للعمق، من الطبقة ذات أكبر مساهمة', 'The abstract: an older definition of depth, from the layer that contributes most'],
      w:['خلفية دالة الحساسية. البرنامج لا يحسب العمق بهذا التعريف.', 'Background of the sensitivity function. The program does not use this definition for depth.'], at:['arrays', 2] },
    { t:'Multiple-gradient array measurements for multichannel 2D resistivity imaging', by:'T. Dahlin, B. Zhou', y:'2006', in:'Near Surface Geophysics 4(2), 113–123', read:'part', u:'https://lup.lub.lu.se/search/files/2863845/1290347.pdf',
      p:['الجدول 1', 'Table 1'],
      w:['أعماق مصفوفة Multi-Gradient ومعاملها، وعليها اختُبر البرنامج.', 'Depths and factors of the Multi-Gradient array; the program is tested against them.'], at:['arrays', 10] },
    { t:'The 3D DC sensitivity for surface and subsurface sources', by:'K. Spitzer', y:'1998', in:'EMTF', read:'part', u:'https://gfzpublic.gfz-potsdam.de/pubman/item/item_5007958/component/file_5008038/EMTF_1998_NeustadtWeinstrasse_30_Spitzer.pdf',
      p:['شكل معادلة الحساسية ومعنى الإشارة السالبة', 'The form of the sensitivity equation and the meaning of a negative sign'],
      w:['خريطة الحساسية لكل مصفوفة.', 'The sensitivity map of every array.'], at:['arrays', 5] },
    { t:'Use of a square-array direct-current resistivity method to detect fractures in crystalline bedrock in New Hampshire', by:'J.W. Lane, F.P. Haeni, W.M. Watson (USGS)', y:'', read:'part', u:'https://water.usgs.gov/ogw/bgas/square/',
      p:['وصف المصفوفة المربعة. معادلة K فيها صورة لم تُقرأ، فاشتُقت في المشروع.', 'The description of the square array. Its K equation is a picture that could not be read, so it was derived in this project.'],
      w:['شرح Square Array. البرنامج يشرحها ولا يعرضها للمسح.', 'The explanation of the Square Array. The program explains it and does not offer it for a scan.'], at:['arrays', 14] } ] },
  { g:['القوانين والصخور', 'Laws and rocks'], list:[
    { t:'The electrical resistivity log as an aid in determining some reservoir characteristics', by:'G.E. Archie', y:'1942', read:'named', u:'https://personal.ems.psu.edu/~radovic/EME590_Archie_1942.pdf',
      p:['علاقة المقاومة بالمسامية والتشبع في صخر بلا طين', 'How resistivity depends on porosity and saturation in rock without clay'],
      w:['قانون Archie في كتاب القوانين. شرح فقط، ولا يدخل في حساب القراءات.', 'Archie’s law in the book of laws. Explanation only; it is not used in the readings.'], at:['laws', 1] },
    { t:'Electrical conductivities in oil-bearing shaly sands', by:'M.H. Waxman, L.J.M. Smits', y:'1968', in:'SPE Journal 8, 107–122', read:'named', u:'https://onemine.org/documents/logging-and-log-interpretation-electrical-conductivities-in-oil-bearing-shaly-sands',
      p:['تصحيح قانون Archie عند وجود الطين', 'The correction of Archie’s law when clay is present'],
      w:['نموذج Waxman-Smits في كتاب القوانين. شرح فقط.', 'The Waxman-Smits model in the book of laws. Explanation only.'], at:['laws', 1] } ] },
  { g:['ملفات التصدير وبرامج التحليل', 'Export files and analysis programs'], list:[
    { t:'RES2DINV manual', by:'Seequent', y:'2025', read:'part', u:'https://help.seequent.com/ResXDinv/en-GB/Content/Resources/DownloadableAssets/Res2DInv_Manual.pdf',
      p:['القسم 7.2: صيغة المصفوفة العامة، رقم 11', 'Section 7.2: general array format, number 11'],
      w:['ملف `02_RES2DINV`. لم يُجرب بعد فتحه في البرنامج نفسه.', 'The file `02_RES2DINV`. Opening it in the program itself has not been tried yet.'], at:['res2dinv_manual', 1] },
    { t:'RES3DINVx64 manual', by:'Seequent', y:'', read:'part', u:'https://help.seequent.com/ResXDinv/en-GB/Content/Resources/DownloadableAssets/Res3dinvx64.pdf',
      p:['القسم 7.1.1: شبكة المسح المنتظمة والمصفوفة رقم 11', 'Section 7.1.1: uniform survey grid and array number 11'],
      w:['ملف `03_RES3DINV` لمسح المربع. لم يُجرب بعد فتحه في البرنامج نفسه.', 'The file `03_RES3DINV` of the square survey. Opening it in the program itself has not been tried yet.'], at:['res3dinv_manual', 1] },
    { t:'Surfer help: Data Files', by:'Golden Software', y:'', read:'part', u:'https://surferhelp.goldensoftware.com/wtopics/wks_data_files.htm',
      p:['شكل ملف الأعمدة وسطر العناوين الأول', 'The layout of a column file and its first header row'],
      w:['ملف `04_Surfer`. لم يُجرب بعد فتحه في البرنامج نفسه.', 'The file `04_Surfer`. Opening it in the program itself has not been tried yet.'], at:['surfer_manual', 1] },
    { t:'OGC KML 2.2', by:'Open Geospatial Consortium', y:'2008', read:'named', u:'https://www.ogc.org/standard/kml/',
      p:['المواصفة الرسمية لملفات KML', 'The official standard of KML files'],
      w:['ملف `05_GoogleMaps_Earth` وتصدير الأماكن المحفوظة.', 'The file `05_GoogleMaps_Earth` and the export of saved places.'], at:['gis_earth_manual', 1] },
    { t:'pyGIMLi', by:'gimli-org', y:'', read:'named', u:'https://github.com/gimli-org/pyGIMLi',
      p:['مكتبة مجانية للنمذجة والعكس بلغة Python', 'A free Python library for modelling and inversion'],
      w:['مقترحة في كتاب التحليل لحساب العكس خارج البرنامج.', 'Suggested in the analysis catalogue for inversion outside the program.'], at:['gis_earth_manual', 2] },
    { t:'ResIPy, an intuitive open source software for complex geoelectrical inversion/modeling', by:'G. Blanchy et al.', y:'2020', in:'Computers & Geosciences 137, 104423', read:'named', u:'https://eprints.lancs.ac.uk/id/eprint/141169',
      p:['برنامج مجاني بنوافذ لعكس بيانات المقاومة', 'A free program with windows for the inversion of resistivity data'],
      w:['مقترح في كتاب التحليل لحساب العكس خارج البرنامج.', 'Suggested in the analysis catalogue for inversion outside the program.'], at:['gis_earth_manual', 2] } ] },
  { g:['الجهاز والاتصال', 'Instrument and links'], list:[
    { t:'AD7124-4: 4-channel, 24-bit sigma-delta ADC', by:'Analog Devices', y:'', read:'named', u:'https://www.analog.com/en/products/ad7124-4.html',
      p:['صفحة القطعة وورقة بياناتها', 'The page of the part and its data sheet'],
      w:['المحول الرقمي المرشح للجهاز. مرشح فقط، ولم يُعتمد.', 'The candidate digital converter of the instrument. A candidate only, not approved.'], at:['hardware', 1] },
    { t:'Modbus specifications', by:'Modbus Organization', y:'', read:'named', u:'https://modbus.org/modbus-specifications',
      p:['مواصفة البروتوكول ودليل الخط التسلسلي', 'The protocol specification and the serial line guide'],
      w:['قناة RS485 في نافذة الميكروكنترولر، للقراءة فقط.', 'The RS485 channel of the microcontroller window, read only.'], at:['comms', 2] } ] },
  { g:['مكونات داخل البرنامج', 'Parts inside the program'], list:[
    { t:'MapLibre GL JS 4.7.1', by:'MapLibre', y:'', read:'tool', u:'https://github.com/maplibre/maplibre-gl-js', p:['المكتبة كاملة، رخصة BSD', 'The whole library, BSD licence'], w:['عرض الخريطة وتدويرها وإمالتها.', 'Showing, turning and tilting the map.'] },
    { t:'OpenFreeMap', by:'OpenFreeMap / OpenStreetMap', y:'', read:'tool', u:'https://openfreemap.org/', p:['بيانات المباني', 'Building data'], w:['المباني ثلاثية الأبعاد على الخريطة.', 'The 3D buildings on the map.'] },
    { t:'qrcode-generator 2.0.4', by:'Kazuhiko Arase', y:'', read:'tool', u:'https://github.com/kazuhikoarase/qrcode-generator', p:['المكتبة كاملة، رخصة MIT', 'The whole library, MIT licence'], w:['رمز QR في التقرير.', 'The QR code of the report.'] },
    { t:'d3-celestial', by:'Olaf Frohn', y:'2015', read:'tool', u:'https://github.com/ofrohn/d3-celestial', p:['مواقع النجوم وسطوعها، رخصة BSD', 'Positions and brightness of the stars, BSD licence'], w:['السماء الحقيقية في شاشة الفتح.', 'The real sky of the opening page.'] } ] },
  { g:['مصطلحات اللغات', 'Terms of the languages'], list:[
    { t:'O metodach geofizycznych w praktyce I: Katalog metod geofizycznych', by:'G. Pacanowski, E. Majer (PIG-PIB)', y:'2022', read:'part', u:'https://www.pgi.gov.pl/docman-tree-all/geologia-inzynierska/polecane-publikacje/10827-2-katalog-metod-geofizycznych/file.html',
      p:['أسماء الطرق الجيوفيزيائية بالبولندية', 'Polish names of the geophysical methods'], w:['مراجعة مصطلحات الشاشات البولندية.', 'Checking the terms of the Polish screens.'] },
    { t:'Techniki pomiarowe metody elektrooporowej', by:'B. Pasierb', y:'', read:'part', u:'https://ejournals.eu/pliki_artykulu_czasopisma/pelny_tekst/ff48cb3e-ad36-4c85-bda4-5cced9942cf5/pobierz',
      p:['مصطلحات القياس والمصفوفات بالبولندية', 'Polish terms of measuring and of arrays'], w:['مراجعة مصطلحات الشاشات البولندية.', 'Checking the terms of the Polish screens.'] } ] }
];
window.ERT_BOOKS.references = ({ T, isAr }) => {
  const i = isAr() ? 0 : 1, esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'), code = s => esc(s).replace(/`([^`]+)`/g, '<code dir="ltr">$1</code>');
  const READ = { part:['✅ قُرئ الجزء المذكور', '✅ The part named was read'], abstract:['📄 قُرئ الملخص فقط', '📄 Only the abstract was read'], named:['📌 مرجع للقراءة، ولم يُراجع نصه كاملًا', '📌 For further reading; its full text was not checked'], tool:['⚙️ مستخدم داخل البرنامج', '⚙️ Used inside the program'] };
  let n = 0;
  const card = r => `@<div class="lib-ref"><p class="lib-ref-t"><b>${++n}.</b> <bdi dir="ltr">${esc(r.t)}</bdi></p><p class="lib-ref-by"><bdi dir="ltr">${esc([r.by, r.y, r.in].filter(Boolean).join(' · '))}</bdi></p><p><b>${T('الجزء الذي يخصنا', 'The part we use')}:</b> ${code(r.p[i])}</p><p><b>${T('مكانه في مشروعنا', 'Where it is in our project')}:</b> ${code(r.w[i])}</p><p class="lib-ref-r">${READ[r.read][i]}</p><div class="lib-ref-go"><a class="btn btn-gold" href="${esc(r.u)}" target="_blank" rel="noopener noreferrer">🔗 ${T('افتح المرجع', 'Open the reference')}</a>${r.at ? `<button type="button" class="btn btn-sky" onclick="ERT_LIBRARY.go('${r.at[0]}',${r.at[1]})">📖 ${T('افتح مكانه في كتبنا', 'Open its place in our books')}</button>` : ''}</div><p class="lib-ref-u" dir="ltr">${esc(r.u)}</p></div>`;
  return window.ERT_BOOKS.REFS.map((s, k) => `## ${k + 1}. ${s.g[i]}\n${k ? '' : T('لكل مرجع: الجزء الذي استخدمناه منه، ومكانه في البرنامج، وزر يفتحه. فتح المراجع يحتاج إلى الإنترنت.', 'Each reference shows the part we used, its place in the program, and a button that opens it. Opening a reference needs the internet.')}\n${s.list.map(card).join('\n')}`).join('\n');
};
