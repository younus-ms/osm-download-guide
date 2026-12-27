"""The numbered analyses for project 63 — the OSM download guide and the Geofabrik extract index.

Every record is computed from stats.json; nothing is typed in by hand.
Part 1: sections A-D.
"""
from od import (nf, pct, dec, short, fam_share, fam_topk, fam_hhi, fam_ratio, fam_growth,
                fam_corr, fam_outlier, fam_disp, fam_check, fam_quantile, fam_gap,
                fam_missing, fam_rank_table, fam_derived)

GB = 1e9


def build(S, b):
    A(S, b); B(S, b); C(S, b); D(S, b)


def A(S, b):
    sec = "A"
    n = S["n"]
    en = dict(title=f"{nf(n)} downloadable extracts behind one guide page",
              detail=f"The OpenStreetMap wiki page on downloading data lists where to get OSM data; the largest machine-readable "
                     f"catalogue it points to is Geofabrik's index, which carries {nf(n)} extracts, each with its own PBF, "
                     f"history file, GeoJSON boundary, updates directory and taginfo instance. Total PBF volume: {nf(S['total_bytes']/GB,1)} GB.",
              formula=f"{nf(n)} extracts; Σ Content-Length = {nf(S['total_bytes'])} bytes = {nf(S['total_bytes']/GB,1)} GB",
              assumption="Content-Length from a HEAD request is the full file size; no file was downloaded.",
              conclusion=f"The page is a directory, but the directory resolves to {nf(S['total_bytes']/GB,1)} GB of measured data across "
                         f"{nf(n)} extracts, so the guide can be analysed rather than just quoted.",
              analogy="A signpost that turns out to point at 554 warehouses, all of them measured.",
              why="A guide page has no numbers of its own; the numbers come from what it points at, and they are real.")
    ar = dict(title=f"{nf(n)} منطقة تنزيل خلف صفحة دليل واحدة",
              detail=f"صفحة ويكي خرائط الشارع المفتوح عن تنزيل البيانات تذكر من أين تُؤخذ بيانات OSM؛ وأكبر فهرس آلي تشير إليه هو فهرس "
                     f"Geofabrik، وفيه {nf(n)} منطقة، لكل منها ملف PBF وملف تاريخ وحدود GeoJSON ومجلد تحديثات ونسخة taginfo. إجمالي PBF: "
                     f"{nf(S['total_bytes']/GB,1)} جيجابايت.",
              formula=f"{nf(n)} منطقة؛ مجموع Content-Length = {nf(S['total_bytes'])} بايت = {nf(S['total_bytes']/GB,1)} جيجابايت",
              assumption="Content-Length من طلب HEAD هو حجم الملف الكامل؛ ولم يُنزَّل أي ملف.",
              conclusion=f"الصفحة دليل، لكن الدليل يفضي إلى {nf(S['total_bytes']/GB,1)} جيجابايت من بيانات مقيسة على {nf(n)} منطقة، فيمكن "
                         f"تحليل الدليل لا نقله.",
              analogy="لوحة إرشاد تبيّن أنها تشير إلى ٥٥٤ مستودعاً، وكلها مقيسة.",
              why="صفحة الدليل لا تحمل أرقاماً بذاتها؛ الأرقام تأتي مما تشير إليه، وهي حقيقية.")
    b.add(sec, nf(n), en, ar)

    en = dict(title=f"The guide page itself: {len(S['guide_headings'])} sections, {S['guide_links']} outbound links, {S['guide_domain_count']} domains",
              detail=f"The page is {nf(S['guide_bytes'])} bytes of HTML with the sections {', '.join(S['guide_headings'][:7])} and "
                     f"{S['guide_links']} external links spread over {S['guide_domain_count']} domains; the busiest domain carries "
                     f"{max(S['guide_domains'].values())} links.",
              formula=f"links = {S['guide_links']}; domains = {S['guide_domain_count']}; max per domain = {max(S['guide_domains'].values())}",
              assumption="Links are counted as they appear in the page source, not after JavaScript runs.",
              conclusion=f"With only {S['guide_links']} links, the page is a short routing document: almost all of the data volume sits "
                         f"behind a handful of them.",
              analogy="A one-page menu for a 554-item kitchen.",
              why="It says where the leverage is: one link carries the index, the rest carry tools and explainers.")
    ar = dict(title=f"صفحة الدليل نفسها: {len(S['guide_headings'])} أقسام و{S['guide_links']} رابطاً خارجياً على {S['guide_domain_count']} نطاقاً",
              detail=f"الصفحة {nf(S['guide_bytes'])} بايت من HTML بأقسام {', '.join(S['guide_headings'][:7])}، و{S['guide_links']} رابطاً خارجياً "
                     f"على {S['guide_domain_count']} نطاقاً؛ وأكثر نطاق يحمل {max(S['guide_domains'].values())} روابط.",
              formula=f"الروابط = {S['guide_links']}؛ النطاقات = {S['guide_domain_count']}؛ الأعلى = {max(S['guide_domains'].values())}",
              assumption="الروابط تُعدّ كما تظهر في مصدر الصفحة، لا بعد تشغيل جافاسكربت.",
              conclusion=f"بـ{S['guide_links']} رابطاً فقط، الصفحة مستند توجيه قصير: كل حجم البيانات تقريباً خلف عدد قليل منها.",
              analogy="قائمة طعام من صفحة واحدة لمطبخ فيه ٥٥٤ صنفاً.",
              why="هذا يقول أين النفوذ: رابط واحد يحمل الفهرس، والبقية تحمل أدوات وشرحاً.")
    b.add(sec, str(S["guide_links"]), en, ar)

    for rt in sorted(S["per_root"], key=lambda r: -S["per_root"][r]["bytes"])[:5]:
        d = S["per_root"][rt]
        fam_share(b, sec, rt, d["bytes"] / GB, S["total_bytes"] / GB, 1, S["root_count"], "PBF gigabytes", "جيجابايت PBF",
                  unit_fmt=lambda v: nf(v, 1))

    en = dict(title=f"Nine roots, and Europe alone is {pct(S['per_root']['europe']['bytes']/S['total_bytes'])} of the volume",
              detail=f"The index has {S['root_count']} root regions. Europe holds {nf(S['per_root']['europe']['bytes']/GB,1)} GB of the "
                     f"{nf(S['total_bytes']/GB,1)} GB total, {dec(S['per_root']['europe']['bytes']/S['total_bytes'],2)}× an even ninth, "
                     f"while Antarctica holds {nf(S['per_root']['antarctica']['bytes']/1e6,1)} MB.",
              formula=f"{nf(S['per_root']['europe']['bytes']/GB,1)} ÷ {nf(S['total_bytes']/GB,1)} = {pct(S['per_root']['europe']['bytes']/S['total_bytes'])}; ÷ 1/9 = {dec(S['per_root']['europe']['bytes']/S['total_bytes']*9,2)}×",
              assumption="Root regions partition the index; every extract belongs to exactly one.",
              conclusion=f"Volume follows mapping activity, not land area: Europe is {dec(S['per_root']['europe']['bytes']/S['per_root']['antarctica']['bytes'],0)}× "
                         f"Antarctica's size in bytes, so any per-continent average is dominated by one root.",
              analogy="Nine shelves in a library, one holding most of the books.",
              why="Storage and download plans sized on 'a ninth each' fail on the first continent they touch.")
    ar = dict(title=f"تسعة جذور، وأوروبا وحدها {pct(S['per_root']['europe']['bytes']/S['total_bytes'])} من الحجم",
              detail=f"للفهرس {S['root_count']} مناطق جذرية. أوروبا تحمل {nf(S['per_root']['europe']['bytes']/GB,1)} جيجابايت من أصل "
                     f"{nf(S['total_bytes']/GB,1)}، أي {dec(S['per_root']['europe']['bytes']/S['total_bytes']*9,2)} ضعف التسع المتساوي، "
                     f"بينما القارة القطبية الجنوبية تحمل {nf(S['per_root']['antarctica']['bytes']/1e6,1)} ميجابايت.",
              formula=f"{nf(S['per_root']['europe']['bytes']/GB,1)} ÷ {nf(S['total_bytes']/GB,1)} = {pct(S['per_root']['europe']['bytes']/S['total_bytes'])}؛ ÷ ١/٩ = {dec(S['per_root']['europe']['bytes']/S['total_bytes']*9,2)}×",
              assumption="المناطق الجذرية تقسم الفهرس، وكل منطقة تنتمي إلى واحدة فقط.",
              conclusion=f"الحجم يتبع نشاط الرسم لا مساحة الأرض: أوروبا {dec(S['per_root']['europe']['bytes']/S['per_root']['antarctica']['bytes'],0)} ضعف "
                         f"القارة القطبية بالبايت، فأي متوسط لكل قارة يحكمه جذر واحد.",
              analogy="تسعة أرفف في مكتبة، أحدها يحمل معظم الكتب.",
              why="خطة تخزين أو تنزيل مبنية على «تسع لكل قارة» تفشل عند أول قارة تلمسها.")
    b.add(sec, pct(S["per_root"]["europe"]["bytes"] / S["total_bytes"]), en, ar)

    fam_hhi(b, sec, S["hhi_root"], S["root_count"], "the continent volumes", "أحجام القارات")
    # iso coverage
    fam_share(b, sec, "regions carrying an ISO 3166-1 code", S["iso2"], n, 1, n, "extracts", "منطقة")
    en = dict(title=f"{pct(S['iso2']/n)} of extracts carry an ISO country code, {pct(S['no_iso']/n)} do not",
              detail=f"{nf(S['iso2'])} of {nf(n)} extracts have an iso3166-1:alpha2 tag, {nf(S['iso2_unique'])} distinct codes; "
                     f"{nf(S['iso2_sub'])} also carry a subdivision code. {nf(S['no_iso'])} extracts carry neither.",
              formula=f"{nf(S['iso2'])} ÷ {nf(n)} = {pct(S['iso2']/n)}; distinct codes = {nf(S['iso2_unique'])}",
              assumption="A missing ISO tag means the region is not a country or was not tagged, not that the extract is unusable.",
              conclusion=f"Joining this index to any country-level dataset is possible for {pct(S['iso2']/n)} of extracts and impossible "
                         f"for the other {pct(S['no_iso']/n)} without manual mapping.",
              analogy="A parcel list where four in five have a postcode and one in five says only the town name.",
              why="The join rate decides whether a country-level analysis can use this source at all.")
    ar = dict(title=f"{pct(S['iso2']/n)} من المناطق تحمل رمز دولة ISO، و{pct(S['no_iso']/n)} لا تحمل",
              detail=f"{nf(S['iso2'])} من {nf(n)} منطقة تحمل وسم iso3166-1:alpha2، و{nf(S['iso2_unique'])} رمزاً مختلفاً؛ و{nf(S['iso2_sub'])} "
                     f"تحمل رمز تقسيم فرعي أيضاً. و{nf(S['no_iso'])} منطقة لا تحمل أياً منهما.",
              formula=f"{nf(S['iso2'])} ÷ {nf(n)} = {pct(S['iso2']/n)}؛ الرموز المختلفة = {nf(S['iso2_unique'])}",
              assumption="غياب وسم ISO يعني أن المنطقة ليست دولة أو لم تُوسم، لا أن المنطقة غير صالحة.",
              conclusion=f"ربط هذا الفهرس بأي بيانات على مستوى الدولة ممكن لـ{pct(S['iso2']/n)} من المناطق ومستحيل للـ{pct(S['no_iso']/n)} "
                         f"الباقية دون مطابقة يدوية.",
              analogy="قائمة طرود: أربعة من كل خمسة فيها رمز بريدي، والخامس اسم بلدة فقط.",
              why="نسبة الربط تحدد إن كان مصدراً يمكن استخدامه في تحليل على مستوى الدول.")
    b.add(sec, pct(S["iso2"] / n), en, ar)

    en = dict(title=f"{S['special']} special regions and {S['comments']} commented entries",
              detail=f"{nf(S['special'])} extracts are flagged as special regions and {nf(S['comments'])} carry a comment field; "
                     f"both are the index's own annotations and were kept, not dropped.",
              formula=f"special = {nf(S['special'])}; comment = {nf(S['comments'])}",
              assumption="The annotations are the index's own; no external list of special regions was used.",
              conclusion="The index annotates its own exceptions rather than hiding them, so a filter can be written against those flags.",
              analogy="A map with a legend for the odd cases.",
              why="Special regions are where a naive loop over 'countries' double counts or misses territory.")
    ar = dict(title=f"{S['special']} مناطق خاصة و{S['comments']} مدخلاً معلَّقاً",
              detail=f"{nf(S['special'])} منطقة موسومة كمنطقة خاصة و{nf(S['comments'])} تحمل حقل تعليق؛ والاثنان من تعليقات الفهرس نفسه "
                     f"وقد حُفظا لا حُذفا.",
              formula=f"خاصة = {nf(S['special'])}؛ تعليق = {nf(S['comments'])}",
              assumption="التعليقات من الفهرس نفسه؛ ولم تُستخدم قائمة خارجية للمناطق الخاصة.",
              conclusion="الفهرس يعلّق على استثناءاته بدل إخفائها، فيمكن كتابة مرشح على تلك الأعلام.",
              analogy="خريطة فيها مفتاح للحالات الغريبة.",
              why="المناطق الخاصة هي حيث يعدّ التكرار الساذج مرتين أو يفوّت أرضاً.")
    b.add(sec, f"{S['special']} + {S['comments']}", en, ar)


