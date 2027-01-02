# أداة مقارنة صور الشاشات بين فرعين — `tools/shots_compare/` (البند 18)

أداة بأمر واحد تلتقط صور الشاشات الأساسية (`splash`, `map_3d`, `black_3d`, `ground_3d`, `map_2d`, `settings_home`, `grid`, `tomo`) لفرعين من Git داخل `git worktree` مؤقت (يُنظَّف تلقائيًا بعد الانتهاء)، وتحسب نسبة الفرق بالبكسل وتُنشئ خريطة فرق (`*_diff.png`) وصفحة مقارنة مستقلة `index.html` تعمل دون إنترنت.

## المتطلبات
- Python 3.12 (المكتبة القياسية فقط `zlib`/`struct` — لا تحتاج Pillow) + `playwright` + `git`.

## التشغيل بأمر واحد
```bash
python3 tools/shots_compare/compare.py origin/main origin/claude/ci-map-lift --out /tmp/ert-compare
```

## المخرجات داخل مجلد `--out`
- `index.html`: صفحة مقارنة عربية قبل / بعد / خريطة الفرق مع جدول نسبة التغير لكل شاشة.
- `summary.json`: ملخص رقمي بنسب الاختلاف.
- `<screen>_before.png`, `<screen>_after.png`, `<screen>_diff.png`.
