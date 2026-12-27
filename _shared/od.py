"""Shared build helpers for the Open Data projects.

One analysis record = a number, a formula with the real numbers in it, an
assumption, a conclusion drawn from the numbers, a plain-words analogy and a
"why it matters" line, in English and Arabic. The families below keep the
wording consistent and force every record to carry its own figures.
"""
import json, math, os, hashlib, datetime

# ---------- number formatting ----------
def nf(v, d=0):
    if v is None or (isinstance(v, float) and (math.isnan(v) or math.isinf(v))):
        return "—"
    s = f"{abs(v):,.{d}f}"
    return ("-" if v < 0 else "") + s

def pct(v, d=1):
    return nf(v * 100, d) + "%"

def dec(v, d=1):
    return nf(v, d)

def short(v):
    a = abs(v)
    if a >= 1e9: return nf(v / 1e9, 1) + "B"
    if a >= 1e6: return nf(v / 1e6, 1) + "M"
    if a >= 1e4: return nf(v / 1e3, 0) + "k"
    return nf(v, 0)


class Builder:
    def __init__(self):
        self.analyses = []
        self.sections = []

    def section(self, key, en, ar):
        if not any(s["key"] == key for s in self.sections):
            self.sections.append({"key": key, "en": en, "ar": ar, "count": 0})

    def add(self, sec, fig, en, ar, title_en=None):
        """en/ar = dict(title, detail, formula, assumption, conclusion, analogy, why)"""
        n = len(self.analyses) + 1
        rec = {"n": n, "sec": sec, "fig": fig,
               "en": dict(en), "ar": dict(ar)}
        self.analyses.append(rec)
        for s in self.sections:
            if s["key"] == sec:
                s["count"] += 1
        return rec

    def payload_analyses(self):
        return self.analyses


B = None  # project sets its own builder

# ---------- families ----------
def fam_share(b, sec, entity, value, total, rank, nent, metric_en, metric_ar, unit_fmt=nf):
    """One entity's share of a total, with its rank."""
    sh = value / total if total else 0
    mean = total / nent if nent else 0
    mult = value / mean if mean else 0
    fig = f"{unit_fmt(value)} ({pct(sh)})"
    en = dict(
        title=f"{entity} carries {pct(sh)} of {metric_en}",
        detail=f"{entity} accounts for {unit_fmt(value)} of the {unit_fmt(total)} total {metric_en}, "
               f"which is {dec(mult,2)}× the average across the {nent} groups ({unit_fmt(mean)}), and ranks {rank} of {nent}.",
        formula=f"{unit_fmt(value)} ÷ {unit_fmt(total)} = {pct(sh)}; {unit_fmt(value)} ÷ {unit_fmt(mean)} = {dec(mult,2)}",
        assumption=f"Each {metric_en.split(' across ')[0]} is counted once and the {nent} groups cover the whole total.",
        conclusion=f"{entity} sits {dec(mult,2)}× above the average group, so any statement about the typical group "
                   f"understates it by that factor.",
        analogy=f"In a class of {nent} pupils sharing {unit_fmt(total)} sweets, {entity} holds {unit_fmt(value)} — "
                f"{dec(mult,2)} times the fair share.",
        why=f"Rank {rank} of {nent} means the rest of the distribution is being pulled by a handful of large groups.")
    ar = dict(
        title=f"«{entity}» يحمل {pct(sh)} من {metric_ar}",
        detail=f"«{entity}» يمثل {unit_fmt(value)} من إجمالي {unit_fmt(total)} {metric_ar}، أي {dec(mult,2)} ضعف متوسط "
               f"المجموعات ({unit_fmt(mean)})، ويحتل المرتبة {rank} من {nent}.",
        formula=f"{unit_fmt(value)} ÷ {unit_fmt(total)} = {pct(sh)}؛ {unit_fmt(value)} ÷ {unit_fmt(mean)} = {dec(mult,2)}",
        assumption=f"كل {metric_ar} يُحسب مرة واحدة، والمجموعات الـ{nent} تغطي الإجمالي كله.",
        conclusion=f"«{entity}» أعلى من متوسط المجموعات بـ{dec(mult,2)} ضعف، فأي كلام عن «المجموعة النموذجية» يقلّل حجمه بهذا المقدار.",
        analogy=f"في فصل من {nent} تلميذاً يتقاسمون {unit_fmt(total)}، «{entity}» يأخذ {unit_fmt(value)} — {dec(mult,2)} ضعف النصيب العادل.",
        why=f"المرتبة {rank} من {nent} تعني أن بقية التوزيع يتحرك بحركة عدد قليل من المجموعات الكبيرة.")
    return b.add(sec, fig, en, ar)