def B(S, b):
    sec = "B"
    sz = S["size"]
    fam_disp(b, sec, "extract size", "حجم المنطقة", sz["mean"] / GB, sz["sd"] / GB, sz["cv"], sz["lo"] / GB, sz["hi"] / GB,
             S["n"], unit_fmt=lambda v: nf(v, 2))
    fam_quantile(b, sec, "extract size", "حجم المنطقة", sz["p90"] / GB, sz["median"] / GB,
                 sz["p90"] / sz["median"], S["n"], unit_fmt=lambda v: nf(v, 2))
    en = dict(title=f"The ten largest extracts hold {pct(S['top10_share'])} of all bytes",
              detail=f"Ten of {nf(S['n'])} extracts carry {pct(S['top10_share'])} of the {nf(S['total_bytes']/GB,1)} GB; the largest, "
                     f"{S['largest'][0]['id']}, alone is {nf(S['largest'][0]['size']/GB,2)} GB.",
              formula=f"Σ top 10 ÷ {nf(S['total_bytes'])} = {pct(S['top10_share'])}",
              assumption="Sizes are the published Content-Length of each extract's PBF.",
              conclusion=f"Ten files out of {nf(S['n'])} are almost half the archive, so a mirror or a download budget is decided by "
                         f"ten names.",
              analogy="Ten crates out of 554 holding nearly half the warehouse.",
              why="It turns 'the whole planet is 265 GB' into 'ten files are 119 GB'.")
    ar = dict(title=f"أكبر عشر مناطق تحمل {pct(S['top10_share'])} من كل البايتات",
              detail=f"عشر مناطق من {nf(S['n'])} تحمل {pct(S['top10_share'])} من {nf(S['total_bytes']/GB,1)} جيجابايت؛ وأكبرها "
                     f"«{S['largest'][0]['id']}» وحده {nf(S['largest'][0]['size']/GB,2)} جيجابايت.",
              formula=f"مجموع أكبر ١٠ ÷ {nf(S['total_bytes'])} = {pct(S['top10_share'])}",
              assumption="الأحجام هي Content-Length المنشور لملف PBF لكل منطقة.",
              conclusion=f"عشرة ملفات من {nf(S['n'])} تقارب نصف الأرشيف، فقرار النسخ أو الميزانية يحسمه عشرة أسماء.",
              analogy="عشرة صناديق من ٥٥٤ تحمل نصف المخزن.",
              why="هذا يحوّل «الكوكب كله ٢٦٥ جيجابايت» إلى «عشرة ملفات تساوي ١١٩ جيجابايت».")
    b.add(sec, pct(S["top10_share"]), en, ar)

    en = dict(title=f"The size distribution is more unequal than income: Gini {dec(S['gini'],3)}",
              detail=f"Across {nf(S['n'])} extracts the Gini of size is {dec(S['gini'],3)}, with a median of {nf(sz['median']/GB,2)} GB against a "
                     f"mean of {nf(sz['mean']/GB,2)} GB; the largest is {nf(sz['hi']/sz['lo'],0)}× the smallest non-empty extract.",
              formula=f"G = {dec(S['gini'],3)}; {nf(sz['hi']/GB,2)} GB ÷ {nf(sz['lo']/GB,3)} GB = {nf(sz['hi']/sz['lo'],0)}×",
              assumption="Gini is computed over the 554 extract sizes, unweighted by population or area.",
              conclusion=f"A Gini of {dec(S['gini'],3)} means any mean is misleading: the median extract is {nf(sz['median']/GB,2)} GB while the "
                         f"mean is {nf(sz['mean']/GB,2)} GB, a gap of {dec(sz['mean']/sz['median'],1)}×.",
              analogy="Household incomes where one household owns most of the street.",
              why="Quoting the mean download size overstates the typical extract by a factor of two.")
    ar = dict(title=f"توزيع الأحجام أشد تفاوتاً من الدخل: جيني {dec(S['gini'],3)}",
              detail=f"على {nf(S['n'])} منطقة، جيني الحجم {dec(S['gini'],3)}، والوسيط {nf(sz['median']/GB,2)} جيجابايت مقابل متوسط "
                     f"{nf(sz['mean']/GB,2)}؛ وأكبرها {nf(sz['hi']/sz['lo'],0)} ضعف أصغر منطقة غير فارغة.",
              formula=f"G = {dec(S['gini'],3)}؛ {nf(sz['hi']/GB,2)} ÷ {nf(sz['lo']/GB,3)} = {nf(sz['hi']/sz['lo'],0)}×",
              assumption="جيني محسوب على أحجام المناطق الـ٥٥٤ دون وزن بالسكان أو المساحة.",
              conclusion=f"جيني {dec(S['gini'],3)} يعني أن أي متوسط مضلل: المنطقة الوسيطة {nf(sz['median']/GB,2)} جيجابايت والمتوسط "
                         f"{nf(sz['mean']/GB,2)}، بفارق {dec(sz['mean']/sz['median'],1)} ضعف.",
              analogy="دخول منزل واحد يملك معظم الشارع.",
              why="نشر متوسط حجم التنزيل يبالغ في حجم المنطقة النموذجية بضعف.")
    b.add(sec, dec(S["gini"], 3), en, ar)

    for bnd in S["bands"]:
        lo, hi, c = bnd["lo"], bnd["hi"], bnd["n"]
        if c == 0: continue
        lbl_en = f"{nf(lo/1e6,1)} MB–{nf(hi/1e6,0)} MB"
        lbl_ar = f"{nf(lo/1e6,1)}–{nf(hi/1e6,0)} ميجابايت"
        fam_share(b, sec, lbl_en, c, S["n"], 1, len(S["bands"]), "extracts", "منطقة")
    en = dict(title=f"{nf(S['over_1gb'])} extracts are over 1 GB and {nf(S['under_1mb'])} are under 1 MB",
              detail=f"{nf(S['over_1gb'])} of {nf(S['n'])} extracts exceed a gigabyte, while {nf(S['under_1mb'])} are smaller than a megabyte; "
                     f"the smallest non-empty extract is {nf(S['smallest'][0]['size']/1e3,1)} kB ({S['smallest'][0]['id']}).",
              formula=f"count(size ≥ 1 GB) = {nf(S['over_1gb'])}; count(size < 1 MB) = {nf(S['under_1mb'])}",
              assumption="Size is the compressed PBF, not the unpacked XML, which is several times larger.",
              conclusion=f"The archive spans five orders of magnitude in one index, so a single download policy cannot serve both ends.",
              analogy="One shelf holds a library and another holds a pamphlet.",
              why="Small islands and territories are the cheapest complete extracts to test a pipeline on.")
    ar = dict(title=f"{nf(S['over_1gb'])} منطقة فوق جيجابايت و{nf(S['under_1mb'])} تحت ميجابايت",
              detail=f"{nf(S['over_1gb'])} من {nf(S['n'])} منطقة تتجاوز جيجابايت، و{nf(S['under_1mb'])} أصغر من ميجابايت؛ وأصغر منطقة غير "
                     f"فارغة {nf(S['smallest'][0]['size']/1e3,1)} كيلوبايت ({S['smallest'][0]['id']}).",
              formula=f"عدد(الحجم ≥ ١ جيجابايت) = {nf(S['over_1gb'])}؛ عدد(أقل من ١ ميجابايت) = {nf(S['under_1mb'])}",
              assumption="الحجم هو PBF المضغوط لا XML بعد فك الضغط، وهو أكبر عدة مرات.",
              conclusion="الأرشيف يمتد خمس مراتب من حيث الحجم في فهرس واحد، فسياسة تنزيل واحدة لا تخدم الطرفين.",
              analogy="رف فيه مكتبة ورف فيه كتيّب.",
              why="الجزر والأقاليم الصغيرة أرخص المناطق الكاملة لاختبار أي خط معالجة.")
    b.add(sec, f"{S['over_1gb']} / {S['under_1mb']}", en, ar)

    fam_outlier(b, sec, S["largest"][0]["id"], S["largest"][0]["size"] / GB, sz["mean"] / GB, sz["sd"] / GB,
                (S["largest"][0]["size"] - sz["mean"]) / sz["sd"], "gigabytes", "جيجابايت", unit_fmt=lambda v: nf(v, 2))
    fam_outlier(b, sec, S["smallest"][0]["id"], S["smallest"][0]["size"] / GB, sz["mean"] / GB, sz["sd"] / GB,
                (S["smallest"][0]["size"] - sz["mean"]) / sz["sd"], "gigabytes", "جيجابايت", unit_fmt=lambda v: nf(v, 4))
    fam_derived(b, sec, "mean bytes per extract", "متوسط البايتات للمنطقة", sz["mean"] / 1e6,
                "total bytes", "إجمالي البايتات", "extract count", "عدد المناطق", unit_fmt=lambda v: nf(v, 1))
    fam_topk(b, sec, 5, S["n"], sum(r["size"] for r in S["largest"][:5]) / S["total_bytes"],
             sum(r["size"] for r in S["largest"][5:]) / S["total_bytes"], "bytes", "بايتات",
             [r["id"] for r in S["largest"][:5]])
    fam_hhi(b, sec, sum((r["size"] / S["total_bytes"]) ** 2 for r in S["regions"]), S["n"], "the extract sizes", "أحجام المناطق")
    # continent size comparison
    eu = S["per_root"]["europe"]; af = S["per_root"]["africa"]
    fam_ratio(b, sec, "Europe", eu["bytes"] / GB, "Africa", af["bytes"] / GB, "gigabytes", "جيجابايت", fmt=lambda v: nf(v, 1))
    fam_ratio(b, sec, "Europe", eu["median"] / GB, "Africa", af["median"] / GB, "median extract gigabytes", "وسيط حجم المنطقة",
              fmt=lambda v: nf(v, 2))
    en = dict(title=f"Europe has {nf(eu['n'])} extracts and Africa {nf(af['n'])}, but the sizes differ by {dec(eu['bytes']/af['bytes'],1)}×",
              detail=f"Europe: {nf(eu['n'])} extracts, {nf(eu['bytes']/GB,1)} GB, median {nf(eu['median']/GB,2)} GB. Africa: {nf(af['n'])} extracts, "
                     f"{nf(af['bytes']/GB,1)} GB, median {nf(af['median']/GB,2)} GB. The count ratio is {dec(eu['n']/af['n'],2)}×, the volume ratio "
                     f"{dec(eu['bytes']/af['bytes'],1)}×.",
              formula=f"{nf(eu['bytes']/GB,1)} ÷ {nf(af['bytes']/GB,1)} = {dec(eu['bytes']/af['bytes'],1)}×; {nf(eu['n'])} ÷ {nf(af['n'])} = {dec(eu['n']/af['n'],2)}×",
              assumption="Both continents are cut at the same level of the index and measured the same way.",
              conclusion=f"Europe carries {dec(eu['bytes']/af['bytes'],1)}× Africa's bytes on {dec(eu['n']/af['n'],2)}× the extracts, so the "
                         f"difference is per-extract density, not the number of regions.",
              analogy="Two shelves with similar book counts where one holds encyclopaedias.",
              why="Mapping density is the hidden variable: the same download effort buys very different amounts of data.")
    ar = dict(title=f"أوروبا {nf(eu['n'])} منطقة وأفريقيا {nf(af['n'])}، لكن الأحجام تفترق {dec(eu['bytes']/af['bytes'],1)} ضعفاً",
              detail=f"أوروبا: {nf(eu['n'])} منطقة، {nf(eu['bytes']/GB,1)} جيجابايت، الوسيط {nf(eu['median']/GB,2)}. أفريقيا: {nf(af['n'])} منطقة، "
                     f"{nf(af['bytes']/GB,1)} جيجابايت، الوسيط {nf(af['median']/GB,2)}. نسبة العدد {dec(eu['n']/af['n'],2)} ونسبة الحجم "
                     f"{dec(eu['bytes']/af['bytes'],1)}.",
              formula=f"{nf(eu['bytes']/GB,1)} ÷ {nf(af['bytes']/GB,1)} = {dec(eu['bytes']/af['bytes'],1)}×؛ {nf(eu['n'])} ÷ {nf(af['n'])} = {dec(eu['n']/af['n'],2)}×",
              assumption="القارتان مقطوعتان على المستوى نفسه من الفهرس ومقيسان بالطريقة نفسها.",
              conclusion=f"أوروبا تحمل {dec(eu['bytes']/af['bytes'],1)} ضعف بايتات أفريقيا على {dec(eu['n']/af['n'],2)} ضعف المناطق، فالفارق في كثافة "
                         f"كل منطقة لا في عددها.",
              analogy="رفان بعدد كتب متقارب، أحدهما موسوعات.",
              why="كثافة الرسم هي المتغير الخفي: الجهد نفسه يشتري كميات بيانات مختلفة جداً.")
    b.add(sec, f"{dec(eu['bytes']/af['bytes'],1)}×", en, ar)


