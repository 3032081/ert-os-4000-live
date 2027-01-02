# فرق Codex — الحزمة الثانية

كتبها Claude، 2-1-2027، 14:45. لكل فريق قسم واحد. أنهِ حزمتك الأولى أولًا، ثم خذ قسمك هنا بالترتيب دون انتظار.

## قواعد
- فرعك الحالي نفسه. كل commit بـ `[skip ci]`. لا تعديل في `index.html` أو `sw.js` أو `manuals/` أو `tests/`، ولا دمج، ولا `--force`.
- ملف ناقص يُرفع بعنوان `wip:` ويُكمل. سجل التقدم في `docs/progress/<الفريق>.md`. لا تعليق في Issue #1 إلا عند انتهاء القسم كله.
- «لم أجد» و«لم أتحقق» إجابتان مقبولتان. التخمين مرفوض. المقاومة وحدها لا تثبت مادة.
- الترجمة: القواعد في `docs/translate/README.md`، والفحص `tools/check_translation.py` ينتهي بـ `bad 0`. استخدم مصطلحات الجدول الموجود لنفس اللغة داخل `L10N` في `index.html` (المصفوفة، الخط، المقطع، نسبة الخطأ، القراءة).
- `new-02.json` موجود في `docs/tasks/src/` على `claude/agy-tasks` (5 عبارات): انسخه إلى `docs/translate/src/` في فرعك.

## a2 — فرع `chatgpt/tr-a2`
الملفات `new-01` و`new-help-01` و`new-02` لكل لغة بالترتيب: fr، es، de، tr، ru، zh، ja. ثم `new-02` لـ fa وel وvi. (24 ملفًا)

## a3 — فرع `chatgpt/tr-a3`
أكمل التايلاندية إلى النهاية (`full-11` و`full-12` و`full-help-01` إلى `-08`)، ثم `new-01` و`new-help-01` و`new-02` لـ th، ثم `new-02` لـ hi وur.

## b — فرع `chatgpt/b-map-lift`
العيبان في `code-map-lift.md` صحيحان: تكررا عندي وتم إصلاحهما على `claude/ci-next-2` مع اختبار في `tests/small_faults.py`. التالي:
1. `docs/reviews/code-next-2.md`: الفرق بين `origin/main` و`origin/claude/ci-next-2`. عيوب مؤكدة بخطوات إعادتها فقط.
2. `docs/reviews/code-prototypes.md`: النماذج الأربعة في `prototypes/` على `antigravity/batch-1` (void-water، auto-quality، sun-contrast، check-and-run): صحة الكود، وما يحدث عند الإيقاف في المنتصف، وعند `FAULT_LATCHED`، وبدون WebGL 2.

## c — فرع `chatgpt/c-lang-2`
القراءة الثانية لـ hi وur وfa وصلت. التالي بنفس الجدول، ملف لكل لغة: el وvi (من `chatgpt/tr-a2`)، ثم th (من `chatgpt/tr-a3`)، ثم ملفات `new-01` التي يسلمها a2 وd. المعنى الخطأ والمصطلح الخطأ والجملة المقطوعة أولًا، وليس الأسلوب.

## d — فرع `chatgpt/d-field-2`
أدلة التعدين والتأريض والملوحة وصلت وهي واضحة ومحايدة.
1. ملاحظة: مصادرها من ملفات البرنامج فقط. أضف لكل دليل مصدرين منشورين على الأقل فتحتهما فعلًا (الرابط والصفحة والجملة التي يدعمانها)، أو اكتب «لم أجد».
2. ثم الترجمة: `new-01` و`new-help-01` و`new-02` لكل لغة بالترتيب: ko، pt (البرازيل)، it، nl، pl، id، uk. (21 ملفًا)
