/* Offline bilingual analysis app runtime — shared across the Open Data projects.
   One payload (DATA) in, seven screens out. No libraries, no network. */
(function () {
  "use strict";
  var DATA = window.DATA || {};
  var qs = new URLSearchParams(location.search);

  var T = {
    en: {
      nav_overview: "Overview", nav_data: "Data", nav_series: "Series", nav_analyses: "Analyses",
      nav_sim: "Simulation", nav_sources: "Sources", nav_method: "Method",
      lang: "العربية", search: "Search the analyses…", all: "All sections",
      shown: "shown", of: "of", analyses: "analyses",
      kpis: "At a glance", what: "What this project is", whatp: "One source, analysed offline: every figure below is recomputed from the files the source publishes, and every analysis closes with a conclusion drawn from its own numbers.",
      datasets: "The data", rows: "rows", cols: "columns", coverage: "Coverage", prov: "Provenance",
      quality: "Data problems found and how each is handled", issue: "Issue", severity: "Severity", handled: "Handling",
      formula: "Formula", assumption: "Assumption", conclusion: "Conclusion", analogy: "In plain words", why: "Why it matters",
      sim_title: "Simulation", measured: "measured", projected: "projected", reset: "Reset",
      reverse: "Reverse calculation", sources_title: "Sources, licences and checksums",
      method_title: "Method and limits", steps: "Pipeline", defs: "Definitions", verify: "Independent verification", limits: "Limits",
      checked: "figures checked", matched: "matched", fig: "Figure", expected: "Recomputed", printed: "In the app", status: "Status",
      ok: "match", bad: "differs", retrieved: "Retrieved", licence: "Licence", citation: "Citation",
      built: "Built", noscript: "This app needs JavaScript. All data is embedded in this file; nothing is fetched from the network.",
      table: "Full table", download: "Download CSV", simnote: "Every output is tagged measured or projected.",
      target: "Target", result: "Result", unit: "unit"
    },
    ar: {
      nav_overview: "نظرة عامة", nav_data: "البيانات", nav_series: "السلاسل", nav_analyses: "التحليلات",
      nav_sim: "المحاكاة", nav_sources: "المصادر", nav_method: "المنهج",
      lang: "English", search: "ابحث في التحليلات…", all: "كل الأقسام",
      shown: "معروض", of: "من", analyses: "تحليلاً",
      kpis: "لمحة سريعة", what: "ما هذا المشروع", whatp: "مصدر واحد، محلَّل دون إنترنت: كل رقم أدناه معاد حسابه من الملفات التي ينشرها المصدر، وكل تحليل يُقفل باستنتاج من أرقامه نفسها.",
      datasets: "البيانات", rows: "صفاً", cols: "عموداً", coverage: "التغطية", prov: "المصدر",
      quality: "مشاكل البيانات التي وُجدت وكيف عولجت", issue: "المشكلة", severity: "الخطورة", handled: "المعالجة",
      formula: "المعادلة", assumption: "الافتراض", conclusion: "الاستنتاج", analogy: "بالكلام العادي", why: "لماذا يهم",
      sim_title: "المحاكاة", measured: "مقيس", projected: "متوقع", reset: "إعادة الضبط",
      reverse: "حساب عكسي", sources_title: "المصادر والرخص والبصمات",
      method_title: "المنهج والحدود", steps: "خط البناء", defs: "التعريفات", verify: "تحقق مستقل", limits: "الحدود",
      checked: "رقماً تم فحصه", matched: "مطابق", fig: "الرقم", expected: "المعاد حسابه", printed: "في التطبيق", status: "الحالة",
      ok: "مطابق", bad: "مختلف", retrieved: "تاريخ السحب", licence: "الرخصة", citation: "الاقتباس",
      built: "تاريخ البناء", noscript: "هذا التطبيق يحتاج جافاسكربت. كل البيانات مدمجة في الملف، ولا شيء يُسحب من الشبكة.",
      table: "الجدول الكامل", download: "تنزيل CSV", simnote: "كل مخرج موسوم: مقيس أو متوقع.",
      target: "الهدف", result: "النتيجة", unit: "الوحدة"
    }
  };

  var state = {
    lang: qs.get("lang") || localStorage.getItem("od_lang") || "ar",
    screen: qs.get("screen") || "overview",
    sec: "all", q: ""
  };
  if (state.lang !== "ar" && state.lang !== "en") state.lang = "ar";
  var L = function (o) { return o ? (o[state.lang] != null ? o[state.lang] : o.en) : ""; };
  var t = function (k) { return T[state.lang][k] || k; };
  var el = function (tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };

  /* ---------- formatting ---------- */
  function nf(v, d) {
    if (v == null || isNaN(v)) return "—";
    d = d == null ? 0 : d;
    var s = Math.abs(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
    return (v < 0 ? "-" : "") + s;
  }
  function fmt(v, kind) {
    if (v == null || isNaN(v)) return "—";
    if (kind === "pct") return nf(v * 100, 1) + "%";
    if (kind === "pct0") return nf(v * 100, 0) + "%";
    if (kind === "dec1") return nf(v, 1);
    if (kind === "dec2") return nf(v, 2);
    if (kind === "dec3") return nf(v, 3);
    if (kind === "money") return nf(v, 0);
    return nf(v, 0);
  }
  function shortNum(v) {
    var a = Math.abs(v);
    if (a >= 1e9) return nf(v / 1e9, 1) + "B";
    if (a >= 1e6) return nf(v / 1e6, 1) + "M";
    if (a >= 1e4) return nf(v / 1e3, 0) + "k";
    return nf(v, a < 10 ? 1 : 0);
  }

  /* ---------- charts (hand-written SVG) ---------- */
  var PAL = ["#0f6b5f", "#b4541e", "#2c5d8f", "#7a4b8f", "#8a7b1f", "#a8341a", "#1f7a4d", "#5a6b7c"];
  function niceTicks(min, max, n) {
    if (min === max) { min -= 1; max += 1; }
    var span = max - min, step = Math.pow(10, Math.floor(Math.log(span / n) / Math.LN10)), err = span / n / step;
    if (err >= 7.5) step *= 10; else if (err >= 3.5) step *= 5; else if (err >= 1.5) step *= 2;
    var lo = Math.floor(min / step) * step, hi = Math.ceil(max / step) * step, out = [];
    for (var v = lo; v <= hi + step / 2; v += step) out.push(Math.round(v * 1e6) / 1e6);
    return out;
  }
  function svgEl(w, h) {
    var s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("viewBox", "0 0 " + w + " " + h); s.setAttribute("role", "img");
    return s;
  }
  function mk(tag, attrs, txt) {
    var e = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (txt != null) e.textContent = txt;
    return e;
  }
  function chartFrame(host, w, h, pad) {
    var s = svgEl(w, h); host.innerHTML = ""; host.appendChild(s);
    return { s: s, w: w, h: h, pad: pad, iw: w - pad.l - pad.r, ih: h - pad.t - pad.b };
  }
  function axes(c, ticks, ymax, ymin, yfmt, xlabels, rotate) {
    var p = c.pad, y = function (v) { return p.t + c.ih - (v - ymin) / (ymax - ymin) * c.ih; };
    ticks.forEach(function (v) {
      var yy = y(v);
      c.s.appendChild(mk("line", { x1: p.l, x2: p.l + c.iw, y1: yy, y2: yy, class: "gridline" }));
      c.s.appendChild(mk("text", { x: p.l - 8, y: yy + 4, "text-anchor": "end" }, fmt(v, yfmt)));
    });
    c.s.appendChild(mk("line", { x1: p.l, x2: p.l + c.iw, y1: y(ymin), y2: y(ymin), class: "axis" }));
    var n = xlabels.length, step = Math.ceil(n / (c.iw > 520 ? 12 : 7));
    xlabels.forEach(function (lb, i) {
      if (n > 14 && i % step !== 0 && i !== n - 1) return;
      var x = p.l + (n === 1 ? c.iw / 2 : i * c.iw / (n - 1));
      var tx = mk("text", { x: x, y: p.t + c.ih + 18, "text-anchor": rotate ? "end" : "middle" }, String(lb));
      if (rotate) tx.setAttribute("transform", "rotate(-35 " + x + " " + (p.t + c.ih + 18) + ")");
      c.s.appendChild(tx);
    });
    return y;
  }
  function lineChart(host, o) {
    var w = 760, h = o.h || 280, c = chartFrame(host, w, h, { l: 58, r: 16, t: 14, b: 34 });
    var all = [];
    o.series.forEach(function (s) { s.values.forEach(function (v) { if (v != null && !isNaN(v)) all.push(v); }); });
    var mn = o.min != null ? o.min : Math.min.apply(null, all), mx = Math.max.apply(null, all);
    if (mn > 0) mn = 0;
    var ticks = niceTicks(mn, mx, 5); mn = Math.min(mn, ticks[0]); mx = Math.max(mx, ticks[ticks.length - 1]);
    var y = axes(c, ticks, mx, mn, o.yfmt, o.x, o.rotate);
    var n = o.x.length;
    o.series.forEach(function (s, si) {
      var col = s.color || PAL[si % PAL.length], d = "", started = false;
      s.values.forEach(function (v, i) {
        if (v == null || isNaN(v)) return;
        var x = c.pad.l + (n === 1 ? c.iw / 2 : i * c.iw / (n - 1));
        d += (started ? "L" : "M") + x.toFixed(1) + " " + y(v).toFixed(1); started = true;
      });
      if (o.fill && o.series.length === 1 && d) {
        var first = null, last = null;
        s.values.forEach(function (v, i) { if (v != null && !isNaN(v)) { if (first === null) first = i; last = i; } });
        var x0 = c.pad.l + first * c.iw / (n - 1), x1 = c.pad.l + last * c.iw / (n - 1);
        var dd = d + "L" + x1.toFixed(1) + " " + y(mn).toFixed(1) + "L" + x0.toFixed(1) + " " + y(mn).toFixed(1) + "Z";
        c.s.appendChild(mk("path", { d: dd, fill: col, opacity: ".10" }));
      }
      c.s.appendChild(mk("path", { d: d, fill: "none", stroke: col, "stroke-width": 2.2, "stroke-linejoin": "round" }));
      s.values.forEach(function (v, i) {
        if (v == null || isNaN(v)) return;
        var x = c.pad.l + (n === 1 ? c.iw / 2 : i * c.iw / (n - 1));
        var dot = mk("circle", { cx: x, cy: y(v), r: n > 40 ? 1.6 : 2.8, fill: col });
        dot.appendChild(mk("title", {}, (o.x[i] != null ? o.x[i] : "") + ": " + fmt(v, o.yfmt)));
        c.s.appendChild(dot);
      });
    });
  }
  function barChart(host, o) {
    var w = 760, h = o.h || 280, c = chartFrame(host, w, h, { l: 58, r: 16, t: 14, b: o.rotate ? 92 : 34 });
    var all = o.values.filter(function (v) { return v != null && !isNaN(v); });
    var mx = Math.max.apply(null, all), mn = o.min != null ? o.min : 0;
    var ticks = niceTicks(mn, mx, 5); mx = Math.max(mx, ticks[ticks.length - 1]);
    var p = c.pad, bw = c.iw / o.values.length;
    var y = function (v) { return p.t + c.ih - (v - mn) / (mx - mn) * c.ih; };
    ticks.forEach(function (v) {
      c.s.appendChild(mk("line", { x1: p.l, x2: p.l + c.iw, y1: y(v), y2: y(v), class: "gridline" }));
      c.s.appendChild(mk("text", { x: p.l - 8, y: y(v) + 4, "text-anchor": "end" }, fmt(v, o.yfmt)));
    });
    c.s.appendChild(mk("line", { x1: p.l, x2: p.l + c.iw, y1: y(mn), y2: y(mn), class: "axis" }));
    o.values.forEach(function (v, i) {
      var x = p.l + i * bw + bw * 0.16, wd = bw * 0.68;
      var r = mk("rect", { x: x, y: y(v), width: wd, height: Math.max(1, y(mn) - y(v)), rx: 2, fill: o.color || PAL[0], opacity: o.opacity || .92 });
      r.appendChild(mk("title", {}, o.labels[i] + ": " + fmt(v, o.yfmt)));
      c.s.appendChild(r);
      if (o.showValues && o.values.length <= 26) {
        var tx = mk("text", { x: x + wd / 2, y: y(v) - 4, "text-anchor": "middle", class: "lbl" }, shortNum(v));
        c.s.appendChild(tx);
      }
      var step = Math.ceil(o.values.length / (c.iw > 520 ? 18 : 9));
      if (o.values.length <= 40 || i % step === 0) {
        var ty = p.t + c.ih + 16, lb = mk("text", { x: x + wd / 2, y: ty, "text-anchor": o.rotate ? "end" : "middle" }, String(o.labels[i]));
        if (o.rotate) lb.setAttribute("transform", "rotate(-35 " + (x + wd / 2) + " " + ty + ")");
        c.s.appendChild(lb);
      }
    });
  }
  function groupedBars(host, o) {
    var w = 760, h = o.h || 300, c = chartFrame(host, w, h, { l: 58, r: 16, t: 14, b: o.rotate ? 92 : 36 });
    var all = [];
    o.series.forEach(function (s) { s.values.forEach(function (v) { if (v != null && !isNaN(v)) all.push(v); }); });
    var mx = Math.max.apply(null, all), ticks = niceTicks(0, mx, 5); mx = ticks[ticks.length - 1];
    var p = c.pad, n = o.labels.length, gw = c.iw / n, bw = gw / (o.series.length + 0.6);
    var y = function (v) { return p.t + c.ih - v / mx * c.ih; };
    ticks.forEach(function (v) {
      c.s.appendChild(mk("line", { x1: p.l, x2: p.l + c.iw, y1: y(v), y2: y(v), class: "gridline" }));
      c.s.appendChild(mk("text", { x: p.l - 8, y: y(v) + 4, "text-anchor": "end" }, fmt(v, o.yfmt)));
    });
    o.series.forEach(function (s, si) {
      s.values.forEach(function (v, i) {
        var x = p.l + i * gw + bw * (si + 0.3), wd = bw * 0.92;
        var r = mk("rect", { x: x, y: y(v), width: wd, height: Math.max(1, y(0) - y(v)), rx: 2, fill: s.color || PAL[si % PAL.length] });
        r.appendChild(mk("title", {}, o.labels[i] + " — " + L(s) + ": " + fmt(v, o.yfmt)));
        c.s.appendChild(r);
      });
    });
    var step = Math.ceil(n / (c.iw > 520 ? 16 : 8));
    o.labels.forEach(function (lb, i) {
      if (n > 16 && i % step !== 0 && i !== n - 1) return;
      var x = p.l + i * gw + gw / 2, ty = p.t + c.ih + 16;
      var tx = mk("text", { x: x, y: ty, "text-anchor": o.rotate ? "end" : "middle" }, String(lb));
      if (o.rotate) tx.setAttribute("transform", "rotate(-35 " + x + " " + ty + ")");
      c.s.appendChild(tx);
    });
  }
  function legend(host, series) {
    var d = el("div", "legend");
    series.forEach(function (s, i) {
      d.appendChild(el("span", null, '<i style="background:' + (s.color || PAL[i % PAL.length]) + '"></i>' + L(s)));
    });
    host.appendChild(d);
  }
  function chartCard(host, item) {
    var card = el("div", "card");
    card.appendChild(el("h3", null, L(item)));
    var box = el("div", "chart"); card.appendChild(box);
    host.appendChild(card);
    setTimeout(function () {
      if (item.kind === "bar") barChart(box, { labels: item.x, values: item.series[0].values, yfmt: item.yfmt, rotate: item.rotate, showValues: item.showValues });
      else if (item.kind === "grouped") { groupedBars(box, { labels: item.x, series: item.series, yfmt: item.yfmt, rotate: item.rotate }); legend(card, item.series); }
      else { lineChart(box, { x: item.x, series: item.series, yfmt: item.yfmt, rotate: item.rotate, fill: item.series.length === 1 }); if (item.series.length > 1) legend(card, item.series); }
    }, 0);
    if (item.note) card.appendChild(el("p", "small", L(item.note)));
    return card;
  }

  /* ---------- screens ---------- */
  function screenOverview(root) {
    var m = DATA.meta;
    var head = el("div", "card");
    head.appendChild(el("h2", null, t("what")));
    head.appendChild(el("p", "lead", DATA.meta.what ? L(DATA.meta.what) : t("whatp")));
    root.appendChild(head);

    var kg = el("div", "grid g4");
    (DATA.kpis || []).forEach(function (k) {
      var d = el("div", "kpi");
      d.appendChild(el("div", "v", k.value));
      d.appendChild(el("div", "l", L(k)));
      if (k.sub) d.appendChild(el("div", "s", L(k.sub)));
      kg.appendChild(d);
    });
    root.appendChild(el("h2", null, t("kpis")));
    root.appendChild(kg);

    root.appendChild(el("h2", null, t("datasets")));
    var dg = el("div", "grid g2");
    (DATA.datasets || []).forEach(function (d) {
      var c = el("div", "card");
      c.appendChild(el("h3", null, L(d)));
      c.appendChild(el("p", "small", L(d.cover)));
      var tb = el("table");
      var rows = [[t("rows"), nf(d.rows)], [t("cols"), nf(d.cols)]];
      (d.facts || []).forEach(function (f) { rows.push([L(f), f.value]); });
      rows.forEach(function (r) {
        var tr = el("tr"); tr.appendChild(el("th", null, r[0])); tr.appendChild(el("td", "num", r[1])); tb.appendChild(tr);
      });
      c.appendChild(tb);
      c.appendChild(el("p", "small", "<strong>" + t("prov") + ":</strong> " + L(d.prov)));
      dg.appendChild(c);
    });
    root.appendChild(dg);

    if ((DATA.quality || []).length) {
      root.appendChild(el("h2", null, t("quality")));
      var q = el("div", "card"); var tb = el("table");
      var hr = el("tr"); [t("issue"), t("severity"), t("handled")].forEach(function (x) { hr.appendChild(el("th", null, x)); }); tb.appendChild(hr);
      DATA.quality.forEach(function (it) {
        var q = it[state.lang] || it.en, tr = el("tr");
        var c1 = el("td"); c1.appendChild(el("strong", null, q.title)); c1.appendChild(el("div", "small", q.detail)); tr.appendChild(c1);
        tr.appendChild(el("td", null, '<span class="sev ' + it.sev + '">' + it.sev + "</span>"));
        tr.appendChild(el("td", null, L(it.handling)));
        tb.appendChild(tr);
      });
      q.appendChild(tb); root.appendChild(q);
    }
  }

  function screenData(root) {
    (DATA.datasets || []).forEach(function (d) {
      var c = el("div", "card");
      c.appendChild(el("h2", null, L(d)));
      c.appendChild(el("p", "small", L(d.cover)));
      var cols = el("table");
      var hr = el("tr"); ["#", state.lang === "ar" ? "العمود" : "Column", state.lang === "ar" ? "النوع" : "Type", state.lang === "ar" ? "ملاحظة" : "Note"].forEach(function (x) { hr.appendChild(el("th", null, x)); });
      cols.appendChild(hr);
      (d.columns || []).forEach(function (col, i) {
        var tr = el("tr"); tr.appendChild(el("td", "num", String(i + 1)));
        tr.appendChild(el("td", null, "<code>" + col.name + "</code>"));
        tr.appendChild(el("td", null, col.type));
        tr.appendChild(el("td", "small", L(col.note) || ""));
        cols.appendChild(tr);
      });
      c.appendChild(cols);
      if (d.sample) {
        c.appendChild(el("h3", null, t("table")));
        var sc = el("div", "scroll"), tb = el("table");
        var hr2 = el("tr"); d.sample.cols.forEach(function (x) { hr2.appendChild(el("th", null, x)); }); tb.appendChild(hr2);
        d.sample.rows.forEach(function (r) {
          var tr = el("tr"); r.forEach(function (v) { tr.appendChild(el("td", null, String(v))); }); tb.appendChild(tr);
        });
        sc.appendChild(tb); c.appendChild(sc);
      }
      root.appendChild(c);
    });
  }

  function screenSeries(root) {
    (DATA.series || []).forEach(function (it) { chartCard(root, it); });
  }

  function screenAnalyses(root) {
    var bar = el("div", "controls");
    var inp = el("input"); inp.type = "search"; inp.placeholder = t("search"); inp.value = state.q;
    var sel = el("select");
    sel.appendChild(new Option(t("all"), "all"));
    (DATA.sections || []).forEach(function (s) { sel.appendChild(new Option(L(s) + " (" + s.count + ")", s.key)); });
    sel.value = state.sec;
    var cnt = el("span", "small");
    bar.appendChild(inp); bar.appendChild(sel); bar.appendChild(cnt);
    root.appendChild(bar);
    var host = el("div"); root.appendChild(host);

    function draw() {
      host.innerHTML = "";
      var list = (DATA.analyses || []).filter(function (a) {
        if (state.sec !== "all" && a.sec !== state.sec) return false;
        if (!state.q) return true;
        var q = state.q.toLowerCase();
        return (L(a).title + " " + a.en.title + " " + a.ar.title + " " + L(a).conclusion + " " + L(a).detail).toLowerCase().indexOf(q) >= 0;
      });
      cnt.textContent = list.length + " " + t("shown") + " " + t("of") + " " + (DATA.analyses || []).length + " " + t("analyses");
      list.forEach(function (a) {
        var d = el("div", "ana"); d.id = "an-" + a.n;
        var hd = el("div", "hd");
        hd.appendChild(el("span", "no", "#" + a.n));
        hd.appendChild(el("span", "ti", L(a).title));
        var sec = (DATA.sections || []).filter(function (s) { return s.key === a.sec; })[0];
        if (sec) hd.appendChild(el("span", "chip", L(sec)));
        d.appendChild(hd);
        d.appendChild(el("div", "fig", typeof a.fig === "string" ? a.fig : L(a.fig)));
        d.appendChild(el("div", "dt", L(a).detail));
        var dl = el("dl");
        [[t("formula"), '<span class="fx">' + L(a).formula + "</span>"], [t("assumption"), L(a).assumption], [t("conclusion"), "<strong>" + L(a).conclusion + "</strong>"]].forEach(function (r) {
          dl.appendChild(el("dt", null, r[0])); dl.appendChild(el("dd", null, r[1]));
        });
        d.appendChild(dl);
        if (L(a).analogy || L(a).why) {
          var det = el("details", "more");
          det.appendChild(el("summary", null, t("analogy") + " / " + t("why")));
          if (L(a).analogy) det.appendChild(el("p", null, "<strong>" + t("analogy") + ":</strong> " + L(a).analogy));
          if (L(a).why) det.appendChild(el("p", null, "<strong>" + t("why") + ":</strong> " + L(a).why));
          d.appendChild(det);
        }
        host.appendChild(d);
      });
    }
    inp.oninput = function () { state.q = inp.value; draw(); };
    sel.onchange = function () { state.sec = sel.value; draw(); };
    draw();
  }

  /* ---------- simulation ---------- */
  function gauss(rng) { var u = 0, v = 0; while (u === 0) u = rng(); while (v === 0) v = rng(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
  function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

  function runThreshold(m, p) {
    var counts = m.data.counts, labels = m.data.labels, thr = Math.max(0, Math.min(counts.length - 1, Math.round(p.t) - 1));
    var tot = counts.reduce(function (a, b) { return a + b; }, 0);
    var acc = 0, i;
    for (i = 0; i <= thr && i < counts.length; i++) acc += counts[i];
    var wsum = 0, w = 0;
    counts.forEach(function (c, k) { wsum += c * (k + 1); w += c; });
    var out = [
      { k: state.lang === "ar" ? "مستندات في المتناول" : "Documents within reach", v: nf(acc), tag: "measured" },
      { k: state.lang === "ar" ? "نسبة من المجموع" : "Share of the collection", v: fmt(acc / tot, "pct"), tag: "measured" },
      { k: state.lang === "ar" ? "مستندات خارج المتناول" : "Documents out of reach", v: nf(tot - acc), tag: "measured" },
      { k: state.lang === "ar" ? "أعلى مستوى مفتوح" : "Highest level opened", v: labels[thr] || "", tag: "measured" }
    ];
    var need = Math.ceil(tot * p.target);
    var cum = 0, needLvl = counts.length - 1;
    for (i = 0; i < counts.length; i++) { cum += counts[i]; if (cum >= need) { needLvl = i; break; } }
    return {
      rows: out,
      rev: (state.lang === "ar" ? "لتغطية " : "To reach ") + fmt(p.target, "pct") + (state.lang === "ar" ? " من المجموعة يلزم فتح حتى المستوى " : " of the collection, the reader must reach level ") + (labels[needLvl] || "") + " (" + (needLvl + 1) + ")."
    };
  }
  function runOrdinal(m, p) {
    var c19 = m.data.counts19, map7 = m.data.map7, map5 = m.data.map5, map3 = m.data.map3;
    var a = p.a, decay = p.d;
    var K = c19.length, tot = c19.reduce(function (x, y) { return x + y; }, 0);
    var trans = [], r, c;
    for (r = 0; r < K; r++) {
      trans.push(new Array(K).fill(0));
      var rest = 1 - a, w1 = 0, w2 = 0;
      if (r > 0) w1 = 1; if (r < K - 1) w2 = 1;
      var sw = w1 + w2; if (sw === 0) { trans[r][r] = 1; continue; }
      var share = rest / sw;
      if (r > 0) trans[r][r - 1] = share * (1 - decay) + share * decay * 0.5;
      if (r < K - 1) trans[r][r + 1] = share * (1 - decay) + share * decay * 0.5;
      trans[r][r] = a + (rest - (trans[r][r - 1] || 0) - (trans[r][r + 1] || 0));
    }
    function accFor(map) {
      var ok = 0;
      for (var i = 0; i < K; i++) for (var j = 0; j < K; j++) if (map[i] === map[j]) ok += c19[i] * trans[i][j];
      return ok / tot;
    }
    var A19 = accFor(Array.from({ length: K }, function (_, i) { return i; }));
    var A7 = accFor(map7), A5 = accFor(map5), A3 = accFor(map3);
    var rows = [
      { k: "Acc19", v: fmt(A19, "pct"), tag: "projected" },
      { k: "Acc7", v: fmt(A7, "pct"), tag: "projected" },
      { k: "Acc5", v: fmt(A5, "pct"), tag: "projected" },
      { k: "Acc3", v: fmt(A3, "pct"), tag: "projected" }
    ];
    // bisection for the exact-level accuracy needed to hit the target Acc3
    var lo = 0, hi = 1, target = p.target, mid, val;
    for (var it = 0; it < 40; it++) {
      mid = (lo + hi) / 2;
      var saved = a; a = mid;
      // recompute with mid
      var trans2 = [];
      for (var r2 = 0; r2 < K; r2++) {
        trans2.push(new Array(K).fill(0));
        var rest2 = 1 - mid, w1b = (r2 > 0 ? 1 : 0), w2b = (r2 < K - 1 ? 1 : 0), sw2 = w1b + w2b;
        if (sw2 === 0) { trans2[r2][r2] = 1; continue; }
        var sh2 = rest2 / sw2;
        if (r2 > 0) trans2[r2][r2 - 1] = sh2 * (1 - decay) + sh2 * decay * 0.5;
        if (r2 < K - 1) trans2[r2][r2 + 1] = sh2 * (1 - decay) + sh2 * decay * 0.5;
        trans2[r2][r2] = mid + (rest2 - (trans2[r2][r2 - 1] || 0) - (trans2[r2][r2 + 1] || 0));
      }
      var ok3 = 0;
      for (var i3 = 0; i3 < K; i3++) for (var j3 = 0; j3 < K; j3++) if (map3[i3] === map3[j3]) ok3 += c19[i3] * trans2[i3][j3];
      val = ok3 / tot; a = saved;
      if (val < target) lo = mid; else hi = mid;
    }
    return {
      rows: rows,
      rev: (state.lang === "ar" ? "للوصول إلى Acc3 = " : "To reach Acc3 = ") + fmt(target, "pct") + (state.lang === "ar" ? " يلزم دقة على المستوى الدقيق " : ", the exact-level accuracy must be ") + fmt((lo + hi) / 2, "pct") + (state.lang === "ar" ? " عند نفس الانحدار." : " at this decay.")
    };
  }
  function runMonte(m, p) {
    // lognormal with the same mean and standard deviation as the measured quantity, so no draw can go negative
    var rng = mulberry32(m.data.seed || 42), n = Math.round(p.n), vals = [];
    var mu = m.data.mean, sd = m.data.sd;
    var sig2 = Math.log(1 + (sd * sd) / (mu * mu)), sig = Math.sqrt(sig2), lm = Math.log(mu) - sig2 / 2;
    for (var i = 0; i < n; i++) vals.push(Math.exp(lm + sig * gauss(rng)));
    vals.sort(function (a, b) { return a - b; });
    var mean = vals.reduce(function (a, b) { return a + b; }, 0) / n;
    var q = function (f) { return vals[Math.min(n - 1, Math.max(0, Math.floor(f * n)))]; };
    var rows = [
      { k: state.lang === "ar" ? "المتوسط" : "Mean", v: fmt(mean, m.data.yfmt || "dec1"), tag: "projected" },
      { k: state.lang === "ar" ? "الوسيط" : "Median", v: fmt(q(.5), m.data.yfmt || "dec1"), tag: "projected" },
      { k: "p5", v: fmt(q(.05), m.data.yfmt || "dec1"), tag: "projected" },
      { k: "p95", v: fmt(q(.95), m.data.yfmt || "dec1"), tag: "projected" },
      { k: state.lang === "ar" ? "الانحراف المعياري" : "Standard deviation", v: fmt(Math.sqrt(vals.reduce(function (a, b) { return a + (b - mean) * (b - mean); }, 0) / n), m.data.yfmt || "dec1"), tag: "projected" }
    ];
    var hit = vals.filter(function (v) { return v >= p.target; }).length / n;
    return {
      rows: rows,
      rev: (state.lang === "ar" ? "احتمال تجاوز الهدف " : "Probability of clearing the target ") + fmt(p.target, m.data.yfmt || "dec1") + " = " + fmt(hit, "pct") + "."
    };
  }

  function runBudget(m, p) {
    var sizes = m.data.sizes.slice().sort(function (a, b) { return a - b; });
    var tot = sizes.reduce(function (a, b) { return a + b; }, 0), budget = p.budget * m.data.unit;
    var cum = 0, cnt = 0;
    for (var i = 0; i < sizes.length; i++) { if (cum + sizes[i] > budget) break; cum += sizes[i]; cnt++; }
    var rows = [
      { k: state.lang === "ar" ? "مناطق كاملة" : "Complete extracts", v: nf(cnt), tag: "measured" },
      { k: state.lang === "ar" ? "من إجمالي المناطق" : "Of all extracts", v: fmt(cnt / sizes.length, "pct"), tag: "measured" },
      { k: state.lang === "ar" ? "جيجابايت مستخدمة" : "Gigabytes used", v: nf(cum / m.data.unit, 2), tag: "measured" },
      { k: state.lang === "ar" ? "من حجم الأرشيف" : "Of the archive", v: fmt(cum / tot, "pct"), tag: "measured" },
      { k: state.lang === "ar" ? "أكبر منطقة دخلت" : "Largest extract included", v: nf(sizes[cnt - 1] / m.data.unit, 2), tag: "measured" }
    ];
    var need = Math.ceil(p.target * sizes.length), acc = 0, k = 0;
    for (k = 0; k < sizes.length && k < need; k++) acc += sizes[k];
    return {
      rows: rows,
      rev: (state.lang === "ar" ? "لتغطية " : "To cover ") + fmt(p.target, "pct") + (state.lang === "ar" ? " من المناطق بالأصغر أولاً يلزم " : " of extracts smallest-first needs ") + nf(acc / m.data.unit, 1) + (state.lang === "ar" ? " جيجابايت." : " GB.")
    };
  }

  function screenSim(root) {
    root.appendChild(el("p", "lead", t("simnote")));
    (DATA.sims || []).forEach(function (m) {
      var card = el("div", "card");
      card.appendChild(el("h3", null, L(m)));
      card.appendChild(el("p", "small", L(m.desc)));
      var box = el("div", "simbox");
      var left = el("div"), right = el("div");
      box.appendChild(left); box.appendChild(right); card.appendChild(box); root.appendChild(card);
      var params = {};
      m.params.forEach(function (p) {
        params[p.id] = p.value;
        var d = el("div", "simctl");
        d.appendChild(el("label", null, L(p) + " <span class='val' id='v-" + m.id + "-" + p.id + "'>" + p.value + (p.unit ? " " + L(p.unit) : "") + "</span>"));
        var r = el("input"); r.type = "range"; r.min = p.min; r.max = p.max; r.step = p.step; r.value = p.value;
        r.oninput = function () {
          params[p.id] = parseFloat(r.value);
          document.getElementById("v-" + m.id + "-" + p.id).textContent = r.value + (p.unit ? " " + L(p.unit) : "");
          draw();
        };
        d.appendChild(r); left.appendChild(d);
      });
      var btn = el("button", "pill", t("reset"));
      btn.onclick = function () { location.reload(); };
      left.appendChild(btn);
      var out = el("div"); right.appendChild(out);
      function draw() {
        out.innerHTML = "";
        var res = m.kind === "ordinal" ? runOrdinal(m, params) : m.kind === "montecarlo" ? runMonte(m, params) : m.kind === "budget" ? runBudget(m, params) : runThreshold(m, params);
        var tb = el("table");
        var hr = el("tr"); [t("result"), "", ""].forEach(function (x, i) { if (i < 2) hr.appendChild(el("th", null, i === 0 ? t("result") : "")); }); tb.appendChild(hr);
        res.rows.forEach(function (r) {
          var tr = el("tr");
          tr.appendChild(el("td", null, r.k));
          tr.appendChild(el("td", "num", r.v));
          tr.appendChild(el("td", null, '<span class="tag ' + (r.tag === "projected" ? "proj" : "") + '">' + t(r.tag) + "</span>"));
          tb.appendChild(tr);
        });
        out.appendChild(tb);
        out.appendChild(el("p", "note", "<strong>" + t("reverse") + ":</strong> " + res.rev));
        if (m.note) out.appendChild(el("p", "small", L(m.note)));
      }
      draw();
    });
  }

  function screenSources(root) {
    var c = el("div", "card");
    c.appendChild(el("h2", null, t("sources_title")));
    (DATA.sources || []).forEach(function (s) {
      var d = el("div", "src");
      d.appendChild(el("div", "nm", s.name));
      d.appendChild(el("div", "meta", t("licence") + ": " + s.licence + " · " + t("retrieved") + ": " + s.retrieved));
      if (s.url) d.appendChild(el("div", null, '<a href="' + s.url + '" target="_blank" rel="noopener">' + s.url + "</a>"));
      if (s.what) d.appendChild(el("div", "small", L(s.what)));
      if (s.sha256) d.appendChild(el("div", "small", "<code>sha256 " + s.sha256 + "</code>"));
      if (s.citation) d.appendChild(el("div", "small", "<em>" + s.citation + "</em>"));
      c.appendChild(d);
    });
    root.appendChild(c);
  }

  function screenMethod(root) {
    var c = el("div", "card");
    c.appendChild(el("h2", null, t("method_title")));
    c.appendChild(el("h3", null, t("steps")));
    var ol = el("ol");
    (DATA.method.steps || []).forEach(function (s) { ol.appendChild(el("li", null, L(s))); });
    c.appendChild(ol);
    if ((DATA.method.defs || []).length) {
      c.appendChild(el("h3", null, t("defs")));
      var tb = el("table");
      DATA.method.defs.forEach(function (d) {
        var tr = el("tr"); tr.appendChild(el("th", null, L(d))); tr.appendChild(el("td", null, L(d.definition))); tb.appendChild(tr);
      });
      c.appendChild(tb);
    }
    var v = DATA.method.verify || {};
    if (v.rows) {
      c.appendChild(el("h3", null, t("verify")));
      c.appendChild(el("p", null, "<strong>" + v.matched + "/" + v.checked + "</strong> " + t("checked") + " · " + t("matched")));
      var vt = el("table");
      var hr = el("tr"); [t("fig"), t("expected"), t("printed"), t("status")].forEach(function (x) { hr.appendChild(el("th", null, x)); }); vt.appendChild(hr);
      v.rows.forEach(function (r) {
        var tr = el("tr");
        tr.appendChild(el("td", "small", r[0]));
        tr.appendChild(el("td", "num", r[1]));
        tr.appendChild(el("td", "num", r[2]));
        tr.appendChild(el("td", null, r[3] ? '<span class="sev inconsistency">' + t("ok") + "</span>" : '<span class="sev error">' + t("bad") + "</span>"));
        vt.appendChild(tr);
      });
      var sc = el("div", "scroll"); sc.appendChild(vt); c.appendChild(sc);
    }
    if ((DATA.method.limits || []).length) {
      c.appendChild(el("h3", null, t("limits")));
      var ul = el("ul");
      DATA.method.limits.forEach(function (x) { ul.appendChild(el("li", null, L(x))); });
      c.appendChild(ul);
    }
    root.appendChild(c);
  }

  /* ---------- shell ---------- */
  function build() {
    document.documentElement.lang = state.lang;
    document.body.dir = state.lang === "ar" ? "rtl" : "ltr";
    document.title = L(DATA.meta);
    document.body.innerHTML = "";
    var hd = el("header", "top"), w = el("div", "wrap");
    var bl = el("div", "brandline");
    var tl = el("div");
    tl.appendChild(el("div", null, '<span class="badge">Open Data · ' + DATA.meta.num + "/100</span><span class='badge'>" + L(DATA.meta.kind) + "</span>"));
    tl.appendChild(el("h1", null, L(DATA.meta)));
    tl.appendChild(el("p", "sub", L(DATA.meta.sub)));
    bl.appendChild(tl);
    var lb = el("button", "langbtn", t("lang"));
    lb.onclick = function () { state.lang = state.lang === "ar" ? "en" : "ar"; localStorage.setItem("od_lang", state.lang); build(); };
    bl.appendChild(lb);
    w.appendChild(bl);
    var nav = el("nav", "tabs");
    var screens = [["overview", "nav_overview"], ["data", "nav_data"], ["series", "nav_series"], ["analyses", "nav_analyses"], ["sim", "nav_sim"], ["sources", "nav_sources"], ["method", "nav_method"]];
    screens.forEach(function (s) {
      var b = el("button", null, t(s[1]));
      b.onclick = function () { state.screen = s[0]; build(); };
      if (state.screen === s[0]) b.className = "on";
      nav.appendChild(b);
    });
    w.appendChild(nav); hd.appendChild(w); document.body.appendChild(hd);
    var main = el("div", "wrap");
    var sec = el("section", "screen on");
    main.appendChild(sec); document.body.appendChild(main);
    var fn = { overview: screenOverview, data: screenData, series: screenSeries, analyses: screenAnalyses, sim: screenSim, sources: screenSources, method: screenMethod }[state.screen] || screenOverview;
    fn(sec);
    var ft = el("footer", null, L(DATA.meta.foot) || "");
    main.appendChild(ft);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", build); else build();
  window.__od = { state: state, fmt: fmt, DATA: DATA };
})();
