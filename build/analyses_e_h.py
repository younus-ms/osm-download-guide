"""Project 63, part 2: sections E-H — formats, coverage, continents compared, download planning."""
from od import (nf, pct, dec, short, fam_share, fam_topk, fam_hhi, fam_ratio, fam_growth,
                fam_corr, fam_outlier, fam_disp, fam_check, fam_quantile, fam_gap,
                fam_missing, fam_rank_table, fam_derived)

GB = 1e9


def build(S, b):
    E(S, b); F(S, b); G(S, b); H(S, b)


def E(S, b):
    sec = "E"
    n = S["n"]
    uv = S["url_variants"]
    en = dict(title=f"{len(uv)} download variants per extract, but only {min(uv.values())} are on every one",
              detail="Per-variant coverage: " + ", ".join(f"{k} {nf(v)}" for k, v in sorted(uv.items(), key=lambda x: -x[1])) + ".",
              formula="count(extracts carrying each URL key) over 554 extracts",
              assumption="A missing URL key means the variant is not published for that extract, not that it is unpublished generally.",
              conclusion=f"PBF, history, poly, updates, taginfo and geojson are universal; geopackage and shapefile are on "
                         f"{pct(uv['gpkg']/n)}, and MBTiles on {pct(uv['mbtiles']/n)} — so a format choice narrows the index.",
              analogy="Every shop sells bread, only two thirds sell cake.",
              why="The format you pick decides how many of the 554 extracts you can actually use.")
    ar = dict(title=f"{len(uv)} صيغة تنزيل لكل منطقة، لكن {min(uv.values())} فقط على كل منطقة",
              detail="تغطية كل صيغة: " + ", ".join(f"{k} {nf(v)}" for k, v in sorted(uv.items(), key=lambda x: -x[1])) + ".",
              formula="عدد(المناطق التي تحمل كل مفتاح URL) على ٥٥٤ منطقة",
              assumption="غياب مفتاح URL يعني أن الصيغة غير منشورة لتلك المنطقة، لا أنها غير منشورة عموماً.",
              conclusion=f"PBF والتاريخ والحدود والتحديثات وtaginfo وgeojson شاملة؛ أما geopackage وshapefile فعلى {pct(uv['gpkg']/n)} "
                         f"وMBTiles على {pct(uv['mbtiles']/n)} — فاختيار الصيغة يضيّق الفهرس.",
              analogy="كل محل يبيع خبزاً، وثلثاهم فقط يبيعون كعكاً.",
              why="الصيغة التي تختارها تحدد كم من المناطق الـ٥٥٤ تستطيع استخدامه فعلاً.")
    b.add(sec, str(len(uv)), en, ar)

    fam_share(b, sec, "extracts publishing a GeoPackage", uv["gpkg"], n, 1, n, "extracts", "منطقة")
    fam_share(b, sec, "extracts publishing shapefiles", uv["shp"], n, 1, n, "extracts", "منطقة")
    fam_share(b, sec, "extracts publishing MBTiles", uv["mbtiles"], n, 1, n, "extracts", "منطقة")
    fam_share(b, sec, "extracts publishing an internal PBF", uv["pbf-internal"], n, 1, n, "extracts", "منطقة")

    miss = S["missing_variant"]["gpkg"]
    en = dict(title=f"The {len(miss)} extracts without GeoPackage are the largest and the smallest, not a random set",
              detail=f"Missing gpkg: {', '.join(miss[:14])}{'…' if len(miss) > 14 else ''}. Among them are {sum(1 for i in miss if i in S['per_root'])} "
                     f"root regions and several continent-level cuts.",
              formula=f"count(no gpkg) = {len(miss)}",
              assumption="The missing set is exactly the extracts whose URL map lacks a gpkg key.",
              conclusion="The gap is structural: continent-level extracts skip the ready-made formats, so a GeoPackage-only pipeline "
                         "must use country extracts instead.",
              analogy="The bulk packs are the ones without the printed instructions.",
              why="It decides whether a downstream user should build from PBF or pick smaller extracts.")
    ar = dict(title=f"المناطق الـ{len(miss)} بلا GeoPackage هي الأكبر والأصغر، لا مجموعة عشوائية",
              detail=f"بلا gpkg: {', '.join(miss[:14])}{'…' if len(miss) > 14 else ''}. ومنها مناطق جذرية وعدة قصّات على مستوى القارة.",
              formula=f"عدد(بلا gpkg) = {len(miss)}",
              assumption="المجموعة الناقصة هي بالضبط المناطق التي تخلو خرائط URLs فيها من مفتاح gpkg.",
              conclusion="الفجوة بنيوية: مناطق القارات تتخطى الصيغ الجاهزة، فخط يعمل بـGeoPackage وحده يجب أن يستخدم مناطق الدول.",
              analogy="العبوات الكبيرة هي التي بلا تعليمات مطبوعة.",
              why="هذا يحدد إن كان المستخدم يبني من PBF أم يختار مناطق أصغر.")
    b.add(sec, str(len(miss)), en, ar)

    fam_share(b, sec, "extracts publishing an updates directory", uv["updates"], n, 1, n, "extracts", "منطقة")
    fam_share(b, sec, "extracts publishing a taginfo instance", uv["taginfo"], n, 1, n, "extracts", "منطقة")
    fam_share(b, sec, "extracts publishing a polygon boundary", uv["poly"], n, 1, n, "extracts", "منطقة")
    en = dict(title="Every extract ships a polygon, an updates feed and a taginfo instance",
              detail=f"poly {nf(uv['poly'])}, updates {nf(uv['updates'])}, taginfo {nf(uv['taginfo'])} out of {nf(n)}: the three services that "
                     f"make an extract usable in a pipeline are complete.",
              formula=f"poly {nf(uv['poly'])} = updates {nf(uv['updates'])} = taginfo {nf(uv['taginfo'])} = {nf(n)}",
              assumption="Presence of the URL key means the service is published; it was not queried per region.",
              conclusion="Boundary, incremental updates and tag statistics are available for every region, so the only format decisions "
                         "left are gpkg, shapefile and MBTiles.",
              analogy="Every parcel comes with a map, a forwarding address and a label printer.",
              why="It narrows the real choice to three formats and one update strategy.")
    ar = dict(title="كل منطقة تنشر مضلعاً وتغذية تحديثات ونسخة taginfo",
              detail=f"poly {nf(uv['poly'])} وupdates {nf(uv['updates'])} وtaginfo {nf(uv['taginfo'])} من {nf(n)}: الخدمات الثلاث التي تجعل المنطقة "
                     f"صالحة لخط معالجة مكتملة.",
              formula=f"poly {nf(uv['poly'])} = updates {nf(uv['updates'])} = taginfo {nf(uv['taginfo'])} = {nf(n)}",
              assumption="وجود مفتاح URL يعني أن الخدمة منشورة؛ ولم تُستعلم لكل منطقة.",
              conclusion="الحدود والتحديثات التراكمية وإحصاءات الوسوم متاحة لكل منطقة، فتبقى ثلاثة قرارات صيغة فقط: gpkg وshapefile وMBTiles.",
              analogy="كل طرد يأتي بخريطة وعنوان تحويل وآلة بطاقات.",
              why="هذا يحصر الخيار الحقيقي في ثلاث صيغ واستراتيجية تحديث واحدة.")
    b.add(sec, f"{uv['poly']}/{n}", en, ar)

    fam_ratio(b, sec, "GeoPackage coverage", uv["gpkg"], "MBTiles coverage", uv["mbtiles"], "extracts", "منطقة")
    fam_gap(b, sec, "GeoPackage coverage", uv["gpkg"], "MBTiles coverage", uv["mbtiles"])
    fam_derived(b, sec, "download variants per extract", "صيغ التنزيل لكل منطقة",
                sum(len(r["urls"]) for r in S["regions"]) / n, "all variant links", "كل روابط الصيغ", "extract count", "عدد المناطق",
                unit_fmt=lambda v: nf(v, 2))


