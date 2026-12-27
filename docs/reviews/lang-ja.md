# G3 — مراجعة اليابانية، البند 7

راجعت قراءة ثانية لجدول اليابانية المدمج على [نسخة المصدر](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L24165-L26231). المصطلح 接地抵抗 يُستخدم لمقاومة التأريض. في مواضع Rc المقصود في المفتاح هو مقاومة تلامس القطب، لذا يقترح توحيدها إلى 接触抵抗.

| المصدر | المفتاح | الحالي | المقترح | السبب |
|---|---|---|---|---|
|[24673](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L24673)|⚡ Checking electrode contact resistance on the map...|⚡ 地図上で電極の接地抵抗を確認中...|⚡ 地図上で電極の接触抵抗を確認中...|تمييز مقاومة التلامس عند القطب عن مقاومة التأريض|
|[24742](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L24742)|⚡ Electrode contact resistance check|⚡ 電極の接地抵抗の確認|⚡ 電極の接触抵抗の確認|توحيد مصطلح شاشة الفحص|
|[24908](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L24908)|Contact resistance|接地抵抗|接触抵抗|توحيد عنوان المؤشر|
|[25757](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L25757)|Electrode contact resistance (kΩ)|電極の接地抵抗 (kΩ)|電極の接触抵抗 (kΩ)|توحيد اسم الكمية والمحافظة على الوحدة|
|[25337](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L25337)|⚠️ Imported readings, not verified — an apparent section, not a final interpretation|⚠️ 取り込んだ測定値は未検証です — 見かけ断面であり、最終的な解釈ではありません|⚠️ インポートした測定値は未検証です — 見掛け比抵抗の断面であり、最終的な解釈ではありません|تحديد أن المعروض مقطع للمقاومية الظاهرية|
|[25912](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L25912)|Reciprocal QC|Reciprocal QC|相反測定による品質管理（Reciprocal QC）|شرح اسم ضبط الجودة بالقياس المتبادل|

فحصت 2066 مفتاحًا. كلها فريدة. عدد عناصر الاستبدال {} مطابق في جميع المفاتيح والقيم. القيم الفارغة 0. اقتراحات تحريرية في جدول المراجعة. لم أختبر عرض اليابانية في الواجهة أو الإقلاع أو الحفظ والاسترجاع.