def fam_topk(b, sec, k, nent, share_k, rest_share, metric_en, metric_ar, names):
    fig = pct(share_k)
    ratio = (share_k / (k / nent)) if nent else 0
    en = dict(
        title=f"The top {k} of {nent} hold {pct(share_k)} of {metric_en}",
        detail=f"The {k} largest groups ({', '.join(names)}) together hold {pct(share_k)} of {metric_en}; the other "
               f"{nent-k} hold {pct(rest_share)}. An even split would give the top {k} {pct(k/nent)}.",
        formula=f"Σ top {k} ÷ total = {pct(share_k)}; {pct(share_k)} ÷ {pct(k/nent)} = {dec(ratio,2)}×",
        assumption=f"The {k} groups are chosen by size after the fact, so the comparison is to an even split, not to a random draw.",
        conclusion=f"Concentration is {dec(ratio,2)}× an even split: the head of the distribution, not its tail, decides every total.",
        analogy=f"{k} players out of {nent} score {pct(share_k)} of the goals; the rest score {pct(rest_share)} between them.",
        why="If the head moves, the total moves; averages over all groups hide that.")
    ar = dict(
        title=f"أكبر {k} من {nent} تحمل {pct(share_k)} من {metric_ar}",
        detail=f"أكبر {k} مجموعات ({'، '.join(names)}) تحمل معاً {pct(share_k)} من {metric_ar}، والبقية ({nent-k}) تحمل {pct(rest_share)}. "
               f"التوزيع المتساوي كان سيعطي أكبر {k} نسبة {pct(k/nent)}.",
        formula=f"مجموع أكبر {k} ÷ الإجمالي = {pct(share_k)}؛ {pct(share_k)} ÷ {pct(k/nent)} = {dec(ratio,2)}×",
        assumption=f"اختيار أكبر {k} جاء بعد الترتيب، فالمقارنة مع توزيع متساوٍ لا مع سحب عشوائي.",
        conclusion=f"التركز {dec(ratio,2)} ضعف التوزيع المتساوي: رأس التوزيع لا ذيله هو ما يحدد كل إجمالي.",
        analogy=f"{k} لاعبين من {nent} يسجلون {pct(share_k)} من الأهداف، والباقي يسجل {pct(rest_share)} مجتمعين.",
        why="إذا تحرك الرأس تحرك الإجمالي، والمتوسط على كل المجموعات يخفي ذلك.")
    return b.add(sec, fig, en, ar)


def fam_hhi(b, sec, hhi, nent, metric_en, metric_ar):
    fig = dec(hhi, 3)
    eff = 1 / hhi if hhi else 0
    en = dict(
        title=f"Concentration index of {metric_en} is {dec(hhi,3)}",
        detail=f"Summing the squared shares gives {dec(hhi,3)} across {nent} groups. The reciprocal, {dec(eff,1)}, is the "
               f"effective number of equally sized groups the same total would need.",
        formula=f"HHI = Σ share² = {dec(hhi,3)}; 1 ÷ {dec(hhi,3)} = {dec(eff,1)}",
        assumption="Shares are of the total across all groups, with no group dropped.",
        conclusion=f"{nent} groups behave like {dec(eff,1)} equal ones, so the nominal count overstates how many independent "
                   f"units there really are.",
        analogy=f"A choir of {nent} where {dec(eff,1)} people do all the singing.",
        why="Counting groups is not measuring variety; the reciprocal index is the honest count.")
    ar = dict(
        title=f"مؤشر تركز {metric_ar} = {dec(hhi,3)}",
        detail=f"مجموع مربعات الأنصبة = {dec(hhi,3)} على {nent} مجموعة. مقلوبه {dec(eff,1)} هو العدد الفعّال من المجموعات "
               f"المتساوية التي تحتاجها نفس النسبة.",
        formula=f"HHI = Σ نصيب² = {dec(hhi,3)}؛ 1 ÷ {dec(hhi,3)} = {dec(eff,1)}",
        assumption="الأنصبة محسوبة على الإجمالي كله، بلا استبعاد أي مجموعة.",
        conclusion=f"{nent} مجموعة تتصرف كأنها {dec(eff,1)} مجموعة متساوية، فالعدد الاسمي يبالغ في تنوّع الوحدات المستقلة.",
        analogy=f"كورس من {nent} مغنياً، لكن {dec(eff,1)} فقط هم من يغنّون فعلاً.",
        why="عدّ المجموعات ليس قياساً للتنوع؛ المؤشر المقلوب هو العدّ الصادق.")
    return b.add(sec, fig, en, ar)