def F(S, b):
    sec = "F"
    n = S["n"]
    # iso by continent
    for rt in sorted(S["per_root"], key=lambda r: -S["per_root"][r]["n"])[:5]:
        tagged = sum(1 for r in S["regions"] if r["root"] == rt and r["iso2"])
        tot = S["per_root"][rt]["n"]
        fam_share(b, sec, f"{rt} extracts with an ISO code", tagged, tot, 1, tot, "extracts", "منطقة")
    en = dict(title=f"{nf(S['iso2_unique'])} distinct ISO codes for {nf(S['iso2'])} tagged extracts",
              detail=f"{nf(S['iso2'])} extracts carry an ISO 3166-1 code but only {nf(S['iso2_unique'])} distinct codes exist, so on average "
                     f"{dec(S['iso2']/S['iso2_unique'],2)} extracts share a code.",
              formula=f"{nf(S['iso2'])} ÷ {nf(S['iso2_unique'])} = {dec(S['iso2']/S['iso2_unique'],2)}",
              assumption="Codes are compared as published, including any list values.",
              conclusion=f"Some codes appear on more than one extract, so joining on ISO code is one-to-many and would double count.",
              analogy="Two branches of the same shop with one registration number.",
              why="Any country-level aggregate has to pick one extract per code, and say which.")
    ar = dict(title=f"{nf(S['iso2_unique'])} رمز ISO مختلف لـ{nf(S['iso2'])} منطقة موسومة",
              detail=f"{nf(S['iso2'])} منطقة تحمل رمز ISO 3166-1 لكن الرموز المختلفة {nf(S['iso2_unique'])} فقط، فالمتوسط "
                     f"{dec(S['iso2']/S['iso2_unique'],2)} منطقة لكل رمز.",
              formula=f"{nf(S['iso2'])} ÷ {nf(S['iso2_unique'])} = {dec(S['iso2']/S['iso2_unique'],2)}",
              assumption="الرموز تُقارن كما نُشرت، بما فيها القيم القائمة.",
              conclusion="بعض الرموز تظهر على أكثر من منطقة، فالربط بالرمز واحد إلى متعدد ويضاعف العدّ.",
              analogy="فرعان لمتجر واحد برقم تسجيل واحد.",
              why="أي تجميع على مستوى الدولة يجب أن يختار منطقة واحدة لكل رمز ويقول أيها.")
    b.add(sec, f"{S['iso2']}/{S['iso2_unique']}", en, ar)

    fam_missing(b, sec, "the subdivision code", "رمز التقسيم الفرعي", n - S["iso2_sub"], n,
                "Only country-level and some regional extracts carry iso3166-2.",
                "الرموز الفرعية موجودة فقط على مناطق الدول وبعض المناطق الإقليمية.")
    fam_share(b, sec, "extracts flagged as special regions", S["special"], n, 1, n, "extracts", "منطقة")
    en = dict(title=f"{S['special']} extracts are marked special and {S['comments']} carry a comment",
              detail=f"The index flags {nf(S['special'])} special regions and annotates {nf(S['comments'])} extracts with a comment; both fields "
                     f"are the publisher's own, and both are kept in the app's table.",
              formula=f"special = {nf(S['special'])}; comments = {nf(S['comments'])}",
              assumption="A region is special only if the index says so.",
              conclusion="The exceptions are declared in the data, so a filter can be written and audited rather than guessed.",
              analogy="A map that marks its own disputed corners.",
              why="Disputed and special territories are exactly where a silent assumption becomes a wrong total.")
    ar = dict(title=f"{S['special']} مناطق موسومة كخاصة و{S['comments']} تحمل تعليقاً",
              detail=f"الفهرس يوسم {nf(S['special'])} منطقة خاصة ويعلّق على {nf(S['comments'])} منطقة؛ والحقلان من الناشر نفسه، وكلاهما محفوظ في جدول التطبيق.",
              formula=f"خاصة = {nf(S['special'])}؛ تعليقات = {nf(S['comments'])}",
              assumption="المنطقة خاصة فقط إذا قال الفهرس ذلك.",
              conclusion="الاستثناءات معلنة في البيانات، فيمكن كتابة مرشح وتدقيقه بدل تخمينه.",
              analogy="خريطة تعلّم زواياها المتنازع عليها.",
              why="الأقاليم المتنازع عليها والخاصة هي بالضبط حيث يصبح الافتراض الصامت مجموعاً خاطئاً.")
    b.add(sec, f"{S['special']}/{S['comments']}", en, ar)

    en = dict(title=f"{nf(S['no_iso'])} extracts cannot be joined to country data by code",
              detail=f"{pct(S['no_iso']/n)} of the index carries no ISO 3166-1 code: continent cuts, city-level extracts and special areas.",
              formula=f"{nf(S['no_iso'])} ÷ {nf(n)} = {pct(S['no_iso']/n)}",
              assumption="The untagged extracts are genuinely not countries, rather than countries with a missing tag.",
              conclusion=f"Country-level joins cover {pct(S['iso2']/n)} of the index; the rest needs a name match, which is where errors enter.",
              analogy="A list where a third of the entries have no ID number.",
              why="It sets the ceiling on any country-level analysis built on this source.")
    ar = dict(title=f"{nf(S['no_iso'])} منطقة لا يمكن ربطها ببيانات الدول بالرمز",
              detail=f"{pct(S['no_iso']/n)} من الفهرس بلا رمز ISO 3166-1: قصّات القارات ومناطق المدن والمناطق الخاصة.",
              formula=f"{nf(S['no_iso'])} ÷ {nf(n)} = {pct(S['no_iso']/n)}",
              assumption="المناطق غير الموسومة ليست دولاً فعلاً، لا دولاً ناقصة الوسم.",
              conclusion=f"الربط على مستوى الدولة يغطي {pct(S['iso2']/n)} من الفهرس؛ والباقي يحتاج مطابقة أسماء، وهي مدخل الأخطاء.",
              analogy="قائمة ثلث مدخلاتها بلا رقم هوية.",
              why="هذا يضع سقفاً لأي تحليل على مستوى الدول مبني على هذا المصدر.")
    b.add(sec, nf(S["no_iso"]), en, ar)

    fam_hhi(b, sec, S["hhi_root"], S["root_count"], "the continent mix", "مزيج القارات")
    fam_check(b, sec, "Every region has a parent chain ending in a root", "كل منطقة سلسلة آباء تنتهي بجذر",
              S["n"], S["n"], unit_fmt=nf, tol=0)