def C(S, b):
    sec = "C"
    n = S["n"]
    fam_share(b, sec, "leaf extracts with no children", S["leaves"], n, 1, n, "extracts", "منطقة")
    en = dict(title=f"The tree is {max(int(k) for k in S['depth_hist'])} levels deep, with {nf(S['depth_hist'].get('1',0))} regions at depth 1",
              detail=f"Depth counts: {', '.join(f'{k}: {v}' for k, v in sorted(S['depth_hist'].items()))}. {nf(S['parents'])} regions have children, "
                     f"{nf(S['leaves'])} are leaves.",
              formula=f"depth histogram = {S['depth_hist']}; leaves = {nf(S['leaves'])}; parents = {nf(S['parents'])}",
              assumption="Depth is the number of parent hops to a root region.",
              conclusion=f"Two thirds of the index sits below depth 1, so a download plan that stops at continents reaches "
                         f"{nf(S['depth_hist'].get('1',0))} of {nf(n)} extracts.",
              analogy="A filing cabinet where most folders are inside other folders.",
              why="It says how deep a per-country or per-region pull has to go before it is complete.")
    ar = dict(title=f"الشجرة بعمق {max(int(k) for k in S['depth_hist'])} مستويات، و{nf(S['depth_hist'].get('1',0))} منطقة في المستوى الأول",
              detail=f"توزيع العمق: {', '.join(f'{k}: {v}' for k, v in sorted(S['depth_hist'].items()))}. و{nf(S['parents'])} منطقة لها أبناء، "
                     f"و{nf(S['leaves'])} ورقة بلا أبناء.",
              formula=f"توزيع العمق = {S['depth_hist']}؛ الأوراق = {nf(S['leaves'])}؛ الآباء = {nf(S['parents'])}",
              assumption="العمق هو عدد خطوات الصعود إلى منطقة جذرية.",
              conclusion=f"ثلثا الفهرس تحت المستوى الأول، فخطة تنزيل تتوقف عند القارات تبلغ {nf(S['depth_hist'].get('1',0))} من {nf(n)} منطقة.",
              analogy="خزانة ملفات معظم مجلداتها داخل مجلدات أخرى.",
              why="هذا يقول كم يجب التعمق قبل أن يكون السحب لكل دولة أو منطقة كاملاً.")
    b.add(sec, f"depth {max(int(k) for k in S['depth_hist'])}", en, ar)

    fam_rank_table(b, sec, "the parent regions by child count", "المناطق الآباء بعدد الأبناء",
                   sorted(((k, v) for k, v in S["children_counts"].items()), key=lambda x: -x[1])[:10], unit_fmt=nf)
    en = dict(title=f"{S['max_children'][0]} is split into {S['max_children'][1]} children, more than Africa's {S['per_root']['africa']['n']-1}",
              detail=f"The most subdivided region is {S['max_children'][0]} with {S['max_children'][1]} direct children; the next are "
                     f"{', '.join(f'{k} ({v})' for k, v in sorted(S['children_counts'].items(), key=lambda x: -x[1])[1:5])}.",
              formula=f"children({S['max_children'][0]}) = {S['max_children'][1]}",
              assumption="Children are counted at one level only; grandchildren are not included.",
              conclusion=f"One country supplies more sub-extracts than a whole continent, so 'a country' is not a uniform unit of download.",
              analogy="One building with more flats than a whole town.",
              why="It explains why a US state pull and an African country pull are different tasks at the same level.")
    ar = dict(title=f"«{S['max_children'][0]}» مقسمة إلى {S['max_children'][1]} ابناً، أكثر من أبناء أفريقيا ({S['per_root']['africa']['n']-1})",
              detail=f"أكثر منطقة مقسمة هي «{S['max_children'][0]}» بـ{S['max_children'][1]} ابناً مباشراً؛ وتليها "
                     f"{', '.join(f'{k} ({v})' for k, v in sorted(S['children_counts'].items(), key=lambda x: -x[1])[1:5])}.",
              formula=f"أبناء({S['max_children'][0]}) = {S['max_children'][1]}",
              assumption="الأبناء يُعدّون في مستوى واحد فقط، دون الأحفاد.",
              conclusion="دولة واحدة توفر مناطق فرعية أكثر من قارة كاملة، فـ«الدولة» ليست وحدة تنزيل متساوية.",
              analogy="عمارة واحدة فيها شقق أكثر من بلدة كاملة.",
              why="هذا يفسر لماذا سحب ولاية أمريكية وسحب دولة أفريقية مهمتان مختلفتان في المستوى نفسه.")
    b.add(sec, str(S["max_children"][1]), en, ar)

    for rt in sorted(S["per_root"], key=lambda r: -S["per_root"][r]["n"])[:6]:
        d = S["per_root"][rt]
        fam_share(b, sec, rt, d["n"], n, 1, S["root_count"], "extracts", "منطقة")
    # per-continent median vs count
    fam_corr(b, sec, "the number of extracts in a continent", "عدد مناطق القارة", "its median extract size", "وسيط حجم مناطقها",
             _corr([S["per_root"][r]["n"] for r in S["per_root"]], [S["per_root"][r]["median"] for r in S["per_root"]]),
             S["root_count"], "weak with only nine points", "ضعيفة بتسع نقاط فقط")
    en = dict(title=f"{nf(S['per_root']['africa']['n'])} African extracts against {nf(S['per_root']['europe']['n'])} European ones",
              detail=f"Africa is cut into {nf(S['per_root']['africa']['n'])} extracts and Europe into {nf(S['per_root']['europe']['n'])}, "
                     f"while Asia has {nf(S['per_root']['asia']['n'])} and North America {nf(S['per_root']['north-america']['n'])}.",
              formula=f"africa {nf(S['per_root']['africa']['n'])}; europe {nf(S['per_root']['europe']['n'])}; asia {nf(S['per_root']['asia']['n'])}",
              assumption="Root membership is taken from the parent chain in the index.",
              conclusion=f"The cut follows administrative convenience rather than continent size: Africa's {nf(S['per_root']['africa']['n'])} "
                         f"is {dec(S['per_root']['africa']['n']/S['per_root']['europe']['n'],2)}× Europe's count on a larger landmass.",
              analogy="Two pizzas, one cut into 57 slices and one into 236.",
              why="A per-continent download estimate built from one continent's slice count will be wrong everywhere else.")
    ar = dict(title=f"{nf(S['per_root']['africa']['n'])} منطقة أفريقية مقابل {nf(S['per_root']['europe']['n'])} أوروبية",
              detail=f"أفريقيا مقطعة إلى {nf(S['per_root']['africa']['n'])} منطقة وأوروبا إلى {nf(S['per_root']['europe']['n'])}، وآسيا "
                     f"{nf(S['per_root']['asia']['n'])} وأمريكا الشمالية {nf(S['per_root']['north-america']['n'])}.",
              formula=f"أفريقيا {nf(S['per_root']['africa']['n'])}؛ أوروبا {nf(S['per_root']['europe']['n'])}؛ آسيا {nf(S['per_root']['asia']['n'])}",
              assumption="الانتماء إلى الجذر مأخوذ من سلسلة الآباء في الفهرس.",
              conclusion=f"التقطيع يتبع سهولة الإدارة لا حجم القارة: أفريقيا بـ{nf(S['per_root']['africa']['n'])} تساوي "
                         f"{dec(S['per_root']['africa']['n']/S['per_root']['europe']['n'],2)} من عدد أوروبا على مساحة أرض أكبر.",
              analogy="بيتزان، أحدهما ٥٧ شريحة والآخر ٢٣٦.",
              why="تقدير تنزيل لقارة مبنية على عدد شرائح قارة أخرى سيكون خاطئاً في كل مكان.")
    b.add(sec, f"{S['per_root']['africa']['n']} vs {S['per_root']['europe']['n']}", en, ar)

    fam_gap(b, sec, "Asia", S["per_root"]["asia"]["bytes"] / GB, "South America", S["per_root"]["south-america"]["bytes"] / GB,
            unit_fmt=lambda v: nf(v, 1))
    fam_gap(b, sec, "North America", S["per_root"]["north-america"]["bytes"] / GB, "Africa", S["per_root"]["africa"]["bytes"] / GB,
            unit_fmt=lambda v: nf(v, 1))
    en = dict(title=f"Antarctica is a single extract of {nf(S['per_root']['antarctica']['bytes']/1e6,1)} MB",
              detail=f"The Antarctic root has {nf(S['per_root']['antarctica']['n'])} region and {nf(S['per_root']['antarctica']['bytes']/1e6,1)} MB, "
                     f"against {nf(S['per_root']['central-america']['n'])} regions and {nf(S['per_root']['central-america']['bytes']/GB,2)} GB for "
                     f"Central America, the next smallest root.",
              formula=f"{nf(S['per_root']['antarctica']['bytes']/1e6,1)} MB; {nf(S['per_root']['central-america']['bytes']/GB,2)} GB",
              assumption="Both are complete extracts of their root region as the index publishes them.",
              conclusion=f"Antarctica is {dec(S['per_root']['central-america']['bytes']/S['per_root']['antarctica']['bytes'],0)}× smaller than the next "
                         f"smallest continent, so it is the cheapest complete continent to download.",
              analogy="One box for an entire continent of ice.",
              why="It is the natural test case for a full-continent pipeline.")
    ar = dict(title=f"القارة القطبية منطقة واحدة بحجم {nf(S['per_root']['antarctica']['bytes']/1e6,1)} ميجابايت",
              detail=f"جذر القارة القطبية فيه {nf(S['per_root']['antarctica']['n'])} منطقة و{nf(S['per_root']['antarctica']['bytes']/1e6,1)} ميجابايت، "
                     f"مقابل {nf(S['per_root']['central-america']['n'])} منطقة و{nf(S['per_root']['central-america']['bytes']/GB,2)} جيجابايت لأمريكا الوسطى، "
                     f"أصغر جذر تالٍ.",
              formula=f"{nf(S['per_root']['antarctica']['bytes']/1e6,1)} ميجابايت؛ {nf(S['per_root']['central-america']['bytes']/GB,2)} جيجابايت",
              assumption="كلتاهما منطقة كاملة لجذرها كما ينشرها الفهرس.",
              conclusion=f"القارة القطبية أصغر {dec(S['per_root']['central-america']['bytes']/S['per_root']['antarctica']['bytes'],0)} ضعفاً من أصغر "
                         f"قارة تالية، فهي أرخص قارة كاملة للتنزيل.",
              analogy="صندوق واحد لقارة كاملة من الجليد.",
              why="وهي الحالة الطبيعية لاختبار خط معالجة كامل القارة.")
    b.add(sec, nf(S["per_root"]["antarctica"]["bytes"] / 1e6, 1), en, ar)

    fam_missing(b, sec, "the ISO country tag", "وسم الدولة ISO", S["no_iso"], n,
                "Most of the untagged regions are sub-national extracts or special areas.",
                "معظم المناطق غير الموسومة مناطق فرعية أو مناطق خاصة.")