def fam_ratio(b, sec, a, va, bb, vb, metric_en, metric_ar, fmt=nf):
    r = va / vb if vb else 0
    d = va - vb
    fig = f"{dec(r,2)}×"
    en = dict(
        title=f"{a} is {dec(r,2)}× {bb}",
        detail=f"{a} stands at {fmt(va)} against {fmt(vb)} for {bb}, a difference of {fmt(d)} and a ratio of {dec(r,2)}.",
        formula=f"{fmt(va)} ÷ {fmt(vb)} = {dec(r,2)}; {fmt(va)} − {fmt(vb)} = {fmt(d)}",
        assumption=f"Both figures are on the same scale and cover the same period.",
        conclusion=f"The gap is {dec(r,2)}× in relative terms but {fmt(d)} in absolute terms, so the ranking depends on which one you quote.",
        analogy=f"Two shops: one sells {fmt(va)} a day, the other {fmt(vb)}; the first is {dec(r,2)} times the second.",
        why=f"Ratios flatter small bases; the absolute gap of {fmt(d)} is what a plan has to close.")
    ar = dict(
        title=f"«{a}» يساوي {dec(r,2)} ضعف «{bb}»",
        detail=f"«{a}» عند {fmt(va)} مقابل {fmt(vb)} لـ«{bb}»، بفارق {fmt(d)} ونسبة {dec(r,2)}.",
        formula=f"{fmt(va)} ÷ {fmt(vb)} = {dec(r,2)}؛ {fmt(va)} − {fmt(vb)} = {fmt(d)}",
        assumption="الرقمان على نفس المقياس ويغطيان نفس الفترة.",
        conclusion=f"الفارق {dec(r,2)} ضعف نسبياً و{fmt(d)} مطلقاً، فالترتيب يتغير حسب الرقم الذي تنشره.",
        analogy=f"محلان: الأول يبيع {fmt(va)} يومياً والثاني {fmt(vb)}؛ الأول {dec(r,2)} ضعف الثاني.",
        why=f"النسب تجمّل القواعد الصغيرة، والفارق المطلق {fmt(d)} هو ما تحتاج أي خطة لسدّه.")
    return b.add(sec, fig, en, ar)


def fam_growth(b, sec, what_en, what_ar, v0, v1, n_steps, unit_fmt=nf):
    ch = (v1 - v0) / v0 if v0 else 0
    cagr = (v1 / v0) ** (1 / n_steps) - 1 if v0 > 0 and v1 > 0 and n_steps else 0
    fig = pct(ch)
    en = dict(
        title=f"{what_en} moved {pct(ch)} over {n_steps} steps",
        detail=f"From {unit_fmt(v0)} to {unit_fmt(v1)} across {n_steps} steps, a total change of {pct(ch)} and a "
               f"per-step compound rate of {pct(cagr,2)}.",
        formula=f"({unit_fmt(v1)} − {unit_fmt(v0)}) ÷ {unit_fmt(v0)} = {pct(ch)}; ({unit_fmt(v1)}÷{unit_fmt(v0)})^(1/{n_steps}) − 1 = {pct(cagr,2)}",
        assumption="The two end points are measured the same way and the steps are evenly spaced.",
        conclusion=f"The per-step rate of {pct(cagr,2)} is what repeats; the headline {pct(ch)} happened once.",
        analogy=f"From {unit_fmt(v0)} to {unit_fmt(v1)} is a {pct(ch)} climb, but the steady pace was {pct(cagr,2)} a step.",
        why="Planning on the total change instead of the per-step rate overstates what next step will bring.")
    ar = dict(
        title=f"«{what_ar}» تغيّر {pct(ch)} على {n_steps} خطوة",
        detail=f"من {unit_fmt(v0)} إلى {unit_fmt(v1)} على {n_steps} خطوة: تغيّر كلي {pct(ch)} ومعدل مركّب لكل خطوة {pct(cagr,2)}.",
        formula=f"({unit_fmt(v1)} − {unit_fmt(v0)}) ÷ {unit_fmt(v0)} = {pct(ch)}؛ ({unit_fmt(v1)}÷{unit_fmt(v0)})^(1/{n_steps}) − 1 = {pct(cagr,2)}",
        assumption="الطرفان مقيسان بنفس الطريقة والخطوات متساوية التباعد.",
        conclusion=f"المعدل الذي يتكرر هو {pct(cagr,2)} لكل خطوة؛ أما {pct(ch)} فقد حدث مرة واحدة.",
        analogy=f"الصعود من {unit_fmt(v0)} إلى {unit_fmt(v1)} يساوي {pct(ch)}، لكن الوتيرة الثابتة كانت {pct(cagr,2)} في الخطوة.",
        why="التخطيط على التغيّر الكلي بدل المعدل لكل خطوة يبالغ في تقدير الخطوة القادمة.")
    return b.add(sec, fig, en, ar)


