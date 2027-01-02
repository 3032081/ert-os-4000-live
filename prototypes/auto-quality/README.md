# نموذج `auto-quality` — اختيار الجودة تلقائيًا دون تذبذب (البند 10)

وحدة JavaScript مستقلة بلا مكتبات (`auto-quality.js`) تتحكم في مستوى جودة عرض **الأرض الواقعية** (`GROUND`) اعتمادًا على زمن الإطار الفعلي (`ms`) عبر منطق تخلف غير متماثل (**Asymmetric Hysteresis**):

- **هبوط سريع:** إذا تجاوز زمن الإطار `55 ms` لمدة **إطارين متتاليين** (`downFrames: 2`)، تنخفض الجودة درجة واحدة فورًا (`high → med → light`) وتبدأ فترة تهدئة `cooldownFrames: 8`.
- **صعود بطيء:** لا ترتفع الجودة إلا بعد انتهاء فترة التهدئة، مع بقاء زمن الإطار `< 20 ms` والمتوسط المتحرك `EMA < 22 ms` لمدة **10 إطارات متتالية** (`upFrames: 10`).
- **نطاق ميت (Deadband):** الأزمنة بين `20 ms` و`55 ms` لا تغيّر الجودة مطلقًا، والنبضات المتناوبة السريعة/البطيئة لا تسبب تذبذبًا (Zero Oscillation).

## مستويات الجودة المقترحة لـ `GROUND`
| المستوى | `scale` (مقياس دقة الـ canvas) | `uFast` |
|---|---|---|
| `high` | `1.00` | `0` |
| `med` | `0.85` | `1` |
| `light` | `0.65` | `2` |

## طريقة الربط مع `index.html` (لـ Claude)
1. إنشاء المثيل داخل `GROUND`:
   ```js
   const qualCtl = ERTAutoQuality.createAutoQuality({ initialTier: 'high' });
   ```
2. عند تغيّر اختيار المستخدم في قائمة الجودة (`C.qual`):
   ```js
   qualCtl.setManual(C.qual); // 'auto' | 'light' | 'med' | 'high'
   ```
3. بعد كل إطار رسم فعلي في `GROUND` (خارج وضع الإمساك/التوقف):
   ```js
   const { state } = qualCtl.pushFrame(frameMs);
   // استخدم state.scale و state.fast في حجم الـ canvas وقيمة uFast
   ```

## التشغيل والاختبار دون إنترنت
- الاختبار الآلي: `node --test prototypes/auto-quality/test.mjs`
- المعاينة التفاعلية دون إنترنت: افتح `prototypes/auto-quality/demo.html` في أي متصفح.
