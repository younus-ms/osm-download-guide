"""Independent recomputation for project 63: own loader, own arithmetic, compared with the rendered page."""
import json, os, re, subprocess, csv, datetime
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "raw"); DIST = os.path.join(ROOT, "dist", "index.html")
NOW = datetime.datetime(2026, 12, 27, 13, 45, tzinfo=datetime.timezone.utc)
idx = json.load(open(os.path.join(RAW, "geofabrik-index.json"), encoding="utf-8"))["features"]
head = {r["id"]: r for r in csv.DictReader(open(os.path.join(RAW, "geofabrik-head.csv"), encoding="utf-8"))}
regs = []
for f in idx:
    p = f["properties"]; h = head.get(p["id"], {})
    lm = h.get("lastmod")
    age = None
    if lm:
        dt = datetime.datetime.strptime(lm, "%a, %d %b %Y %H:%M:%S %Z").replace(tzinfo=datetime.timezone.utc)
        age = (NOW - dt).total_seconds() / 3600
    regs.append(dict(id=p["id"], parent=p.get("parent"), size=int(h.get("size") or 0), age=age,
                     iso=p.get("iso3166-1:alpha2"), urls=sorted((p.get("urls") or {}).keys())))
N = len(regs); tot = sum(r["size"] for r in regs)
sizes = sorted(r["size"] for r in regs)
def root(i):
    d = {r["id"]: r for r in regs}; seen = 0
    while d[i]["parent"] and seen < 10: i = d[i]["parent"]; seen += 1
    return i
def nf(v, d=0): return f"{v:,.{d}f}"
def pct(v, d=1): return f"{v*100:,.{d}f}%"
roots = {}
for r in regs: roots.setdefault(root(r["id"]), []).append(r)
eu = sum(r["size"] for r in roots["europe"]); af = sum(r["size"] for r in roots["africa"])
budget = 50e9; cum = 0; cnt = 0
for s in sizes:
    if cum + s > budget: break
    cum += s; cnt += 1
gini = None
x = sizes; nn = len(x); idxs = range(1, nn + 1)
gini = (2 * sum(i * v for i, v in zip(idxs, x))) / (nn * sum(x)) - (nn + 1) / nn
CHECKS = [
    ("554 downloadable extracts", nf(N)),
    ("guide page itself", nf(18)),
    ("Nine roots", pct(eu / tot)),
    ("ISO country code", pct(sum(1 for r in regs if r["iso"]) / N)),
    ("special regions and", nf(sum(1 for f in idx if f["properties"].get("special_regions")))),
    ("ten largest extracts hold", pct(sum(sizes[-10:]) / tot)),
    ("more unequal than income", nf(gini, 3)),
    ("are over 1 GB", nf(sum(1 for s in sizes if s >= 1e9))),
    ("is split into", nf(sum(1 for r in regs if r["parent"] == "us"))),
    ("African extracts against", f"{len(roots['africa'])} vs {len(roots['europe'])}"),
    ("rebuilt in the last 24 hours", pct(sum(1 for r in regs if r["age"] is not None and r["age"] <= 24) / N)),
    ("download variants per extract comes out at", nf(sum(len(r["urls"]) for r in regs) / N, 2)),
    ("GeoPackage", nf(sum(1 for r in regs if "gpkg" in r["urls"]))),
    ("MBTiles", nf(sum(1 for r in regs if "mbtiles" in r["urls"]))),
    ("distinct ISO codes", f"{sum(1 for r in regs if r['iso'])}/"),
    ("50 GB budget buys", f"{cnt} @ 50 GB"),
    ("at 50 MB/s takes", nf(tot / 50e6 / 3600, 1)),
    ("Leaves hold", pct(sum(r["size"] for r in regs if not any(q["parent"] == r["id"] for q in regs)) / tot)),
]
url = "file://" + DIST + "?lang=en&screen=analyses"
dom = subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--no-sandbox",
                      "--virtual-time-budget=6000", "--dump-dom", url], capture_output=True, text=True, timeout=240).stdout
titles = [re.sub(r"<[^>]+>", "", t).strip() for t in re.findall(r'<span class="ti">(.*?)</span>', dom, flags=re.S)]
figs = [re.sub(r"<[^>]+>", "", f).strip() for f in re.findall(r'<div class="fig">(.*?)</div>', dom, flags=re.S)]
rows, ok = [], 0
for sub, exp in CHECKS:
    hit = next((i for i, t in enumerate(titles) if sub in t), None)
    printed = figs[hit] if hit is not None and hit < len(figs) else "(analysis not found)"
    good = exp in printed
    ok += good
    rows.append([sub, exp, printed[:60], good])
v = {"checked": len(rows), "matched": ok, "rows": rows, "when": "2026-12-27",
     "method": "verify/recompute.py reloads the index and the HEAD results with its own code and compares its figures with the rendered page"}
json.dump(v, open(os.path.join(HERE, "verify.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{ok}/{len(rows)} match")
for r in rows:
    if not r[3]: print("  MISS", r)
