# قياس أداء مربع 33 خطًا و128 قطبًا

شغّلت محاكاة Full Matrix على 8709e23 في Chromium 156.0.8078.79 على Linux، بنافذة 1366×768. سجّل التطبيق 33 خطًا و227205 قراءات. استغرقت حلقة حفظ الخطوط 22912.6 مللي ثانية بتوقيت performance.now. يشمل ملف المعالج أيضًا إعداد المربع وإعادة بناء المسح قبل الحلقة والفترة القصيرة حتى إيقاف أخذ العينات. لا يشمل فتح البرنامج أو تصدير ZIP.

| الترتيب | الدالة | السطر في index.html | الزمن الذاتي التقديري بالمللي ثانية |
|---:|---|---:|---:|
| 1 | pushQuad | 6442 | 2459.8 |
| 2 | r داخل orderReadings | 6398 | 1335.7 |
| 3 | pairs | 6594 | 1315.5 |
| 4 | segFit | 6943 | 1251.8 |
| 5 | orderReadings | 6396 | 1019.6 |
| 6 | rebuildSurvey | 6405 | 799.9 |
| 7 | drawFieldSide | 3206 | 642.1 |
| 8 | _hasMcuData | 6881 | 546.6 |
| 9 | prepCanvas | 7595 | 384.5 |
| 10 | fit | 14615 | 282.3 |

هذه جولة واحدة تحت حمل مشترك. جمعت فواصل العينات عند الدالة الموجودة في قمة المكدس حسب الاسم وسطر التعريف، دون إضافة زمن الدوال التابعة إلى المستدعي. الترتيب للتكلفة التراكمية للدوال المسماة في الصفحة، ولا يقيس أبطأ استدعاء منفرد. استُبعدت الدوال المجهولة ووقت المتصفح والمكتبات. أول تجربة تحسين مقترحة هي إعداد ترتيب الرباعيات مرة لكل مصفوفة وعدد أقطاب، ثم مقارنة ترتيب كل القراءات قبل التغيير وبعده.

## إعادة القياس

من جذر المستودع شغّل `python3 -m http.server 8155 --bind 127.0.0.1`. احفظ الشفرة في ملف مؤقت وشغّلها من الجذر باستخدام Python وPlaywright مع Chromium في المسار المبين. تستخدم نفس حمل tests/speed.py وتمنع الاتصالات الخارجية. دخول وضع المربع يخفي الخريطة.

```python
from pathlib import Path
from collections import Counter
from playwright.sync_api import sync_playwright
import re
square = re.search(r'SQUARE = """(.*?)"""', Path('tests/speed.py').read_text(), re.S)[1]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/chromium')
    print(b.version, flush=True)
    p = b.new_page(viewport={'width':1366,'height':768},service_workers='block')
    p.route('**/*',lambda r:r.continue_() if r.request.url.startswith('http://127.0.0.1:8155/') else r.abort())
    p.on('pageerror',lambda e: print(e,flush=True))
    p.goto('http://127.0.0.1:8155/index.html')
    p.wait_for_function("getComputedStyle(document.getElementById('splashActions')).display!='none'",timeout=90000)
    p.evaluate("enterApp('new_gps')")
    c=p.context.new_cdp_session(p)
    c.send('Profiler.enable')
    c.send('Profiler.setSamplingInterval',{'interval':1000})
    c.send('Profiler.start')
    result=p.evaluate(square,[128,33])
    print(result,flush=True)
    assert result['done']==33 and p.evaluate('S.count')==128
    profile=c.send('Profiler.stop')['profile']
    frames={n['id']:n['callFrame'] for n in profile['nodes']}
    times=Counter()
    for sample,dt in zip(profile['samples'],profile['timeDeltas']):
        f=frames[sample]
        if f['url'].endswith('/index.html') and f['functionName']:
            times[f['functionName'],f['lineNumber']+1]+=dt
    for k,t in times.most_common(10):
        print(k,round(t/1000,1))
    b.close()
```
