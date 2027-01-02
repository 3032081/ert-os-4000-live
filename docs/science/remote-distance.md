# ع3 — خطأ مسافة القطب البعيد

أعددت نموذجًا مستقلًا من معادلة جهد الأقطاب النقطية في نصف فضاء متجانس. أخذت:
- `a=1`، `A=(0,0)`، `M=(1,0)`، `N=(2,0)).
- القطب البعيد `B` على امتداد الخط أو عموديًا عليه.
- الخطأ هو الفرق النسبي بين الحد ذي المسافة المحدودة وتقريب القطب عند اللانهاية.
- هذه محاكاة تحليلية، وليست معايرة جهاز أو موقع.

## التشغيل

```bash
python3 docs/science/remote_distance.py
```

النتيجة الفعلية:

```
method,R_over_a,orientation,error_percent
pole-dipole,5,along,16.666667
pole-pole,5,along,25.000000
pole-dipole,5,perpendicular,2.084159
pole-pole,5,perpendicular,19.611614
pole-dipole,10,along,2.777778
pole-pole,10,along,11.111111
pole-dipole,10,perpendicular,0.289130
pole-pole,10,perpendicular,9.950372
pole-dipole,20,along,0.584795
pole-pole,20,along,5.263158
pole-dipole,20,perpendicular,0.037151
pole-pole,20,perpendicular,4.993762
pole-dipole,50,along,0.085034
pole-pole,50,along,2.040816
pole-dipole,50,perpendicular,0.002396
pole-pole,50,perpendicular,1.999600
pole-dipole,100,along,0.020614
pole-pole,100,along,1.010101
pole-dipole,100,perpendicular,0.000300
pole-pole,100,perpendicular,0.999950
```

## المقارنة مع البرنامج

لم أجد في `main@48e6a3fc03203ac9be6324da32427cac424eac9d` نافذة أو ثابتًا باسم `REMOTE` يمكن استخراج أرقامها آليًا. لذلك لا أدعي تطابقًا مع أرقام البرنامج؛ الجدول يحدد مرجعًا مستقلًا يمكن مقارنته عند ظهور تلك القيم.

## المصدر والحدود

- Edwards, L.S. (1977), *A modified pseudosection for resistivity and IP*, Geophysics 42(5), معادلات عامل الشكل للأقطاب النقطية: https://doi.org/10.1190/1.1440762
- Loke, *Electrical Imaging Surveys for Environmental and Engineering Studies* (2004)، شرح مصفوفات Pole-Dipole وPole-Pole وعامل الشكل: https://www.geotomosoft.com/downloads.php

المقاومة وحدها لا تثبت مادة، والقطب البعيد الحقيقي قد يتأثر بالتضاريس والطبقات والضجيج. لم يُستخدم جهاز.