def fam_corr(b, sec, x_en, x_ar, y_en, y_ar, r, n, strength_en, strength_ar):
    fig = dec(r, 3)
    r2 = r * r
    en = dict(
        title=f"{x_en} and {y_en}: r = {dec(r,3)} over {n} units",
        detail=f"Pearson r between {x_en} and {y_en} is {dec(r,3)} on {n} units, so {x_en} explains {pct(r2)} of the "
               f"variance in {y_en} and leaves {pct(1-r2)} to everything else.",
        formula=f"r = {dec(r,3)}; r² = {dec(r2,3)} = {pct(r2)}",
        assumption="The relation is treated as linear and the units are independent of each other.",
        conclusion=f"The link is {strength_en}: {pct(r2)} of the variance is shared, so {y_en} cannot be read off {x_en} alone.",
        analogy=f"Two dials move together {pct(r2)} of the time; the other {pct(1-r2)} they move on their own.",
        why="Acting on the correlated part while ignoring the rest is how a model looks right on average and wrong per case.")
    ar = dict(
        title=f"«{x_ar}» و«{y_ar}»: r = {dec(r,3)} على {n} وحدة",
        detail=f"معامل بيرسون بين «{x_ar}» و«{y_ar}» يساوي {dec(r,3)} على {n} وحدة، أي أن «{x_ar}» يفسّر {pct(r2)} من تباين "
               f"«{y_ar}» ويترك {pct(1-r2)} لغيره.",
        formula=f"r = {dec(r,3)}؛ r² = {dec(r2,3)} = {pct(r2)}",
        assumption="العلاقة تُعامَل كخطية والوحدات مستقلة عن بعضها.",
        conclusion=f"العلاقة {strength_ar}: {pct(r2)} من التباين مشترك، فلا يمكن قراءة «{y_ar}» من «{x_ar}» وحده.",
        analogy=f"مؤشران يتحركان معاً {pct(r2)} من الوقت، وفي {pct(1-r2)} يتحرك كل منهما وحده.",
        why="العمل على الجزء المشترك وحده هو ما يجعل النموذج صحيحاً في المتوسط وخاطئاً في كل حالة.")
    return b.add(sec, fig, en, ar)


