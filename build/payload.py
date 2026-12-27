"""Assemble the payload and write dist/index.html for project 63."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SH = os.path.join(ROOT, "_shared") if os.path.isdir(os.path.join(ROOT, "_shared")) else os.path.join(ROOT, "..", "_shared")
sys.path.insert(0, SH); sys.path.insert(0, HERE)
from od import Builder, nf, pct, dec, short, render

S = json.load(open(os.path.join(HERE, "stats.json"), encoding="utf-8"))
GB = 1e9
b = Builder()
for k, en, ar in [("A", "The guide and the index", "الدليل والفهرس"),
                  ("B", "Extract sizes", "أحجام المناطق"),
                  ("C", "The region tree", "شجرة المناطق"),
                  ("D", "Freshness", "الحداثة"),
                  ("E", "Formats and routes", "الصيغ والمسارات"),
                  ("F", "Coverage and gaps", "التغطية والفجوات"),
                  ("G", "Continents compared", "مقارنة القارات"),
                  ("H", "Download planning", "تخطيط التنزيل")]:
    b.section(k, en, ar)

import analyses_a_d, analyses_e_h
analyses_a_d.build(S, b)
analyses_e_h.build(S, b)

n = S["n"]; sz = S["size"]
kpis = [
    dict(en="Extracts in the index", ar="منطقة في الفهرس", value=nf(n), sub=dict(en="every one answered a HEAD request", ar="كلها ردّت على طلب HEAD")),
    dict(en="Total PBF", ar="إجمالي PBF", value=nf(S["total_bytes"] / GB, 1) + " GB", sub=dict(en=f"median extract {nf(sz['median']/GB,2)} GB", ar=f"وسيط المنطقة {nf(sz['median']/GB,2)} جيجابايت")),
    dict(en="Refreshed in 24 h", ar="محدَّث خلال ٢٤ ساعة", value=pct(S["fresh_24h"] / n), sub=dict(en=f"median age {dec(S['lag']['median'],1)} h", ar=f"وسيط العمر {dec(S['lag']['median'],1)} ساعة")),
    dict(en="Size Gini", ar="جيني الحجم", value=dec(S["gini"], 3), sub=dict(en=f"top ten hold {pct(S['top10_share'])}", ar=f"أكبر عشر تحمل {pct(S['top10_share'])}")),
    dict(en="Root continents", ar="قارات جذرية", value=nf(S["root_count"]), sub=dict(en=f"Europe {pct(S['per_root']['europe']['bytes']/S['total_bytes'])} of bytes", ar=f"أوروبا {pct(S['per_root']['europe']['bytes']/S['total_bytes'])} من البايتات")),
    dict(en="With an ISO code", ar="برمز ISO", value=pct(S["iso2"] / n), sub=dict(en=f"{nf(S['iso2_unique'])} distinct codes", ar=f"{nf(S['iso2_unique'])} رمزاً مختلفاً")),
    dict(en="Leaf extracts", ar="مناطق ورقة", value=nf(S["leaves"]), sub=dict(en=f"depth up to {max(int(k) for k in S['depth_hist'])}", ar=f"حتى عمق {max(int(k) for k in S['depth_hist'])}")),
    dict(en="Links on the guide page", ar="روابط صفحة الدليل", value=nf(S["guide_links"]), sub=dict(en=f"across {S['guide_domain_count']} domains", ar=f"على {S['guide_domain_count']} نطاقاً")),
]

bands = S["bands"]
SAMPLE_ROWS = []
for _r in sorted(S["regions"], key=lambda x: -x["size"])[:12]:
    _iso = _r["iso2"]
    SAMPLE_ROWS.append([_r["id"], _r["parent"] or "—", _r["root"], _r["depth"], nf(_r["size"]/1e6, 1), dec(_r["hours"], 1),
                        _iso if isinstance(_iso, str) else ("—" if not _iso else str(_iso))])

datasets = [dict(
    id="geofabrik", en="Geofabrik extract index, measured", ar="فهرس مناطق Geofabrik، مقيساً",
    rows=n, cols=8,
    cover=dict(en="Every extract the index publishes, with its PBF size and last build time measured by a HEAD request, "
                  "plus the region tree, ISO tags and the download variants offered.",
               ar="كل منطقة ينشرها الفهرس، مع حجم PBF ووقت آخر بناء مقيسين بطلب HEAD، ومع شجرة المناطق ووسوم ISO وصيغ التنزيل المتاحة."),
    facts=[dict(en="Total bytes", ar="إجمالي البايتات", value=nf(S["total_bytes"])),
           dict(en="Median / mean extract", ar="وسيط / متوسط المنطقة", value=f"{nf(sz['median']/GB,2)} / {nf(sz['mean']/GB,2)} GB"),
           dict(en="Oldest extract", ar="أقدم منطقة", value=f"{S['oldest'][0]['id']} at {dec(S['oldest'][0]['hours'],1)} h"),
           dict(en="Formats", ar="الصيغ", value=", ".join(f"{k} {v}" for k, v in sorted(S["url_variants"].items(), key=lambda x: -x[1]))),
           dict(en="Depth", ar="العمق", value=", ".join(f"{k}: {v}" for k, v in sorted(S["depth_hist"].items())))],
    prov=dict(en="download.geofabrik.de/index-v1-nogeom.json (554 features) and one HEAD request per extract PBF, 2026-12-27 13:45 UTC. "
                 "OSM data © OpenStreetMap contributors, ODbL 1.0.",
              ar="download.geofabrik.de/index-v1-nogeom.json (٥٥٤ عنصراً) وطلب HEAD لكل ملف PBF، ٢٠٢٦-١٢-٢٧ ١٣:٤٥ UTC. بيانات OSM © مساهمو "
                 "خرائط الشارع المفتوح، رخصة ODbL 1.0."),
    columns=[dict(name="id", type="string", note=dict(en="region slug used in every URL", ar="معرّف المنطقة في كل رابط")),
             dict(name="name", type="string", note=dict(en="human name", ar="الاسم المقروء")),
             dict(name="parent", type="string", note=dict(en="parent region id, empty at a root", ar="معرّف الأب، فارغ عند الجذر")),
             dict(name="root", type="string", note=dict(en="derived: the root ancestor", ar="مشتق: الجذر الأعلى")),
             dict(name="depth", type="int", note=dict(en="derived: parent hops to the root", ar="مشتق: خطوات الصعود إلى الجذر")),
             dict(name="size", type="int", note=dict(en="Content-Length of the PBF in bytes", ar="Content-Length لملف PBF بالبايت")),
             dict(name="hours", type="float", note=dict(en="age at check time, from Last-Modified", ar="العمر عند الفحص من Last-Modified")),
             dict(name="urls", type="list", note=dict(en="the download variants published", ar="صيغ التنزيل المنشورة"))],
    sample=dict(cols=["id", "parent", "root", "depth", "size (MB)", "age (h)", "iso2"], rows=SAMPLE_ROWS))]
cum = []
tot = 0
for r in sorted(S["regions"], key=lambda x: -x["size"]):
    tot += r["size"]
    cum.append(round(tot / S["total_bytes"], 4))
series = [
    dict(id="bands", kind="bar", en="Extracts by PBF size band", ar="المناطق حسب نطاق حجم PBF",
         x=[f"{nf(x['lo']/1e6,1)} MB–{nf(x['hi']/1e6,0)} MB" if x["hi"] < 1e9 else f"{nf(x['lo']/1e9,0)}–{nf(x['hi']/1e9,0)} GB" for x in bands],
         series=[dict(en="extracts", ar="منطقة", values=[x["n"] for x in bands])], yfmt="int", rotate=True, showValues=True,
         note=dict(en="257 extracts sit between 100 MB and 1 GB; only 4 exceed 10 GB.", ar="٢٥٧ منطقة بين ١٠٠ ميجابايت وجيجابايت؛ وأربع فقط فوق ١٠ جيجابايت.")),
    dict(id="roots", kind="bar", en="PBF gigabytes per root continent", ar="جيجابايت PBF لكل قارة جذرية",
         x=[k for k in sorted(S["per_root"], key=lambda r: -S["per_root"][r]["bytes"])],
         series=[dict(en="GB", ar="جيجابايت", values=[round(S["per_root"][k]["bytes"]/GB, 1) for k in sorted(S["per_root"], key=lambda r: -S["per_root"][r]["bytes"])])],
         yfmt="dec1", rotate=True, showValues=True,
         note=dict(en="Europe holds 40.9% of the archive's bytes on 42.6% of its extracts.", ar="أوروبا تحمل ٤٠٫٩٪ من بايتات الأرشيف على ٤٢٫٦٪ من مناطقه.")),
    dict(id="top", kind="bar", en="The 12 largest extracts", ar="أكبر ١٢ منطقة",
         x=[r["id"] for r in S["largest"][:8]] + [r["id"] for r in sorted(S["regions"], key=lambda x: -x["size"])[8:12]],
         series=[dict(en="GB", ar="جيجابايت", values=[round(r["size"]/GB, 1) for r in sorted(S["regions"], key=lambda x: -x["size"])[:12]])],
         yfmt="dec1", rotate=True, showValues=True,
         note=dict(en="Europe, North America, Asia and the United States alone are 84.4 GB of the 265.4 GB.", ar="أوروبا وأمريكا الشمالية وآسيا والولايات المتحدة وحدها ٨٤٫٤ من ٢٦٥٫٤ جيجابايت.")),
    dict(id="depth", kind="bar", en="Extracts by depth in the region tree", ar="المناطق حسب العمق في شجرة المناطق",
         x=[f"depth {k}" for k in sorted(S["depth_hist"])], series=[dict(en="extracts", ar="منطقة", values=[S["depth_hist"][k] for k in sorted(S["depth_hist"])])],
         yfmt="int", showValues=True,
         note=dict(en="264 extracts sit at depth 2: country pages and their subdivisions.", ar="٢٦٤ منطقة في العمق ٢: صفحات الدول وتقسيماتها.")),
    dict(id="children", kind="bar", en="The ten most subdivided parents", ar="أكثر عشر مناطق آباء تقسيماً",
         x=[k for k, v in sorted(S["children_counts"].items(), key=lambda x: -x[1])[:10]],
         series=[dict(en="children", ar="أبناء", values=[v for k, v in sorted(S["children_counts"].items(), key=lambda x: -x[1])[:10]])],
         yfmt="int", rotate=True, showValues=True,
         note=dict(en="The United States has 58 direct children; the whole of Africa has 56.", ar="الولايات المتحدة لها ٥٨ ابناً مباشراً؛ وأفريقيا كلها ٥٦.")),
    dict(id="formats", kind="bar", en="Extracts publishing each download variant", ar="المناطق التي تنشر كل صيغة",
         x=list(S["url_variants"].keys()), series=[dict(en="extracts", ar="منطقة", values=list(S["url_variants"].values()))],
         yfmt="int", rotate=True, showValues=True,
         note=dict(en="GeoPackage and shapefile cover 506 of 554; MBTiles 356.", ar="GeoPackage وshapefile يغطيان ٥٠٦ من ٥٥٤؛ وMBTiles ٣٥٦.")),
    dict(id="lorenz", kind="line", en="Cumulative share of bytes, largest extract first", ar="النصيب التراكمي من البايتات، من الأكبر",
         x=[str(i + 1) for i in range(len(cum))], series=[dict(en="cumulative share", ar="النصيب التراكمي", values=cum)],
         yfmt="pct", fill=True,
         note=dict(en="The curve reaches 45.0% after ten extracts and 71.3% after a hundred.", ar="المنحنى يبلغ ٤٥٫٠٪ بعد عشر مناطق و٧١٫٣٪ بعد مئة.")),
    dict(id="age", kind="bar", en="Median extract age per continent (hours)", ar="وسيط عمر المنطقة لكل قارة (ساعات)",
         x=list(S["per_root_lag"].keys()), series=[dict(en="hours", ar="ساعة", values=list(S["per_root_lag"].values()))],
         yfmt="dec1", rotate=True, showValues=True,
         note=dict(en="Every continent's median is within 1.3 hours of every other's.", ar="وسيط كل قارة داخل ١٫٣ ساعة من الأخرى.")),
]

quality = [
    dict(id="q1", sev="gap", ds="geofabrik",
         en=dict(title="Three formats are not universal", detail=f"GeoPackage and shapefile are published for {S['url_variants']['gpkg']} of {n} extracts and MBTiles for {S['url_variants']['mbtiles']}."),
         ar=dict(title="ثلاث صيغ غير شاملة", detail=f"GeoPackage وshapefile منشورتان لـ{S['url_variants']['gpkg']} من {n} منطقة وMBTiles لـ{S['url_variants']['mbtiles']}."),
         handling=dict(en="The app states the coverage of each format rather than assuming all 554 carry it.", ar="يعلن التطبيق تغطية كل صيغة بدل افتراض أنها على الـ٥٥٤.")),
    dict(id="q2", sev="inconsistency", ds="geofabrik",
         en=dict(title="One extract is days behind the rest", detail=f"{S['oldest'][0]['id']} is {dec(S['oldest'][0]['hours'],1)} hours old while the median is {dec(S['lag']['median'],1)} hours."),
         ar=dict(title="منطقة واحدة متأخرة أياماً عن البقية", detail=f"«{S['oldest'][0]['id']}» عمرها {dec(S['oldest'][0]['hours'],1)} ساعة بينما الوسيط {dec(S['lag']['median'],1)} ساعة."),
         handling=dict(en="Named on the freshness screen and in the analyses; no global 'daily' claim is made.", ar="مسمّاة في شاشة الحداثة وفي التحليلات؛ ولا يُدّعى أنها «يومية» عموماً.")),
    dict(id="q3", sev="gap", ds="geofabrik",
         en=dict(title="No ISO code on a third of the extracts", detail=f"{S['no_iso']} of {n} extracts carry no iso3166-1 tag, so a country-level join needs a name match."),
         ar=dict(title="لا رمز ISO على ثلث المناطق", detail=f"{S['no_iso']} من {n} منطقة بلا وسم iso3166-1، فالربط على مستوى الدولة يحتاج مطابقة أسماء."),
         handling=dict(en="Country joins are reported as covering 34.3% of the index, never the whole of it.", ar="الربط بالدول يعلن تغطية ٣٤٫٣٪ من الفهرس لا كله.")),
    dict(id="q4", sev="inconsistency", ds="geofabrik",
         en=dict(title="Parent and child extracts overlap", detail="A continent extract contains its children's area, so the 265.4 GB total is not a set of disjoint files."),
         ar=dict(title="مناطق الآباء والأبناء متداخلة", detail="منطقة القارة تحتوي مساحة أبنائها، فإجمالي ٢٦٥٫٤ جيجابايت ليس مجموعة ملفات منفصلة."),
         handling=dict(en="The planning analyses say which level a download should take, and the overlap is stated.", ar="تحليلات التخطيط تحدد المستوى الذي يُنزَّل، والتداخل معلن.")),
    dict(id="q5", sev="gap", ds="geofabrik",
         en=dict(title="The guide page holds no data of its own", detail=f"It is {nf(S['guide_bytes'])} bytes of HTML with {S['guide_links']} links; every number in this app comes from what it points at."),
         ar=dict(title="صفحة الدليل لا تحمل بيانات بذاتها", detail=f"هي {nf(S['guide_bytes'])} بايت من HTML بـ{S['guide_links']} رابطاً؛ وكل رقم في التطبيق يأتي مما تشير إليه."),
         handling=dict(en="The app analyses the index the page routes to and says so on every screen.", ar="يحلّل التطبيق الفهرس الذي توجّه إليه الصفحة ويقول ذلك في كل شاشة.")),
]

sizes_all = sorted(r["size"] for r in S["regions"])
age_bins = [(0, 13), (13, 14), (14, 15), (15, 24), (24, 168), (168, 10000)]
age_counts = [sum(1 for r in S["regions"] if lo <= (r["hours"] or 0) < hi) for lo, hi in age_bins]
sims = [
    dict(id="budget", kind="budget", en="How many complete extracts a storage budget buys", ar="كم منطقة كاملة تشتريها ميزانية تخزين",
         desc=dict(en="Takes the smallest extracts first, so the count is the most regions a budget can cover completely. "
                       "The reverse calculation gives the budget needed for a target share of extracts.",
                   ar="يأخذ المناطق الأصغر أولاً، فالعدد هو أكثر ما تغطيه الميزانية تغطية كاملة. والحساب العكسي يعطي الميزانية اللازمة لنصيب مستهدف من المناطق."),
         data=dict(sizes=sizes_all, unit=GB),
         params=[dict(id="budget", en="Budget", ar="الميزانية", min=1, max=300, step=1, value=50, unit=dict(en="GB", ar="جيجابايت")),
                 dict(id="target", en="Target share", ar="النصيب المستهدف", min=0.05, max=1, step=0.05, value=0.5)],
         note=dict(en="Sizes are measured; the smallest-first rule is a choice and is stated as one.",
                   ar="الأحجام مقيسة؛ وقاعدة الأصغر أولاً خيار معلن.")),
    dict(id="fresh", kind="threshold", en="How much of the index is fresher than a chosen age", ar="كم من الفهرس أحدث من عمر مختار",
         desc=dict(en="Measured from the age of every extract at check time, bucketed by hour. The reverse calculation names the age "
                       "needed to cover a target share.",
                   ar="مقيسة من عمر كل منطقة عند الفحص، مجمّعة بالساعة. والحساب العكسي يسمّي العمر اللازم لتغطية نصيب مستهدف."),
         data=dict(counts=age_counts, labels=[f"{hi} h" for lo, hi in age_bins]),
         params=[dict(id="t", en="Maximum age bucket", ar="أقصى فئة عمر", min=1, max=len(age_bins), step=1, value=4),
                 dict(id="target", en="Target share", ar="النصيب المستهدف", min=0.1, max=1, step=0.05, value=0.9)],
         note=dict(en="Buckets: 0–13, 13–14, 14–15, 15–24, 24–168 and over 168 hours.",
                   ar="الفئات: ٠–١٣ و١٣–١٤ و١٤–١٥ و١٥–٢٤ و٢٤–١٦٨ وفوق ١٦٨ ساعة.")),
    dict(id="time", kind="montecarlo", en="Download time for a random extract at 50 MB/s", ar="زمن تنزيل منطقة عشوائية بمعدل ٥٠ ميجابايت/ثانية",
         desc=dict(en="Draws extracts from the measured size distribution (lognormal with the same mean and spread) and converts to "
                       "seconds at 50 MB/s, seeded.",
                   ar="يسحب مناطق من توزيع الأحجام المقيس (لوجاريتمي بنفس المتوسط والتشتت) ويحوّلها إلى ثوانٍ عند ٥٠ ميجابايت/ثانية، ببذرة ثابتة."),
         data=dict(mean=round(sz["mean"] / 50e6, 1), sd=round(sz["sd"] / 50e6, 1), seed=20261227, yfmt="dec1"),
         params=[dict(id="n", en="Draws", ar="السحوبات", min=20, max=500, step=20, value=200),
                 dict(id="target", en="Seconds", ar="ثوانٍ", min=10, max=900, step=10, value=120)],
         note=dict(en="Sizes measured; the transfer rate is an assumption, not a measurement.",
                   ar="الأحجام مقيسة؛ ومعدل النقل افتراض لا قياس.")),
]

sources = [
    dict(name="OpenStreetMap wiki — Downloading data (catalogue row 63)",
         url="https://wiki.openstreetmap.org/wiki/Downloading_data", licence="CC BY-SA 2.0 (wiki text); the data it links to is ODbL 1.0",
         retrieved="2026-12-27",
         what=dict(en="The guide page itself: 8 sections, 18 outbound links across 14 domains, 75 KB of HTML.",
                   ar="صفحة الدليل نفسها: ٨ أقسام و١٨ رابطاً خارجياً على ١٤ نطاقاً و٧٥ كيلوبايت HTML."),
         sha256=S["files"].get("osm-downloading-data.html", {}).get("sha256", ""),
         citation="OpenStreetMap contributors, wiki page 'Downloading data', retrieved 2026-12-27."),
    dict(name="Geofabrik extract index (index-v1-nogeom.json)",
         url="https://download.geofabrik.de/index-v1-nogeom.json", licence="ODbL 1.0 (data) / index published by Geofabrik GmbH",
         retrieved="2026-12-27",
         what=dict(en="554 extract records with their region tree, ISO tags, comments and the URL of every download variant.",
                   ar="٥٥٤ سجل منطقة مع شجرتها ووسوم ISO وتعليقاتها ورابط كل صيغة تنزيل."),
         sha256=S["files"].get("geofabrik-index.json", {}).get("sha256", ""),
         citation="© OpenStreetMap contributors, data available under the Open Database License (ODbL) 1.0."),
    dict(name="Per-extract PBF headers (554 HEAD requests)",
         url="https://download.geofabrik.de/", licence="ODbL 1.0",
         retrieved="2026-12-27 13:45 UTC",
         what=dict(en="Content-Length and Last-Modified for every extract PBF; no file was downloaded.",
                   ar="Content-Length وLast-Modified لكل ملف PBF؛ ولم يُنزَّل أي ملف."),
         sha256=S["files"].get("geofabrik-head.csv", {}).get("sha256", ""),
         citation="HEAD requests to download.geofabrik.de, 2026-12-27."),
]

verify = {}
vp = os.path.join(HERE, "verify.json")
if os.path.exists(vp):
    verify = json.load(open(vp, encoding="utf-8"))

payload = dict(
    meta=dict(num="63", kind=dict(en="Geospatial", ar="بيانات جغرافية"),
              en="OpenStreetMap download guide — the 554 extracts behind one page, measured",
              ar="دليل تنزيل خرائط الشارع المفتوح — ٥٥٤ منطقة خلف صفحة واحدة، مقيسة",
              sub=dict(en="Every extract's PBF size and last build time measured, plus the region tree, ISO tags and formats.",
                       ar="حجم PBF ووقت آخر بناء لكل منطقة، مقيسان، مع شجرة المناطق ووسوم ISO والصيغ."),
              what=dict(en="Catalogue row 63 is the OpenStreetMap wiki page on downloading data: a guide, not a dataset. This project "
                           "turns it into a measured analysis of what the guide points at. The index it routes to (Geofabrik) is read "
                           "whole, and every one of its 554 extracts is measured with a HEAD request for size and build time. The app "
                           "then asks the questions a download plan needs: how big, how fresh, how deep, in which format, and how much "
                           "of it a budget buys.",
                        ar="الصف ٦٣ في القائمة هو صفحة ويكي خرائط الشارع المفتوح عن تنزيل البيانات: دليل لا مجموعة بيانات. هذا المشروع "
                           "يحوّله إلى تحليل مقيس لما يشير إليه الدليل. الفهرس الذي توجّه إليه الصفحة (Geofabrik) يُقرأ كاملاً، وكل منطقة "
                           "من مناطقه الـ٥٥٤ تُقاس بطلب HEAD للحجم ووقت البناء. ثم يسأل التطبيق أسئلة خطة التنزيل: كم الحجم، وما الحداثة، "
                           "وما العمق، وبأي صيغة، وكم تشتري الميزانية منه."),
              foot=dict(en="Built 27 December 2026 · offline, single file · OSM data © OpenStreetMap contributors, ODbL 1.0",
                        ar="بُني ٢٧ ديسمبر ٢٠٢٦ · يعمل دون إنترنت، ملف واحد · بيانات OSM © مساهمو خرائط الشارع المفتوح، ODbL 1.0")),
    kpis=kpis, datasets=datasets, series=series, quality=quality, sims=sims, sources=sources,
    sections=b.sections, analyses=b.analyses,
    method=dict(
        steps=[dict(en="Read the guide page the catalogue names and count what it offers: sections, outbound links, domains.",
                    ar="قراءة صفحة الدليل التي تسميها القائمة وعدّ ما تقدمه: الأقسام والروابط والنطاقات."),
               dict(en="Follow its machine-readable route: the Geofabrik index, 554 records with region tree, ISO tags and URL variants.",
                    ar="اتباع مسارها الآلي: فهرس Geofabrik، ٥٥٤ سجلاً مع شجرة المناطق ووسوم ISO وصيغ الروابط."),
               dict(en="Send one HEAD request per extract PBF and record Content-Length and Last-Modified; 554 of 554 answered.",
                    ar="إرسال طلب HEAD واحد لكل ملف PBF وتسجيل Content-Length وLast-Modified؛ وردّت ٥٥٤ من ٥٥٤."),
               dict(en="Derive the root and depth of each region from the parent chain, then compute the size, freshness, tree, format "
                       "and budget figures into stats.json.",
                    ar="اشتقاق جذر كل منطقة وعمقها من سلسلة الآباء، ثم حساب أرقام الحجم والحداثة والشجرة والصيغ والميزانية في stats.json."),
               dict(en="Recompute a set of figures with an independent script and compare them with the rendered page.",
                    ar="إعادة حساب مجموعة أرقام بسكربت مستقل ومقارنتها بالصفحة المعروضة.")],
        defs=[dict(en="Extract", ar="منطقة", definition=dict(en="One downloadable region in the index, with its own PBF, updates and boundary.",
                                                               ar="منطقة قابلة للتنزيل في الفهرس، لها ملف PBF وتحديثات وحدود.")),
              dict(en="Depth", ar="العمق", definition=dict(en="Number of parent hops between a region and its root continent.",
                                                             ar="عدد خطوات الصعود بين المنطقة وقارتها الجذرية.")),
              dict(en="Age", ar="العمر", definition=dict(en="Time between the PBF's Last-Modified header and the check at 2026-12-27 13:45 UTC.",
                                                           ar="الزمن بين ترويسة Last-Modified للـPBF والفحص عند ٢٠٢٦-١٢-٢٧ ١٣:٤٥ UTC.")),
              dict(en="Leaf", ar="ورقة", definition=dict(en="A region with no children in the index.", ar="منطقة بلا أبناء في الفهرس."))],
        verify=verify,
        limits=[dict(en="The guide page holds no data; everything numeric here comes from the index and the HEAD requests it points at.",
                     ar="صفحة الدليل لا تحمل بيانات؛ كل رقم هنا من الفهرس وطلبات HEAD التي تشير إليها."),
                dict(en="Sizes are compressed PBF, not unpacked XML, which is several times larger.",
                     ar="الأحجام PBF مضغوط لا XML بعد فك الضغط، وهو أكبر عدة مرات."),
                dict(en="Parent and child extracts overlap, so the 265.4 GB total is not a disjoint set.",
                     ar="مناطق الآباء والأبناء متداخلة، فإجمالي ٢٦٥٫٤ جيجابايت ليس مجموعة منفصلة."),
                dict(en="The 50 MB/s transfer rate is an assumption used for illustration, not a measured speed.",
                     ar="معدل ٥٠ ميجابايت/ثانية افتراض للتوضيح لا سرعة مقيسة."),
                dict(en="One HEAD request per extract is a snapshot: freshness is as of the timestamp shown, not live.",
                     ar="طلب HEAD واحد لكل منطقة لقطة: الحداثة عند الطابع الزمني المعروض لا لحظية.")]),
)

css = open(os.path.join(SH, "app.css"), encoding="utf-8").read()
js = open(os.path.join(SH, "app.js"), encoding="utf-8").read()
os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
size = render(payload, css, js, os.path.join(ROOT, "dist", "index.html"))
json.dump(payload, open(os.path.join(HERE, "payload.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("analyses:", len(b.analyses), [(s["key"], s["count"]) for s in b.sections], "html:", size)
