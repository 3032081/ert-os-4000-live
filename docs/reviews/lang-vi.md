# مراجعة الترجمة الفيتنامية — G3، البند 31

المصدر `main@5a8976a`. [النطاق في قائمة التكليفات](https://github.com/3032081/ert-os-4000-live/issues/1#issuecomment-8104402602).

## نتيجة المراجعة

في ملخص المقطع المحسوب، تُفهم الجملتان الآتيتان على أنهما تقارنان الأجسام بالتربة في العموم. المقارنة في التطبيق تخص المقاومية الكهربائية للأجسام ومقاومية الوسط المحيط عند مستوى العمق نفسه. تظهر أهمية ذلك في الرسالة الثانية لأن «اختلاف بمقدار الضعف» يحتاج إلى تحديد الكمية التي تُقارن.

| المفتاح | الترجمة الحالية | الصياغة المقترحة |
|---|---|---|
| [Bodies in the calculated section that differ from the ground beside them: {}.](https://github.com/3032081/ert-os-4000-live/blob/5a8976ae1d3b6c42186a3cdf3559a682b91b1231/index.html#L41536) | Số vật thể trong mặt cắt tính được khác với đất bên cạnh: {}. | Số vật thể trong mặt cắt tính được có điện trở suất khác với môi trường xung quanh: {}. |
| [No body in the calculated section differs twofold or more from the ground beside it. This does not mean the ground is empty: a small or deep body may not show.](https://github.com/3032081/ert-os-4000-live/blob/5a8976ae1d3b6c42186a3cdf3559a682b91b1231/index.html#L41537) | Không có vật thể nào trong mặt cắt tính được khác đất bên cạnh từ hai lần trở lên. Điều này không có nghĩa là đất trống: vật thể nhỏ hoặc sâu có thể không hiện ra. | Không phát hiện vật thể nào trong mặt cắt tính được có điện trở suất ít nhất gấp đôi hoặc không quá một nửa điện trở suất của môi trường xung quanh. Điều này không có nghĩa là dưới đất không có vật thể: vật thể nhỏ hoặc nằm sâu có thể không hiện ra. |

[المصدر البرمجي](https://github.com/3032081/ert-os-4000-live/blob/5a8976ae1d3b6c42186a3cdf3559a682b91b1231/index.html#L4236) يقارن `rho` بالوسيط الأفقي عند العمق نفسه ويقبل فرقًا لوغاريتميًا مطلقًا يبدأ من `ln(2)`. لذلك يطابق المقترح الحالتين: الضعف أو أكثر، والنصف أو أقل. و[المصطلح الفيتنامي «điện trở suất» مستخدم في المقياس نفسه](https://github.com/3032081/ert-os-4000-live/blob/5a8976ae1d3b6c42186a3cdf3559a682b91b1231/index.html#L43392).

## التحقق

- فُحصت بنية 2108 مدخلات في `OTHER.vi`. لم يظهر تكرار مفاتيح أو اختلاف في عدد علامات الاستبدال عن المفاتيح الإنجليزية.
- النصان يطابقان ما كان في `claude/ready-20@4f49f21`. حُفظت علامة الاستبدال في المقترح الأول.
- المراجعة نصية. تعذّر تشغيل Chromium، فلم يُختبر ظهور ملخص المقطع في المتصفح أو الإقلاع أو العرض على الهاتف والكمبيوتر. لم يُختبر الحفظ والاستعادة، ولم يراجع المقترحين متحدث فيتنامي.
