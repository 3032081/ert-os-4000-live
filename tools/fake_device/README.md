# أداة الجهاز الوهمي للمنفذ التسلسلي — `tools/fake_device/` (البند 16)

محاكي بروتوكول مستقل يحاكي لوحة `firmware/arduino_ert4000/arduino_ert4000.ino` (`v1.1.0` — وضع القراءة الآمن `READ_ONLY_BENCH`) عبر بديل مباشر لـ `navigator.serial`، مما يسمح للبرنامج (`index.html`) بإتمام مسح كامل داخل **وضع التشغيل الكامل (Operational Mode)** دون أي جهاز فعلي.

## الملفات
- **`fake_ert_mcu.js`:** محاكي البروتوكول الكامل لجميع المصفوفات العشر (`wenner`, `wenner_beta`, `wenner_gamma`, `schlumberger`, `dipole`, `pole_dipole`, `pole_pole`, `gradient`, `reciprocal`, `square`, `full_matrix`) مع حجب أي أوامر مجهولة أو أوامر جهد عالٍ (`ERR,BLOCKED_READ_ONLY_OR_UNKNOWN`) وقفل العطل الدائم (`FAULT_LATCHED`).
- **`serial_shim.js`:** بديل جاهز لـ `navigator.serial` يوفّر `getPorts()` و`requestPort()` و`open()` و`close()` و`setSignals()` وأحداث `connect`/`disconnect` وكائن التحكم `window.__FAKE_ERT_SERIAL__`.
- **`test_fake_mcu.mjs`:** اختبارات وحدة (`node --test`) لجميع الأوضاع الستة.
- **`verify_fake_device.py`:** اختبار Playwright متكامل يربط `index.html` بالجهاز الوهمي، يحوّل إلى وضع التشغيل الكامل بالرمز الافتراضي `4000` (دون أي ذكر لرقم المصنع)، ويكمل مسح Wenner كاملًا (7/7 قراءات) ثم يتحقق من الخطوط التالفة/الناقصة وقفل العطل والانقطاع والرجوع.

## الأوضاع المدعومة (`setMode(mode)`)
| الوضع | السلوك |
|---|---|
| `normal` | قراءات `DATA,...` سليمة متسلسلة حتى `DONE` |
| `incomplete` | كل ثالث قراءة تُرسل ناقصة الأعمدة |
| `delayed` | تأخير إرسال القراءة بـ `delayMs` (افتراضيًا `120 ms`) |
| `corrupt` | كل ثاني قراءة تُرسل بقيم `NaN`/`CORRUPT` لاختبار مناعة المحلل |
| `disconnect_reconnect` | فصل مفاجئ للمنفذ عند القراءة الثانية مع إمكانية `reconnect()` |
| `fault_latch` | إطلاق `ALARM,FAULT_LATCHED` وحجب كل القراءات حتى `CLEAR_FAULT=MANUAL_OK` |

## التشغيل
```bash
node --test tools/fake_device/test_fake_mcu.mjs
python3 tools/fake_device/verify_fake_device.py
```
