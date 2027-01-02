# نموذج `check-and-run` — فحص الأقطاب ثم بدء المسح بضغطة واحدة (البند 12)

آلة حالات نقية (Pure FSM) بلا مكتبات في `check-and-run.js` تدمج «فحص مقاومة الأقطاب» و«بدء المسح» في مسار واحد آمن دون تجاوز أي شرط أمان:

## الحالات (States)
`IDLE` → `CHECKING` → (`ASK_POOR_STAKES` عند وجود قطب ضعيف) → `SCANNING` → `DONE`
وحالات التوقف/المنع: `ABORTED`، `BLOCKED_FAULT`، `BLOCKED_NO_DEVICE`.

## ضمانات الأمان
1. **قفل العطل (`FAULT_LATCHED`):** ترفض الآلة البدء أو الاستمرار إذا كان `isFaultLatched()` صحيحًا، وتنتقل إلى `BLOCKED_FAULT` **ولا تصفر أو تزيل العطل أبدًا**.
2. **الأقطاب الضعيفة:** عند تجاوز أي قطب للحد (`poorThresholdKOhm` الافتراضي `10 kΩ`) أو كونه مفتوحًا (`open: true`)، تتوقف عند `ASK_POOR_STAKES` وتنتظر قرار المشغّل الصريح (`confirmContinueWithPoorStakes()` أو `recheck()` أو `abort()`).
3. **إيقاف فوري في أي لحظة:** `abort()` يعمل في `CHECKING` و`ASK_POOR_STAKES` و`SCANNING` مع رمز جيل (`gen`) و`AbortController` يمنع أي وعد متأخر من بدء المسح بعد الإيقاف.

## طريقة الربط مع `index.html` (لـ Claude)
```js
const runner = ERTCheckAndRun.createCheckAndRunFSM({
  poorThresholdKOhm: 10,
  isFaultLatched: () => Boolean(S.faultLatched || window.MCU_HUB?.isFaultLatched?.()),
  isDeviceRequired: () => S.opMode === 'operational',
  isDeviceConnected: () => Boolean(window.MCU_HUB?.isConnected?.()),
  runContactCheck: (signal) => runContactCheckAsync(signal),
  startSurveyScan: (signal) => startSurveyScanAsync(signal),
  stopSurveyScan: () => stopSurveyScan(),
  onStateChange: (snap) => updateCheckAndRunUi(snap)
});
```

## التشغيل والاختبار دون إنترنت
- الاختبار الآلي: `node --test prototypes/check-and-run/test.mjs`
- المعاينة التفاعلية دون إنترنت: افتح `prototypes/check-and-run/demo.html`.