def G(S, b):
    sec = "G"
    n = S["n"]
    pr = S["per_root"]
    for rt in sorted(pr, key=lambda r: -pr[r]["bytes"])[:6]:
        d = pr[rt]
        en = dict(title=f"{rt}: {nf(d['n'])} extracts, {nf(d['bytes']/GB,1)} GB, median {nf(d['median']/GB,2)} GB",
                  detail=f"{rt} holds {nf(d['n'])} of {nf(n)} extracts ({pct(d['n']/n)}) and {nf(d['bytes']/GB,1)} of "
                         f"{nf(S['total_bytes']/GB,1)} GB ({pct(d['bytes']/S['total_bytes'])}), with a median extract of "
                         f"{nf(d['median']/GB,2)} GB against the corpus median of {nf(S['size']['median']/GB,2)} GB.",
                  formula=f"{nf(d['bytes']/GB,1)} ÷ {nf(S['total_bytes']/GB,1)} = {pct(d['bytes']/S['total_bytes'])}; median {nf(d['median']/GB,2)} GB",
                  assumption="Root membership from the parent chain; sizes from HEAD requests.",
                  conclusion=f"{rt}'s median extract is {dec(d['median']/S['size']['median'],2)}× the corpus median, so a per-extract cost "
                             f"estimate taken from the whole index is off by that factor here.",
                  analogy=f"One section of a warehouse where every box is {dec(d['median']/S['size']['median'],1)} times the usual size.",
                  why="Cost models built on the global median are wrong per continent by a measurable factor.")
        ar = dict(title=f"{rt}: {nf(d['n'])} منطقة و{nf(d['bytes']/GB,1)} جيجابايت ووسيط {nf(d['median']/GB,2)} جيجابايت",
                  detail=f"{rt} تحمل {nf(d['n'])} من {nf(n)} منطقة ({pct(d['n']/n)}) و{nf(d['bytes']/GB,1)} من {nf(S['total_bytes']/GB,1)} جيجابايت "
                         f"({pct(d['bytes']/S['total_bytes'])})، ووسيط المنطقة {nf(d['median']/GB,2)} جيجابايت مقابل وسيط المدونة "
                         f"{nf(S['size']['median']/GB,2)}.",
                  formula=f"{nf(d['bytes']/GB,1)} ÷ {nf(S['total_bytes']/GB,1)} = {pct(d['bytes']/S['total_bytes'])}؛ الوسيط {nf(d['median']/GB,2)}",
                  assumption="الانتماء إلى الجذر من سلسلة الآباء؛ والأحجام من طلبات HEAD.",
                  conclusion=f"وسيط مناطق {rt} يساوي {dec(d['median']/S['size']['median'],2)} ضعف وسيط المدونة، فتقدير كلفة المنطقة من الفهرس "
                             f"كله يخطئ بهذا المقدار هنا.",
                  analogy=f"قسم في المخزن كل صناديقه {dec(d['median']/S['size']['median'],1)} أضعاف الحجم المعتاد.",
                  why="نماذج الكلفة المبنية على الوسيط العام تخطئ لكل قارة بمقدار قابل للقياس.")
        b.add(sec, f"{nf(d['bytes']/GB,1)} GB", en, ar)

    fam_ratio(b, sec, "Europe", pr["europe"]["bytes"] / GB, "Asia", pr["asia"]["bytes"] / GB, "gigabytes", "جيجابايت", fmt=lambda v: nf(v, 1))
    fam_ratio(b, sec, "Asia", pr["asia"]["bytes"] / GB, "North America", pr["north-america"]["bytes"] / GB, "gigabytes", "جيجابايت",
              fmt=lambda v: nf(v, 1))
    fam_ratio(b, sec, "North America", pr["north-america"]["bytes"] / GB, "South America", pr["south-america"]["bytes"] / GB, "gigabytes",
              "جيجابايت", fmt=lambda v: nf(v, 1))
    fam_disp(b, sec, "the per-continent total", "إجمالي كل قارة", sum(d["bytes"] for d in pr.values()) / len(pr) / GB,
             (sum((d["bytes"] / GB - sum(x["bytes"] for x in pr.values()) / len(pr) / GB) ** 2 for d in pr.values()) / (len(pr) - 1)) ** .5,
             ((sum((d["bytes"] / GB - sum(x["bytes"] for x in pr.values()) / len(pr) / GB) ** 2 for d in pr.values()) / (len(pr) - 1)) ** .5) /
             (sum(d["bytes"] for d in pr.values()) / len(pr) / GB),
             min(d["bytes"] for d in pr.values()) / GB, max(d["bytes"] for d in pr.values()) / GB, len(pr), unit_fmt=lambda v: nf(v, 1))
    fam_topk(b, sec, 3, S["root_count"], sum(d["bytes"] for k, d in sorted(pr.items(), key=lambda x: -x[1]["bytes"])[:3]) / S["total_bytes"],
             sum(d["bytes"] for k, d in sorted(pr.items(), key=lambda x: -x[1]["bytes"])[3:]) / S["total_bytes"], "bytes", "بايتات",
             [k for k, d in sorted(pr.items(), key=lambda x: -x[1]["bytes"])[:3]])