def fam_outlier(b, sec, entity, value, mean, sd, z, what_en, what_ar, unit_fmt=nf):
    fig = f"z = {dec(z,2)}"
    en = dict(
        title=f"{entity} sits {dec(z,2)} standard deviations from the mean",
        detail=f"{entity} has {unit_fmt(value)} against a mean of {unit_fmt(mean)} and a standard deviation of {unit_fmt(sd)}, "
               f"a standard score of {dec(z,2)}.",
        formula=f"({unit_fmt(value)} − {unit_fmt(mean)}) ÷ {unit_fmt(sd)} = {dec(z,2)}",
        assumption="The standard deviation is over all units, not a sample, and the distribution is used only for scale.",
        conclusion=f"At z = {dec(z,2)} this unit is beyond the bulk of the distribution, so it needs its own explanation rather than "
                   f"being averaged away.",
        analogy=f"A pupil {dec(abs(z),1)} class-widths above the class average: one case to look at, not a trend.",
        why="A single extreme unit can move a mean more than a hundred typical ones; naming it keeps the average honest.")
    ar = dict(
        title=f"«{entity}» يبعد {dec(z,2)} انحرافاً معيارياً عن المتوسط",
        detail=f"«{entity}» عند {unit_fmt(value)} مقابل متوسط {unit_fmt(mean)} وانحراف معياري {unit_fmt(sd)}، أي درجة معيارية {dec(z,2)}.",
        formula=f"({unit_fmt(value)} − {unit_fmt(mean)}) ÷ {unit_fmt(sd)} = {dec(z,2)}",
        assumption="الانحراف المعياري على كل الوحدات لا على عيّنة، والتوزيع يُستخدم للمقياس فقط.",
        conclusion=f"عند z = {dec(z,2)} تخرج هذه الوحدة عن جسم التوزيع، فتحتاج تفسيراً خاصاً بدل أن تُذاب في المتوسط.",
        analogy=f"تلميذ يبعد {dec(abs(z),1)} من عروض الفصل عن متوسط الفصل: حالة تُفحص، لا اتجاه.",
        why="وحدة متطرفة واحدة تحرّك المتوسط أكثر من مئة وحدة عادية؛ تسميتها تحفظ صدق المتوسط.")
    return b.add(sec, fig, en, ar)


def fam_disp(b, sec, what_en, what_ar, mean, sd, cv, lo, hi, n, unit_fmt=nf):
    fig = f"CV {pct(cv)}"
    en = dict(
        title=f"{what_en} varies by {pct(cv)} around its mean",
        detail=f"Across {n} units the mean is {unit_fmt(mean)} with a standard deviation of {unit_fmt(sd)}, a coefficient of "
               f"variation of {pct(cv)}; the range runs from {unit_fmt(lo)} to {unit_fmt(hi)}.",
        formula=f"{unit_fmt(sd)} ÷ {unit_fmt(mean)} = {pct(cv)}; range {unit_fmt(lo)}–{unit_fmt(hi)}",
        assumption="The mean is positive and the units are comparable, so the ratio of spread to level is meaningful.",
        conclusion=f"A spread of {pct(cv)} means the mean describes the typical unit only loosely: two units at the ends differ by "
                   f"{dec(hi/lo if lo else 0,1)}×.",
        analogy=f"Loaves from one bakery: average {unit_fmt(mean)}, smallest {unit_fmt(lo)}, largest {unit_fmt(hi)}.",
        why="A mean quoted without its spread invites a plan that works for the average and fails at both ends.")
    ar = dict(
        title=f"«{what_ar}» يتفاوت بنسبة {pct(cv)} حول متوسطه",
        detail=f"على {n} وحدة: المتوسط {unit_fmt(mean)} والانحراف المعياري {unit_fmt(sd)}، أي معامل تفاوت {pct(cv)}، والمدى من "
               f"{unit_fmt(lo)} إلى {unit_fmt(hi)}.",
        formula=f"{unit_fmt(sd)} ÷ {unit_fmt(mean)} = {pct(cv)}؛ المدى {unit_fmt(lo)}–{unit_fmt(hi)}",
        assumption="المتوسط موجب والوحدات قابلة للمقارنة، فنسبة التشتت إلى المستوى ذات معنى.",
        conclusion=f"تشتت {pct(cv)} يعني أن المتوسط يصف الوحدة النموذجية وصفاً فضفاضاً: طرفا المدى يفترقان {dec(hi/lo if lo else 0,1)} ضعفاً.",
        analogy=f"أرغفة من فرن واحد: المتوسط {unit_fmt(mean)}، أصغرها {unit_fmt(lo)} وأكبرها {unit_fmt(hi)}.",
        why="متوسط بلا تشتته يغري بخطة تنجح عند المتوسط وتفشل عند الطرفين.")
    return b.add(sec, fig, en, ar)


