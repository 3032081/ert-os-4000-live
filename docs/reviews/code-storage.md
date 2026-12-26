# G4 — حفظ المسوح عند بلوغ حد الملفات

مراجعة 26 ديسمبر 2026 على [المصدر المثبت](https://github.com/3032081/ert-os-4000-live/blob/01773e979d5a3f63c257a5e8c98bbb2e8d1d837c/index.html#L3273-L3285). النطاق هو الاحتفاظ بالملفات أثناء تصفير مسح أحادي الخط. لم يُعدّل الكود.

## عيب قابل للتكرار — إزالة ملف يدوي دون تحذير

عند امتلاء قائمة المحفوظات بثلاثين مسحاً مسمّى، يمكن لتصفير مسح غير محفوظ إسقاط أقدم مسح مسمّى من القائمة المحلية دون تحذير. لم يُختبر استرداد الملف من نسخة خارجية.

1. في بيئة اختبار ببيانات وهمية، ابدأ بقائمة تضم ثلاثين مسحاً مسمّى ولا تضم أي نسخة تلقائية.
2. اترك مسحاً أحادي الخط في الجلسة الأخيرة مع خمس قراءات وحالة غير محفوظة.
3. استدعِ [تصفير المسح](https://github.com/3032081/ert-os-4000-live/blob/01773e979d5a3f63c257a5e8c98bbb2e8d1d837c/index.html#L3819-L3825) واقرأ قائمة الملفات مجدداً.
4. بقيت ثلاثون خانة. احتلت النسخة التلقائية الجديدة المقدمة واختفى أقدم مسح مسمّى. الرسالة الوحيدة في هذا المسار كانت «تم تصفير المسح — جاهز لبدء مسح جديد».

تضع `stashUnsaved` النسخة التلقائية في الموضع صفر. تتوقف حلقة `storeFiles` في السطر 3276 عند الصفر ويختار الشرط `i > 0` آخر عنصر للحذف، رغم أن العنصر الأول هو النسخة التلقائية الوحيدة.

| الحالة قبل التصفير | المحذوف فعلياً | الحجم بعد التصفير |
|---|---|---|
| 29 مسحاً مسمّى | لا شيء | 30 |
| 30 مسحاً مسمّى | أقدم مسح مسمّى N1 | 30 |
| 29 مسحاً مسمّى ونسخة تلقائية قديمة | النسخة التلقائية القديمة | 30 |

**مقترح للموافقة** عند امتلاء القائمة بملفات مسمّاة فقط، احتفظ بالجلسة غير المحفوظة وأوقف التصفير حتى يختار المستخدم تصدير ملف أو إخلاء مكان. تعديل شرط الفهرس وحده قد يُسقط النسخة الجديدة ثم يسجل نجاحاً زائفاً. معيار القبول هو بقاء المسوح الثلاثين والعمل الجاري قابلين للاسترجاع عند الإلغاء، مع استمرار نجاح حالتي المقارنة.

## إعادة الاختبار

شُغّل الاختبار على Node.js 24.24.0 باستخدام الدوال الأصلية من المصدر المثبت وتخزين في الذاكرة وبدائل لدوال العرض وتنظيف النص وتسمية الملف. الاختبار مستقل عن الحسابات وبيانات الجهاز. لم يُختبر ظهور أي تحذير في واجهة تسبق استدعاء الدالة أو تشغيل المتصفح أو الإقلاع أو الترجمة. احفظ المقتطف باسم `reproduce.cjs` في مجلد مع نسخة `index.html` المثبتة وشغّل `node reproduce.cjs`.

```js
const fs=require('node:fs'),vm=require('node:vm')
const lines=fs.readFileSync('index.html','utf8').split('\n')
const src=[[3273,3285],[3819,3825],[7441,7445]].map(([a,b])=>lines.slice(a-1,b).join('\n')).join('\n')+'\n'+lines.find(l=>l.startsWith('function getSavedFiles('))
for(const [n,k] of [[29,0],[30,0],[29,1]]){
 const mem=new Map(), noop=()=>{}, alerts=[]
 const localStorage={getItem:k=>mem.get(k),setItem:(k,v)=>mem.set(k,v)}
 const list=Array.from({length:n},(_,i)=>({name:'N'+(n-i)}))
 if(k)list.unshift({name:'OLD',autoCopy:true})
 localStorage.setItem('ert_os_saved_files_v1',JSON.stringify(list))
 localStorage.setItem('ert_os_last_session_v1',JSON.stringify({count:16,spacingVal:5,unit:'m',scanIdx:5,unsaved:true}))
 const ctx={localStorage,S:{grid:{on:false},unsaved:true},_restoring:false,cleanTxt:x=>x,userKey:x=>x,stampFileName:()=>'NEW',setStatus:m=>alerts.push(m),syncScanBtns:noop,updateQualityBar:noop,drawAllMapLayers:noop,drawMiniSection:noop,refreshTomoViews:noop}
 const out=vm.runInNewContext(src+'\nresetSurveyScan();getSavedFiles()',ctx)
 console.log({n,k,after:out.length,removed:list.filter(f=>!out.some(a=>a.name===f.name)).map(f=>f.name),newest:out[0].name,alerts})
}
```
