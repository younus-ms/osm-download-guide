# دليل تنزيل خرائط الشارع المفتوح — ٥٥٤ منطقة خلف صفحة واحدة، مقيسة · OpenStreetMap download guide — the 554 extracts behind one page, measured

**أسئلة يجيبها:** أي المناطق تُحدَّث أكثر؟ وأين لا يوجد مستخرج أصلًا؟
**Questions it answers:** Which regions refresh most often, and where does no extract exist at all?

**الصف ٦٣ في قائمة المية صفحة دليل لا مجموعة بيانات. هذا المشروع يحوّل الدليل إلى تحليل مقيس لما يشير إليه: فهرس Geofabrik كاملاً، وكل منطقة فيه مقيسة بطلب HEAD للحجم ووقت البناء.**
**Covers catalogue row 63** (OpenStreetMap Data Download Guide).

![الشاشة الرئيسية — Overview](screenshot-overview-ar.png)

## ما يحتويه المجلد

| الملف | ما هو |
|---|---|
| `index.html` | التطبيق كله في ملف واحد (٢٤٦ كيلوبايت): البيانات و100 تحليلاً مدمجة. يعمل بلا خادم وبلا إنترنت. |
| `README.md` | هذا الملف: عربي ثم إنجليزي. |
| `LOG.md` | سجل البناء والتحقق. |
| `CODE-GUIDE.md` | دليل الكود. |
| `source.zip` | فهرس Geofabrik، وملف القياسات (٥٥٤ طلب HEAD)، وصفحة الدليل، وسكربتات الحساب والبناء والتحقق، و`fetch.sh`. |
| `screenshots/` | ١٤ صورة حقيقية: سبع شاشات في اللغتين. |

## الشاشات السبع
نظرة عامة · البيانات · السلاسل · التحليلات (100 تحليلاً في ثمانية أقسام) · المحاكاة (ثلاثة نماذج: الميزانية، الحداثة، زمن التنزيل) · المصادر · المنهج.

## الأرقام الأساسية

| البند | القيمة |
|---|---|
| مناطق في الفهرس | 554 |
| إجمالي PBF | 265.4 جيجابايت |
| وسيط / متوسط المنطقة | 0.11 / 0.48 جيجابايت |
| محدَّث خلال ٢٤ ساعة | 553 من 554 (99.8٪) |
| جيني الحجم | 0.798 |
| أكبر عشر مناطق | 45.0٪ من البايتات |
| قارات جذرية | 9 |
| برمز ISO | 190 (189 رمزاً مختلفاً) |
| أقدم منطقة | yukon بعمر 612.9 ساعة |

**الرخصة:** بيانات OSM تحت ODbL 1.0؛ نص الويكي تحت CC BY-SA 2.0. التطبيق ينشر المصدر والرخصة في شاشة المصادر ولا يعيد ترخيص البيانات.

## ما وجدناه

- **الصفحة دليل فقط:** ١٨ رابطاً على ١٤ نطاقاً، وكل الأرقام تأتي مما تشير إليه.
- **الحجم غير متساوٍ جداً:** جيني 0.798، وأكبر عشر مناطق 45.0٪ من البايتات، وأوروبا وحدها 40.9٪.
- **الحداثة شبه موحدة:** 553 من 554 أحدث من ٢٤ ساعة، ومنطقة واحدة فقط أقدم من أسبوع (yukon).
- **الصيغ ليست شاملة:** PBF والتاريخ والحدود والتحديثات وtaginfo على كل المناطق، لكن GeoPackage وshapefile على 506 وMBTiles على 356.
- **الآباء والأبناء متداخلون:** الأوراق 42.9٪ من البايتات، والآباء تحتوي مساحاتها، فالإجمالي ليس مجموعة منفصلة.
- **ثلث المناطق بلا رمز ISO** (364 من 554)، فالربط على مستوى الدول يغطي 34.3٪.

## التحقق
**18/18 رقماً** أعيد حسابها بسكربت مستقل (`source.zip/verify/recompute.py`) يقرأ الفهرس وملف القياسات بكوده الخاص ويقارن بالصفحة المعروضة في كروم بلا واجهة.

## الحدود
- الأحجام PBF مضغوط لا XML.
- الآباء والأبناء متداخلون.
- معدل ٥٠ ميجابايت/ثانية افتراض توضيحي لا قياس.
- القياس لقطة عند ٢٠٢٦-١٢-٢٧ ١٣:٤٥ UTC.

---

# OpenStreetMap download guide — the 554 extracts behind one page, measured

**Catalogue row 63 is a guide page, not a dataset. This project turns it into a measured analysis of what the guide points at: the whole Geofabrik index, with every extract measured by a HEAD request for size and build time.**
**Covers catalogue row 63.**

## What is in the folder
`index.html` (single offline file, 246 KB, AR+EN, RTL), `README.md`, `LOG.md`, `CODE-GUIDE.md`, `source.zip` (index, 554 HEAD measurements, the guide page, build and verify scripts, `fetch.sh`), `screenshots/` (14 captures).

## The seven screens
Overview · Data · Series · Analyses (100 numbered analyses in eight sections) · Simulation (budget, freshness, download time) · Sources · Method.

## Headline figures
554 extracts · 265.4 GB of PBF · median 0.11 GB, mean 0.48 GB · 553 of 554 rebuilt within 24 h · size Gini 0.798 · top ten 45.0% of bytes · 9 root continents · 190 extracts with an ISO code (189 distinct) · oldest extract yukon at 612.9 h.

**Licence:** OSM data under ODbL 1.0; wiki text under CC BY-SA 2.0. The app states the source and licence and does not relicense the data.

## What we found
- The page is only a directory: 18 links across 14 domains; every number comes from what it points at.
- Size is very unequal: Gini 0.798, top ten 45.0% of bytes, Europe alone 40.9%.
- Freshness is nearly uniform: 553 of 554 under 24 h, one extract over a week old (yukon).
- Formats are not universal: PBF, history, poly, updates and taginfo on all extracts; GeoPackage and shapefile on 506, MBTiles on 356.
- Parents and children overlap: leaves are 42.9% of bytes and the total is not a disjoint set.
- A third of extracts carry no ISO code (364 of 554), so a country join covers 34.3%.

## Verification
18/18 figures recomputed by an independent script (`source.zip/verify/recompute.py`) that reloads the index and the measurements with its own code and compares against the rendered page in headless Chrome.

## Limits
- Sizes are compressed PBF, not unpacked XML.
- Parent and child extracts overlap.
- 50 MB/s is an illustrative rate, not a measurement.
- The measurement is a snapshot at 2026-12-27 13:45 UTC.

## لينكس / Linux

```bash
bash run.sh
```

يقدّم السكربت التطبيق على منفذ محلي (بايثون 3، بلا أي اعتماد آخر) ويطبع الرابط في الطرفية؛ افتح `dist/index.html` في المتصفح.

```bash
bash run.sh
```

The script serves the app on a local port (python 3, nothing else to install) and prints the URL; open `dist/index.html` in the browser.