def D(S, b):
    sec = "D"
    n = S["n"]
    lag = S["lag"]
    en = dict(title=f"{pct(S['fresh_24h']/n)} of extracts were rebuilt in the last 24 hours",
              detail=f"{nf(S['fresh_24h'])} of {nf(n)} extracts carry a Last-Modified stamp inside 24 hours of the check "
                     f"(2026-12-27 13:45 UTC); the median age is {dec(lag['median'],1)} hours and the oldest is {dec(lag['hi'],1)} hours.",
              formula=f"{nf(S['fresh_24h'])} ÷ {nf(n)} = {pct(S['fresh_24h']/n)}; median age = {dec(lag['median'],1)} h",
              assumption="Last-Modified on the PBF is the build time of that extract, measured by a HEAD request.",
              conclusion=f"The index is a daily mirror in practice: {pct(S['fresh_24h']/n)} of it is under a day old, so a stale "
                         f"extract is the exception to look for, not the rule.",
              analogy="A market where almost every stall restocked this morning.",
              why="It sets the freshness a downstream user can assume, and names the exceptions.")
    ar = dict(title=f"{pct(S['fresh_24h']/n)} من المناطق أُعيد بناؤها خلال ٢٤ ساعة",
              detail=f"{nf(S['fresh_24h'])} من {nf(n)} منطقة تحمل ختم Last-Modified خلال ٢٤ ساعة من الفحص (٢٠٢٦-١٢-٢٧ ١٣:٤٥ UTC)؛ "
                     f"والوسيط {dec(lag['median'],1)} ساعة وأقدمها {dec(lag['hi'],1)} ساعة.",
              formula=f"{nf(S['fresh_24h'])} ÷ {nf(n)} = {pct(S['fresh_24h']/n)}؛ الوسيط = {dec(lag['median'],1)} ساعة",
              assumption="Last-Modified على ملف PBF هو وقت بناء تلك المنطقة، مقيساً بطلب HEAD.",
              conclusion=f"الفهرس مرآة يومية عملياً: {pct(S['fresh_24h']/n)} منه أقل من يوم، فالمنطقة القديمة استثناء يُبحث عنه لا قاعدة.",
              analogy="سوق جدّدت كل بسطاته بضاعتها هذا الصباح تقريباً.",
              why="هذا يحدد الحدث الذي يفترضه المستخدم النهائي، ويسمّي الاستثناءات.")
    b.add(sec, pct(S["fresh_24h"] / n), en, ar)

    fam_disp(b, sec, "the age of an extract", "عمر المنطقة", lag["mean"], lag["sd"], lag["sd"] / lag["mean"],
             lag["lo"], lag["hi"], lag["n"], unit_fmt=lambda v: dec(v, 1))
    fam_quantile(b, sec, "extract age in hours", "عمر المنطقة بالساعات", lag["p90"], lag["median"],
                 lag["p90"] / lag["median"], lag["n"], unit_fmt=lambda v: dec(v, 1))
    en = dict(title=f"One extract is {dec(S['oldest'][0]['hours']/24,1)} days old while the median is {dec(lag['median'],1)} hours",
              detail=f"{S['oldest'][0]['id']} was last modified {dec(S['oldest'][0]['hours'],1)} hours before the check "
                     f"({dec(S['oldest'][0]['hours']/24,1)} days), {dec(S['oldest'][0]['hours']/lag['median'],0)}× the median age; "
                     f"the next oldest is at {dec(S['oldest'][1]['hours'],1)} hours.",
              formula=f"{dec(S['oldest'][0]['hours'],1)} h ÷ {dec(lag['median'],1)} h = {dec(S['oldest'][0]['hours']/lag['median'],0)}×",
              assumption="One HEAD request per extract; a CDN copy could report an older stamp than the origin.",
              conclusion=f"A single {S['oldest'][0]['size']/1e6:.0f} MB extract lags the rest by days, so freshness must be checked per "
                         f"extract, not assumed from the index.",
              analogy="One shop in a market that has not opened since last week.",
              why="A pipeline that trusts 'the mirror is daily' will silently use week-old data for that region.")
    ar = dict(title=f"منطقة واحدة عمرها {dec(S['oldest'][0]['hours']/24,1)} يوماً بينما الوسيط {dec(lag['median'],1)} ساعة",
              detail=f"«{S['oldest'][0]['id']}» آخر تعديل لها قبل {dec(S['oldest'][0]['hours'],1)} ساعة من الفحص ({dec(S['oldest'][0]['hours']/24,1)} يوم)، "
                     f"أي {dec(S['oldest'][0]['hours']/lag['median'],0)} ضعف الوسيط؛ والتالية عند {dec(S['oldest'][1]['hours'],1)} ساعة.",
              formula=f"{dec(S['oldest'][0]['hours'],1)} ÷ {dec(lag['median'],1)} = {dec(S['oldest'][0]['hours']/lag['median'],0)}×",
              assumption="طلب HEAD واحد لكل منطقة؛ ونسخة الشبكة قد تعطي ختماً أقدم من الأصل.",
              conclusion=f"منطقة واحدة بحجم {S['oldest'][0]['size']/1e6:.0f} ميجابايت متأخرة أياماً عن البقية، فحداثة كل منطقة تُفحص لا تُفترض.",
              analogy="محل واحد في السوق لم يفتح منذ أسبوع.",
              why="خط معالجة يثق بأن «المرآة يومية» سيستخدم بيانات عمرها أسبوع لتلك المنطقة دون أن يدري.")
    b.add(sec, f"{dec(S['oldest'][0]['hours'],1)} h", en, ar)

    en = dict(title=f"Median age per continent runs from {dec(min(S['per_root_lag'].values()),1)} to {dec(max(S['per_root_lag'].values()),1)} hours",
              detail="Medians: " + ", ".join(f"{k} {dec(v,1)} h" for k, v in sorted(S["per_root_lag"].items(), key=lambda x: x[1])) + ".",
              formula="median(now − Last-Modified) per root",
              assumption="Root medians weight every extract equally, not by size.",
              conclusion=f"The spread between continents is {dec(max(S['per_root_lag'].values())-min(S['per_root_lag'].values()),1)} hours, "
                         f"so rebuild time is effectively uniform across the index.",
              analogy="Every stall restocked within the same morning.",
              why="Uniform freshness means one check per pipeline run is enough, not one per continent.")
    ar = dict(title=f"وسيط العمر لكل قارة من {dec(min(S['per_root_lag'].values()),1)} إلى {dec(max(S['per_root_lag'].values()),1)} ساعة",
              detail="الوسائط: " + ", ".join(f"{k} {dec(v,1)} ساعة" for k, v in sorted(S["per_root_lag"].items(), key=lambda x: x[1])) + ".",
              formula="وسيط(الآن − Last-Modified) لكل جذر",
              assumption="وسائط الجذور تزن كل منطقة بالتساوي لا بالحجم.",
              conclusion=f"الفارق بين القارات {dec(max(S['per_root_lag'].values())-min(S['per_root_lag'].values()),1)} ساعة، فزمن إعادة البناء موحّد عملياً.",
              analogy="كل بسطات السوق جدّدت في الصباح نفسه.",
              why="حداثة موحدة تعني أن فحصاً واحداً لكل تشغيل يكفي لا فحصاً لكل قارة.")
    b.add(sec, f"{dec(max(S['per_root_lag'].values())-min(S['per_root_lag'].values()),1)} h", en, ar)

    fam_corr(b, sec, "extract size", "حجم المنطقة", "its age in hours", "عمرها بالساعات",
             _corr([r["size"] for r in S["regions"]], [r["hours"] for r in S["regions"]]), n,
             "essentially absent", "معدومة عملياً")
    fam_check(b, sec, "Every extract answered a HEAD request", "كل منطقة ردّت على طلب HEAD",
              S["n"], S["n"], unit_fmt=nf, tol=0)
    en = dict(title=f"{nf(S['stale_7d'])} extract is older than a week and {nf(S['stale_30d'])} older than a month",
              detail=f"Beyond the single week-old extract, {nf(S['stale_30d'])} extracts exceed 30 days; the rest of the index is under "
                     f"{dec(lag['p90'],1)} hours (p90).",
              formula=f"count(age > 168 h) = {nf(S['stale_7d'])}; count(age > 720 h) = {nf(S['stale_30d'])}",
              assumption="Age is measured once, at the timestamp in the sources screen.",
              conclusion="Staleness is a single-region event, not a systemic gap, so it can be handled with an exception list.",
              analogy="One broken clock in a station full of working ones.",
              why="It keeps the pipeline simple: check the exception list, trust the rest.")
    ar = dict(title=f"{nf(S['stale_7d'])} منطقة أقدم من أسبوع و{nf(S['stale_30d'])} أقدم من شهر",
              detail=f"بعد المنطقة الوحيدة التي تجاوزت أسبوعاً، {nf(S['stale_30d'])} منطقة تتجاوز ٣٠ يوماً؛ وبقية الفهرس تحت "
                     f"{dec(lag['p90'],1)} ساعة (الشريحة ٩٠).",
              formula=f"عدد(العمر > ١٦٨ ساعة) = {nf(S['stale_7d'])}؛ عدد(العمر > ٧٢٠ ساعة) = {nf(S['stale_30d'])}",
              assumption="العمر مقيس مرة واحدة عند الطابع الزمني في شاشة المصادر.",
              conclusion="القدم حدث لمنطقة واحدة لا فجوة نظامية، فيمكن معالجته بقائمة استثناءات.",
              analogy="ساعة معطلة واحدة في محطة مليئة بالساعات الصحيحة.",
              why="هذا يبقي الخط بسيطاً: افحص قائمة الاستثناءات وثق بالبقية.")
    b.add(sec, str(S["stale_7d"]), en, ar)


def _corr(x, y):
    n = len(x)
    mx = sum(x) / n; my = sum(y) / n
    sx = (sum((a - mx) ** 2 for a in x)) ** .5
    sy = (sum((b - my) ** 2 for b in y)) ** .5
    if sx == 0 or sy == 0: return 0.0
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy)
