# قياس 128 قطبًا و33 خطًا

عند 8709e23 اكتمل حفظ 33 من 33 خطًا في محاكاة dipole. استغرقت العينة 9896.5 ملي ثانية بما فيها رسم ثلاث زوايا. هذه أزمنة ذاتية تقديرية لأكثر عشر دوال مسماة استهلاكًا للوقت في index.html، وليست زمن الاستدعاء الواحد.

| الدالة | السطر | ملي ثانية |
|---|---:|---:|
| segFit | 6943 | 978.563 |
| pushQuad | 6442 | 520.731 |
| drawFieldSide | 3206 | 464.509 |
| rebuildSurvey | 6405 | 439.045 |
| orderReadings | 6396 | 287.243 |
| r | 6398 | 260.658 |
| drawGrid3D | 5523 | 157.730 |
| drawBlackGridCanvas | 3595 | 143.330 |
| tx | 61749 | 134.845 |
| prepCanvas | 7595 | 117.107 |

## إعادة القياس

شغّل النص من جذر المستودع باستخدام Python وPlaywright على Linux. استخدمت Chromium 156.0.8078.79. يجمع النص الفواصل الزمنية لعينات المعالج عند الدالة الحالية بالميكروثانية. اقسم على 1000 للحصول على الجدول. يتجاوز الاختبار انتظار النبضات عمدًا. جرت اختبارات أخرى بالتزامن، لذا أعد القياس منفردًا قبل اتخاذ قرار تحسين. ابدأ بفحص عدد استدعاءات segFit أثناء الحفظ.

```python
from playwright.sync_api import sync_playwright
import http.server as h, threading, collections
server=h.ThreadingHTTPServer(('127.0.0.1',0),h.SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium')
 p=b.new_page(viewport=dict(width=1366,height=768))
 url='http://127.0.0.1:%s/index.html'%server.server_port
 p.route('**/*',lambda r:r.continue_() if r.request.url==url else r.abort())
 p.on('pageerror',lambda e: print(str(e)[:120]))
 p.goto(url,wait_until='domcontentloaded',timeout=120000)
 print(b.version,p.title())
 p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'",timeout=90000)
 p.evaluate("applySplashPreset('void');enterApp('new_gps');HELP.set({on:false});selCount.value=128;selArray.value='dipole';rebuildSurvey(false);gridApply('on',true);gridApply('n',33)")
 c=p.context.new_cdp_session(p)
 c.send('Profiler.enable');c.send('Profiler.setSamplingInterval',{'interval':1000});c.send('Profiler.start')
 print(p.evaluate("""()=>{let t=performance.now(),g=S.grid;for(let i=0;i<g.n;i++){gridGoto(i);S.electrodes.forEach(e=>e.checked=true);S.scanIdx=S.readings.length;gridSaveLine()}const canvas=document.createElement('canvas');canvas.width=900;canvas.height=500;for(let ry of [-1,0,1])drawGrid3D(canvas.getContext('2d'),900,500,{...g,view:'cut',ry,rx:.5,cx:0,cy:0,cz:0,pt:null,keep:true});return [S.count,g.n,gridDone(),S.arr,performance.now()-t]}"""))
 a=c.send('Profiler.stop')['profile'];nodes={n['id']:n['callFrame'] for n in a['nodes']};cost=collections.Counter()
 for i,d in zip(a['samples'],a['timeDeltas']):
  f=nodes[i]
  if f['url']==url and f['functionName']: cost[f['functionName'],f['lineNumber']+1]+=d
 print(cost.most_common(10))
```