def fam_check(b, sec, what_en, what_ar, computed, published, unit_fmt=nf, tol=0):
    d = computed - published
    ok = abs(d) <= tol
    fig = f"{unit_fmt(computed)} vs {unit_fmt(published)}"
    en = dict(
        title=f"{what_en}: {'reconciles' if ok else 'does not reconcile'}",
        detail=f"Recomputed {unit_fmt(computed)} against the published {unit_fmt(published)}: difference {unit_fmt(d)}"
               + (f", inside the tolerance of {unit_fmt(tol)}." if ok else ", outside any rounding tolerance."),
        formula=f"{unit_fmt(computed)} − {unit_fmt(published)} = {unit_fmt(d)}",
        assumption="The recomputation uses the published fields only, with no correction applied first.",
        conclusion=("The published figure can be reproduced from the file, so it can be used as a check on other numbers."
                    if ok else
                    "The published figure cannot be reproduced from the file, so the app uses the recomputed value and says so."),
        analogy="Checking the total on a receipt by adding the lines yourself.",
        why="A figure nobody can reproduce is a figure nobody can audit.")
    ar = dict(
        title=f"{what_ar}: {'يطابق' if ok else 'لا يطابق'}",
        detail=f"أُعيد حساب {unit_fmt(computed)} مقابل المنشور {unit_fmt(published)}: الفارق {unit_fmt(d)}"
               + (f"، داخل حد السماح {unit_fmt(tol)}." if ok else "، خارج أي حد تقريب."),
        formula=f"{unit_fmt(computed)} − {unit_fmt(published)} = {unit_fmt(d)}",
        assumption="إعادة الحساب تستخدم الحقول المنشورة فقط، دون أي تصحيح مسبق.",
        conclusion=("الرقم المنشور يمكن استخراجه من الملف، فيصلح كضابط لأرقام أخرى." if ok else
                    "الرقم المنشور لا يمكن استخراجه من الملف، فيستخدم التطبيق القيمة المعاد حسابها ويقول ذلك."),
        analogy="مراجعة إجمالي فاتورة بجمع بنودها بنفسك.",
        why="رقم لا يستطيع أحد إعادة حسابه هو رقم لا يستطيع أحد تدقيقه.")
    return b.add(sec, fig, en, ar)


def fam_quantile(b, sec, what_en, what_ar, p90, med, ratio, n, unit_fmt=nf, label="p90"):
    fig = f"{unit_fmt(p90)} vs {unit_fmt(med)}"
    en = dict(
        title=f"The top tenth of {what_en} is {dec(ratio,2)}× the median",
        detail=f"The {label} of {what_en} is {unit_fmt(p90)} while the median is {unit_fmt(med)} across {n} units, a ratio of {dec(ratio,2)}.",
        formula=f"{unit_fmt(p90)} ÷ {unit_fmt(med)} = {dec(ratio,2)}",
        assumption="The distribution is not symmetric, so the median is the fair centre and the mean is not used here.",
        conclusion=f"One unit in ten sits at {dec(ratio,2)}× the middle, so the mean describes neither the middle nor the top.",
        analogy=f"If the middle household has {unit_fmt(med)}, the tenth richest has {unit_fmt(p90)}.",
        why="Where the distribution is skewed, a target set at the mean misses nine units in ten.")
    ar = dict(
        title=f"أعلى عُشر «{what_ar}» يساوي {dec(ratio,2)} ضعف الوسيط",
        detail=f"الشريحة {label} من «{what_ar}» عند {unit_fmt(p90)} والوسيط {unit_fmt(med)} على {n} وحدة، بنسبة {dec(ratio,2)}.",
        formula=f"{unit_fmt(p90)} ÷ {unit_fmt(med)} = {dec(ratio,2)}",
        assumption="التوزيع غير متماثل، فالوسيط هو المركز العادل ولا يُستخدم المتوسط هنا.",
        conclusion=f"واحدة من كل عشر وحدات عند {dec(ratio,2)} ضعف الوسط، فالمتوسط لا يصف الوسط ولا القمة.",
        analogy=f"إذا كان الوسيط {unit_fmt(med)}، فالعُشر الأعلى عند {unit_fmt(p90)}.",
        why="في التوزيعات الملتوية، هدف عند المتوسط يخطئ تسع وحدات من كل عشر.")
    return b.add(sec, fig, en, ar)


