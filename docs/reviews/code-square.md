# G4 — فقدان تقدّم الخط عند الضغط على رقمه بعد الإيقاف المؤقت

**المصدر.** [أزرار اختيار الخط في c894617](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L3214-L3217) بتاريخ 27 ديسمبر 2026. مراجعة دون تعديل التطبيق.

## طريقة التكرار

1. في نسخة اختبار، اختر مسح المربع وابدأ الخط الأول. أوقفه مؤقتاً بعد بعض القراءات وقبل الاكتمال، مثلاً 5 من 13.
2. افتح نافذة المربع واضغط زر L1 نفسه، أو اختر L2 ثم عد إلى L1. لا تضغط إعادة المسح.
3. راقب عداد القراءات. يتراجع من 5 إلى صفر دون تأكيد. بعد دورتين من [الحفظ الدوري](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L7851-L7854) يصبح المؤشر صفراً في سجل الجلسة الحالية ونسخته السابقة أيضاً.

**الأثر.** قد يضطر المستخدم إلى إعادة الجزء الممسوح من الخط الموقوف. لا يدل الاختبار على تلف الخطوط المكتملة المحفوظة أو الملفات المستقلة. 

**السبب.** يمنع حارس الزر الانتقال أثناء التشغيل أو عند اكتمال الخط قبل حفظه. بعد الإيقاف الجزئي لا يتحقق أي شرط. تستدعي [gridGoto](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L2922-L2929) إعادة البناء مع تفعيل `_gridKeep`، فيتجاوز [rebuildSurvey](https://github.com/3032081/ert-os-4000-live/blob/c89461794be1f6c653aab4db846627a07026749e/index.html#L3905-L3913) حفظ العمل غير المكتمل ويصفّر المؤشر. لا يُستعاد المؤشر إلا إذا كان الخط محفوظاً بالكامل.

**مقترح للمراجعة.** عند اختيار الخط الحالي لا تستدعِ إعادة البناء. قبل تغيير خط موقوف جزئياً، امنع التنقل مع إتاحة الاستئناف أو التخلي الصريح عن التقدم. طبّق الحارس على أزرار التنقل اليدوي حتى لا تعطل استعادة الجلسات أو الانتقال التلقائي بعد الحفظ. يجب أن تبقى القراءة الخامسة محفوظة حتى بعد دورتي الحفظ.

## اختبار قابل للتكرار

شُغّل على Node.js 24.24.0. احفظ المقتطف بجوار نسخة الإصدار المحدد من `index.html` باسم `square.cjs` ثم شغّل `node square.cjs`. استخدم الاختبار دوال الإيقاف والتنقل وإعادة البناء والحفظ الأصلية ونص الزر، مع هندسة اختبار اصطناعية وتخزين في الذاكرة وبدائل للرسم وعناصر الصفحة. استدعى دالة الحفظ الدوري مرتين مباشرة بدلاً من انتظار المؤقت. لم يُختبر العرض على المتصفح أو التخزين الفعلي للجهاز. تشير الاختبارات إلى السلوك الحالي قبل إصلاحه.

```js
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict')
const rows=fs.readFileSync('index.html','utf8').split('\n')
const src=[[2916,2917],[2922,2929],[3269,3269],[3819,3829],[3905,3978],[7615,7638]]
 .map(([a,b])=>rows.slice(a-1,b).join('\n')).join('\n')
const handler=rows[3215].match(/onclick="([^"]+)"/)[1]
for(const [mode,path,expected] of [
 ['paused',[0],0],['paused',[1,0],0],['paused',[],5],
 ['running',[1],5],['complete',[1],13]
]){
 const mem=new Map(), noop=()=>{}, obj=()=>({}), warnings=[]
 const S={count:16,grid:{on:true,n:3,cur:0,lines:[],gap:5},scanning:true,
   readings:Array(13).fill({}),scanIdx:mode==='complete'?13:5,unsaved:true,
   tonMs:1000,stacks:1,targetDepthM:20}
 const ctx=vm.createContext({S,_restoring:false,curLayerKey:'demo',
  getCurrentClockParts:obj,lineShape:obj,viewState:obj,serializeElectrodes:()=>[],
  showAutosave:noop,userKey:x=>x,localStorage:{getItem:k=>mem.get(k),setItem:(k,v)=>mem.set(k,v)},
  document:{getElementById:()=>({value:'16'})},setStatus:s=>warnings.push(s),
  spM:()=>5,effDepth:()=>20,evalSubsurface:()=>100,arrTerms:()=>[[1,1]],
  arrayQuads:()=>Array.from({length:13},(_,i)=>({a:i+1,b:i+4,m:i+2,n:i+3,x:i+1.5,z:.52})),
  syncScanBtns:noop,openModal:noop,buildBentLine:noop,updateTiming:noop,
  updateDepthUI:noop,updateQualityBar:noop,drawAllMapLayers:noop,
  drawMiniSection:noop,refreshTomoViews:noop,stashUnsaved:()=>assert.fail('stash')})
 vm.runInContext(src,ctx)
 if(mode==='paused')ctx.pauseSurveyScan()
 if(mode==='complete')S.scanning=false
 for(const i of path)vm.runInContext('(function(){'+handler.replace('${i}',String(i))+'})()',ctx)
 ctx.saveLastSession();ctx.saveLastSession()
 const prev=JSON.parse(mem.get('ert_os_last_session_v1_prev'))
 const state=[S.grid.cur,S.scanIdx,ctx.getLastSession().scanIdx,prev.scanIdx]
 assert.deepEqual(state,[0,expected,expected,expected])
 console.log(mode,path,state,warnings)
}
```