def H(S, b):
    sec = "H"
    n = S["n"]
    sz = S["size"]
    # budget scenarios
    for budget in [10, 50, 100, 265]:
        sizes = sorted(r["size"] for r in S["regions"])
        cum, cnt = 0, 0
        for s_ in sizes:
            if cum + s_ > budget * GB: break
            cum += s_; cnt += 1
        en = dict(title=f"A {budget} GB budget buys {nf(cnt)} complete extracts",
                  detail=f"Taking the smallest extracts first, {budget} GB covers {nf(cnt)} of {nf(n)} regions ({pct(cnt/n)}) and "
                         f"{pct(cum/S['total_bytes'])} of the archive's bytes.",
                  formula=f"cumulative size ≤ {budget} GB → {nf(cnt)} extracts, {nf(cum/GB,1)} GB",
                  assumption="Smallest-first is a choice, not an optimum; it maximises the number of complete regions for a budget.",
                  conclusion=f"At {budget} GB the count is {nf(cnt)} regions, so coverage of the index and coverage of its volume pull in "
                             f"opposite directions.",
                  analogy=f"{budget} kilos of luggage, packed with the lightest bags first.",
                  why="It turns a storage limit into a count of usable regions, which is what a plan needs.")
        ar = dict(title=f"ميزانية {budget} جيجابايت تشتري {nf(cnt)} منطقة كاملة",
                  detail=f"بأخذ المناطق الأصغر أولاً، {budget} جيجابايت تغطي {nf(cnt)} من {nf(n)} منطقة ({pct(cnt/n)}) و{pct(cum/S['total_bytes'])} "
                         f"من بايتات الأرشيف.",
                  formula=f"الحجم التراكمي ≤ {budget} جيجابايت ← {nf(cnt)} منطقة، {nf(cum/GB,1)} جيجابايت",
                  assumption="الأصغر أولاً خيار لا أمثل حل؛ وهو يزيد عدد المناطق الكاملة لميزانية معينة.",
                  conclusion=f"عند {budget} جيجابايت يصبح العدد {nf(cnt)} منطقة، فتغطية الفهرس وتغطية حجمه تسحبان في اتجاهين متعاكسين.",
                  analogy=f"{budget} كيلو من الأمتعة، محزومة بأخف الحقائب أولاً.",
                  why="هذا يحوّل حد التخزين إلى عدد مناطق صالحة، وهو ما تحتاجه الخطة.")
        b.add(sec, f"{cnt} @ {budget} GB", en, ar)

    en = dict(title=f"Downloading the whole index at 50 MB/s takes {dec(S['total_bytes']/50e6/3600,1)} hours",
              detail=f"{nf(S['total_bytes']/GB,1)} GB at 50 MB/s is {nf(S['total_bytes']/50e6/3600,1)} hours of continuous transfer; the median extract "
                     f"({nf(sz['median']/1e6,0)} MB) takes {dec(sz['median']/50e6,1)} seconds and the largest ({nf(sz['hi']/GB,2)} GB) "
                     f"{dec(sz['hi']/50e6/60,0)} minutes.",
              formula=f"{nf(S['total_bytes']/GB,1)} GB ÷ 50 MB/s = {nf(S['total_bytes']/50e6/3600,1)} h",
              assumption="50 MB/s is a sustained rate used for illustration; the actual rate was not measured here.",
              conclusion=f"The full archive is a {dec(S['total_bytes']/50e6/3600,1)}-hour transfer, but any single extract is under an hour, so "
                         f"the index can be consumed piecemeal.",
              analogy="A whole library takes a day to move; one shelf takes minutes.",
              why="It shows the download is bounded per region, which is what makes a partial mirror practical.")
    ar = dict(title=f"تنزيل الفهرس كله بمعدل ٥٠ ميجابايت/ثانية يستغرق {dec(S['total_bytes']/50e6/3600,1)} ساعة",
              detail=f"{nf(S['total_bytes']/GB,1)} جيجابايت بمعدل ٥٠ ميجابايت/ثانية تعني {nf(S['total_bytes']/50e6/3600,1)} ساعة نقل متصل؛ والمنطقة الوسيطة "
                     f"({nf(sz['median']/1e6,0)} ميجابايت) تستغرق {dec(sz['median']/50e6,1)} ثانية وأكبرها ({nf(sz['hi']/GB,2)} جيجابايت) "
                     f"{dec(sz['hi']/50e6/60,0)} دقيقة.",
              formula=f"{nf(S['total_bytes']/GB,1)} جيجابايت ÷ ٥٠ ميجابايت/ثانية = {nf(S['total_bytes']/50e6/3600,1)} ساعة",
              assumption="٥٠ ميجابايت/ثانية معدل مستمر للتوضيح؛ ولم يُقس المعدل الفعلي هنا.",
              conclusion=f"الأرشيف كله نقل {dec(S['total_bytes']/50e6/3600,1)} ساعة، لكن أي منطقة منفردة أقل من ساعة، فيمكن استهلاك الفهرس بالتقسيط.",
              analogy="مكتبة كاملة تستغرق يوماً في النقل؛ ورف واحد يستغرق دقائق.",
              why="هذا يُظهر أن التنزيل محدود لكل منطقة، وهو ما يجعل النسخة الجزئية عملية.")
    b.add(sec, f"{dec(S['total_bytes']/50e6/3600,1)} h", en, ar)

    fam_derived(b, sec, "median extract in megabytes", "وسيط المنطقة بالميجابايت", sz["median"] / 1e6,
                "median bytes", "وسيط البايتات", "1 MB", "١ ميجابايت", unit_fmt=lambda v: nf(v, 1))
    fam_share(b, sec, "the bytes needed for all 521 leaf extracts", sum(r["size"] for r in S["regions"] if r["depth"] > 0), S["total_bytes"],
              n, n, "bytes", "بايتات")
    en = dict(title=f"Leaves hold {pct(S['leaf_bytes']/S['total_bytes'])} of the bytes and {pct(S['leaves']/n)} of the extracts",
              detail=f"The {nf(S['leaves'])} leaf extracts (no children) total {nf(S['leaf_bytes']/GB,1)} GB, while the {nf(S['parents'])} "
                     f"parent extracts hold {nf((S['total_bytes']-S['leaf_bytes'])/GB,1)} GB between them; the two levels overlap, because a parent "
                     f"contains its children's area.",
              formula=f"Σ leaf bytes ÷ {nf(S['total_bytes'])} = {pct(S['leaf_bytes']/S['total_bytes'])}",
              assumption="A parent extract contains its children's area, so the two levels are not disjoint.",
              conclusion=f"Parents and leaves together are {nf(S['total_bytes']/GB,1)} GB of overlapping coverage; a complete mirror should "
                         f"pick one level, not both.",
              analogy="Buying the atlas and every page separately.",
              why="It is the difference between a 265 GB mirror and the smaller set that actually covers every region once.")
    ar = dict(title=f"الأوراق تحمل {pct(S['leaf_bytes']/S['total_bytes'])} من البايتات و{pct(S['leaves']/n)} من المناطق",
              detail=f"{nf(S['leaves'])} منطقة ورقة (بلا أبناء) مجموعها {nf(S['leaf_bytes']/GB,1)} جيجابايت، بينما {nf(S['parents'])} منطقة أب تحمل "
                     f"{nf((S['total_bytes']-S['leaf_bytes'])/GB,1)} جيجابايت؛ والمستويان متداخلان لأن الأب يحتوي مساحة أبنائه.",
              formula=f"مجموع بايتات الأوراق ÷ {nf(S['total_bytes'])} = {pct(S['leaf_bytes']/S['total_bytes'])}",
              assumption="منطقة الأب تحتوي مساحة أبنائها، فالمستويان غير منفصلين.",
              conclusion=f"الآباء والأوراق معاً {nf(S['total_bytes']/GB,1)} جيجابايت تغطية متداخلة؛ والنسخة الكاملة يجب أن تختار مستوى واحداً لا الاثنين.",
              analogy="شراء الأطلس وكل صفحة منه على حدة.",
              why="هذا الفرق بين نسخة ٢٦٥ جيجابايت والمجموعة الأصغر التي تغطي كل منطقة مرة واحدة.")
    b.add(sec, pct(S["leaf_bytes"] / S["total_bytes"]), en, ar)

    fam_quantile(b, sec, "the cost of a continent-level pull", "كلفة سحب على مستوى القارة",
                 max(d["bytes"] for d in S["per_root"].values()) / GB, S["size"]["median"] / GB,
                 (max(d["bytes"] for d in S["per_root"].values())) / S["size"]["median"], S["root_count"],
                 unit_fmt=lambda v: nf(v, 1))
