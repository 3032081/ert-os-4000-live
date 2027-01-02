# مراجعة ملاحظة Claude ع1 — التكرار وجودة الفحص

هذه مراجعة للقراءة من `main@48e6a3fc03203ac9be6324da32427cac424eac9d` فقط؛ لم أعدّل `index.html`.

## عدد التكرار الفعلي

في `index.html` القيمة الافتراضية هي:

```js
S.tonMs = 1000;
S.stacks = 2;
```

وعند تحديث الإعداد يقرأ البرنامج قيمة `selStacks`، أو يرجع إلى 2 إذا لم تكن قيمة صالحة:

```js
S.stacks = parseInt(document.getElementById('selStacks').value, 10) || 2;
```

وزمن الدورة لكل قراءة محسوب كما يلي، مع `toffMs = 0.5 × tonMs`:

```js
perReadingSec = ((2 * S.tonMs + 2 * toffMs) * S.stacks) / 1000
```

إذًا التكرار ليس رقمًا ثابتًا مستقلًا عن الإعداد؛ الافتراضي المسجل هو 2، والقيمة الفعلية هي قيمة عنصر `selStacks`.

## معادلة جودة الفحص كما هي

الدالة `updateQualityBar()` تحسب لكل قراءة نشطة:

```js
relPct = (rho - pred) / max(1, rho) × 100
RMS = sqrt(sum(relPct²) / sample.length)
poor = count(rc > 5) / max(1, electrode_count)
matrixBonus = (arr === 'full_matrix') ? 2 : 0
quality = clamp(round(98 + matrixBonus - 2.6 × RMS - 35 × poor), 45, 99)
```

وحالة عدم وجود نموذج متنبأ به (`pred`) تمنع عرض الجودة وتعرض شرطة. هذه الدرجة مؤشر تشغيلي خاص بالبرنامج، وليست احتمال صحة أو اعتمادًا إحصائيًا.

## المقارنة بالمصادر

- Herring et al. (2023), *Best practices for using electrical resistivity tomography to investigate permafrost*, DOI 10.1002/ppp.2207، يذكر التكرار/التكديس كممارسة لتحسين قابلية الإعادة، لا حدًا عالميًا ثابتًا للجودة: https://mediatum.ub.tum.de/doc/1836548/document.pdf#page=6
- Singha et al. (2023), *Electrical Imaging for Hydrogeology*, DOI 10.21083/978-1-77470-011-2، يناقش جودة البيانات والمعكوس وحدود المؤشرات، ولا يثبت معادلة البرنامج الخاصة: https://clu-in.org/download/technology/geophysical_methods/ert/electrical-imaging-for-hydrogeology.pdf#page=30

النتيجة: القراءة الفعلية لـ `S.stacks` ومعادلة الجودة أُدرجتا كما هما، مع إبقاء حدودهما واضحة. لم يُشغّل جهاز ولم تُدعَ معايرة ميدانية.