def fam_gap(b, sec, a, va, bb, vb, unit_fmt=nf, what_en="", what_ar=""):
    gap = va - vb
    fig = f"{unit_fmt(gap)}"
    en = dict(
        title=f"The gap between {a} and {bb} is {unit_fmt(gap)}",
        detail=f"{a} at {unit_fmt(va)} and {bb} at {unit_fmt(vb)} leave a gap of {unit_fmt(gap)}, which is "
               f"{pct(abs(gap)/max(va,vb) if max(va,vb) else 0)} of the larger figure.",
        formula=f"{unit_fmt(va)} − {unit_fmt(vb)} = {unit_fmt(gap)}; {unit_fmt(abs(gap))} ÷ {unit_fmt(max(va,vb))} = {pct(abs(gap)/max(va,vb) if max(va,vb) else 0)}",
        assumption="Both figures are measured on the same basis for the same period.",
        conclusion=f"Closing the gap means moving {unit_fmt(abs(gap))}, which is {pct(abs(gap)/max(va,vb) if max(va,vb) else 0)} of the larger side — "
                   f"a size, not a direction.",
        analogy=f"Two tanks at {unit_fmt(va)} and {unit_fmt(vb)} litres; the pipe between them has to carry {unit_fmt(abs(gap))}.",
        why="Naming the gap in absolute terms is the only way to size the work needed to close it.")
    ar = dict(
        title=f"الفارق بين «{a}» و«{bb}» هو {unit_fmt(gap)}",
        detail=f"«{a}» عند {unit_fmt(va)} و«{bb}» عند {unit_fmt(vb)} يتركان فارقاً {unit_fmt(gap)}، أي {pct(abs(gap)/max(va,vb) if max(va,vb) else 0)} من الرقم الأكبر.",
        formula=f"{unit_fmt(va)} − {unit_fmt(vb)} = {unit_fmt(gap)}؛ {unit_fmt(abs(gap))} ÷ {unit_fmt(max(va,vb))} = {pct(abs(gap)/max(va,vb) if max(va,vb) else 0)}",
        assumption="الرقمان مقيسان على الأساس نفسه ولنفس الفترة.",
        conclusion=f"سدّ الفارق يعني تحريك {unit_fmt(abs(gap))}، أي {pct(abs(gap)/max(va,vb) if max(va,vb) else 0)} من الجانب الأكبر — حجم لا اتجاه.",
        analogy=f"خزانان عند {unit_fmt(va)} و{unit_fmt(vb)} لتراً؛ الأنبوب بينهما لا بد أن ينقل {unit_fmt(abs(gap))}.",
        why="ذكر الفارق بالمقدار المطلق هو الطريقة الوحيدة لتقدير حجم العمل اللازم لسدّه.")
    return b.add(sec, fig, en, ar)


def fam_missing(b, sec, what_en, what_ar, missing, total, note_en="", note_ar=""):
    sh = missing / total if total else 0
    fig = pct(sh)
    en = dict(
        title=f"{pct(sh)} of {what_en} is missing or unusable",
        detail=f"{nf(missing)} of {nf(total)} entries for {what_en} carry no usable value. {note_en}",
        formula=f"{nf(missing)} ÷ {nf(total)} = {pct(sh)}",
        assumption="A blank, a placeholder and an explicit 'unknown' are all treated as missing.",
        conclusion=f"With {pct(sh)} missing, any total over {what_en} is a total over the {pct(1-sh)} that report it, and must say so.",
        analogy=f"{pct(sh)} of a survey came back blank; the answers you have are still answers, but they are not everybody's.",
        why="Silent gaps turn into false precision the moment the total is quoted without them.")
    ar = dict(
        title=f"{pct(sh)} من «{what_ar}» ناقص أو غير صالح",
        detail=f"{nf(missing)} من {nf(total)} مدخلاً لـ«{what_ar}» بلا قيمة صالحة. {note_ar}",
        formula=f"{nf(missing)} ÷ {nf(total)} = {pct(sh)}",
        assumption="الفراغ والعنصر البديل و«غير معروف» كلها تُعامل كقيمة ناقصة.",
        conclusion=f"مع نقص {pct(sh)}، أي إجمالي لـ«{what_ar}» هو إجمالي على {pct(1-sh)} فقط ممن أبلغوا، ويجب أن يقول ذلك.",
        analogy=f"{pct(sh)} من استبيان عاد فارغاً؛ الإجابات الموجودة إجابات، لكنها ليست إجابات الجميع.",
        why="الفجوة الصامتة تصبح دقة زائفة لحظة نشر الإجمالي دون ذكرها.")
    return b.add(sec, fig, en, ar)


def fam_rank_table(b, sec, what_en, what_ar, rows, unit_fmt=nf, top=1):
    """rows = [(name, value)] already sorted desc."""
    name, v = rows[0]
    total = sum(x[1] for x in rows)
    fig = f"{name}: {unit_fmt(v)}"
    second = rows[1] if len(rows) > 1 else ("—", 0)
    lead = v / second[1] if second[1] else 0
    en = dict(
        title=f"{name} leads {what_en} with {unit_fmt(v)}",
        detail=f"Ranked first of {len(rows)}: {unit_fmt(v)}, {dec(lead,2)}× the runner-up {second[0]} at {unit_fmt(second[1])}. "
               f"The full list runs from {unit_fmt(rows[-1][1])} to {unit_fmt(v)}.",
        formula=f"{unit_fmt(v)} ÷ {unit_fmt(second[1])} = {dec(lead,2)}; {len(rows)} groups, total {unit_fmt(total)}",
        assumption="Ranking is by the reported value with no adjustment for size or coverage.",
        conclusion=f"The leader is {dec(lead,2)}× the second, so the top of this list is decided by one unit rather than by a contest.",
        analogy=f"A race where the winner finishes {dec(lead,2)} times ahead of second place.",
        why="A ranking with one runaway leader says more about that unit than about the field.")
    ar = dict(
        title=f"«{name}» يتصدر {what_ar} بـ{unit_fmt(v)}",
        detail=f"الأول من {len(rows)}: {unit_fmt(v)}، أي {dec(lead,2)} ضعف الوصيف «{second[0]}» عند {unit_fmt(second[1])}. "
               f"القائمة تمتد من {unit_fmt(rows[-1][1])} إلى {unit_fmt(v)}.",
        formula=f"{unit_fmt(v)} ÷ {unit_fmt(second[1])} = {dec(lead,2)}؛ {len(rows)} مجموعة، الإجمالي {unit_fmt(total)}",
        assumption="الترتيب بالقيمة المعلنة دون تعديل للحجم أو التغطية.",
        conclusion=f"المتصدر {dec(lead,2)} ضعف الثاني، فقمة القائمة يحسمها كيان واحد لا منافسة.",
        analogy=f"سباق ينهيه الأول بفارق {dec(lead,2)} ضعف عن الثاني.",
        why="ترتيب فيه متصدر منفرد يقول عن ذلك الكيان أكثر مما يقول عن الميدان.")
    return b.add(sec, fig, en, ar)


def fam_derived(b, sec, what_en, what_ar, value, a_en, a_ar, b_en, b_ar, unit_fmt=dec):
    fig = unit_fmt(value)
    en = dict(
        title=f"{what_en} comes out at {unit_fmt(value)}",
        detail=f"Dividing {a_en} by {b_en} gives {unit_fmt(value)}. The figure is derived, not published, and moves with both inputs.",
        formula=f"{a_en} ÷ {b_en} = {unit_fmt(value)}",
        assumption="Both inputs cover the same units and the same period, so the ratio is meaningful.",
        conclusion=f"{what_en} of {unit_fmt(value)} is the only way to compare units of different size; the raw totals cannot.",
        analogy=f"Dividing the water in a tank by the number of people drinking from it.",
        why="A derived ratio is the difference between 'more' and 'more per unit', which is usually the real question.")
    ar = dict(
        title=f"«{what_ar}» يخرج عند {unit_fmt(value)}",
        detail=f"قسمة {a_ar} على {b_ar} تعطي {unit_fmt(value)}. الرقم مشتق لا منشور، ويتحرك مع المدخلين.",
        formula=f"{a_ar} ÷ {b_ar} = {unit_fmt(value)}",
        assumption="المدخلان يغطيان نفس الوحدات ونفس الفترة، فالنسبة ذات معنى.",
        conclusion=f"«{what_ar}» بقيمة {unit_fmt(value)} هو الطريق الوحيد لمقارنة وحدات مختلفة الحجم؛ الإجماليات الخام لا تصلح.",
        analogy="قسمة ماء الخزان على عدد من يشربون منه.",
        why="النسبة المشتقة هي الفرق بين «أكثر» و«أكثر لكل وحدة»، وهو السؤال الحقيقي عادة.")
    return b.add(sec, fig, en, ar)


# ---------- payload / render ----------
def render(payload, css, js, out_path):
    html = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{payload['meta']['en']}</title>
<style>{css}</style>
</head>
<body>
<noscript>This app needs JavaScript. All data is embedded in this file; nothing is fetched from the network.</noscript>
<script>window.DATA = {json.dumps(payload, ensure_ascii=False)};</script>
<script>{js}</script>
</body>
</html>"""
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return os.path.getsize(out_path)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
