"""Compute every figure for the OSM download guide / Geofabrik index project (row 63)."""
import json, os, csv, math, hashlib, datetime, re
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "..", "raw")
NOW = datetime.datetime(2026, 12, 27, 13, 45, tzinfo=datetime.timezone.utc)

idx = json.load(open(os.path.join(RAW, "geofabrik-index.json"), encoding="utf-8"))
feats = idx["features"]
head = {r["id"]: r for r in csv.DictReader(open(os.path.join(RAW, "geofabrik-head.csv"), encoding="utf-8"))}

regions = {}
for f in feats:
    p = f["properties"]
    h = head.get(p["id"], {})
    lm = h.get("lastmod") or ""
    dt = None
    if lm:
        dt = datetime.datetime.strptime(lm, "%a, %d %b %Y %H:%M:%S %Z").replace(tzinfo=datetime.timezone.utc)
    regions[p["id"]] = dict(
        id=p["id"], name=p.get("name"), parent=p.get("parent"),
        size=int(h.get("size") or 0), lastmod=lm,
        hours_ago=round((NOW - dt).total_seconds() / 3600, 1) if dt else None,
        iso2=p.get("iso3166-1:alpha2"), iso2_sub=p.get("iso3166-2"),
        slug=p.get("path-slug"), comment=p.get("comment"),
        special=bool(p.get("special_regions")),
        urls=sorted((p.get("urls") or {}).keys()))

def root(rid):
    seen = set()
    while regions[rid]["parent"] and rid not in seen:
        seen.add(rid); rid = regions[rid]["parent"]
    return rid

def depth(rid):
    d = 0
    while regions[rid]["parent"]:
        rid = regions[rid]["parent"]; d += 1
        if d > 10: break
    return d

for r in regions.values():
    r["root"] = root(r["id"]); r["depth"] = depth(r["id"])

ids = sorted(regions)
sizes = np.array([regions[i]["size"] for i in ids], dtype=float)
S = {}
S["n"] = len(ids)
S["total_bytes"] = float(sizes.sum())
S["roots"] = sorted({regions[i]["root"] for i in ids})
S["root_count"] = len(S["roots"])
S["per_root"] = {}
for rt in S["roots"]:
    mem = [i for i in ids if regions[i]["root"] == rt]
    S["per_root"][rt] = dict(n=len(mem), bytes=float(sum(regions[i]["size"] for i in mem)),
                             median=float(np.median([regions[i]["size"] for i in mem])),
                             name=regions[rt]["name"])
S["depth_hist"] = {str(d): sum(1 for i in ids if regions[i]["depth"] == d) for d in sorted({regions[i]["depth"] for i in ids})}
S["leaves"] = sum(1 for i in ids if not any(regions[j]["parent"] == i for j in ids))
S["leaf_bytes"] = float(sum(regions[i]["size"] for i in ids if not any(regions[j]["parent"] == i for j in ids)))
S["nonroot_bytes"] = float(sum(regions[i]["size"] for i in ids if regions[i]["depth"] > 0))
S["parents"] = S["n"] - S["leaves"]
S["children_counts"] = {}
for i in ids:
    c = sum(1 for j in ids if regions[j]["parent"] == i)
    if c:
        S["children_counts"][i] = c
S["max_children"] = max(S["children_counts"].items(), key=lambda x: x[1]) if S["children_counts"] else ("", 0)
S["size"] = dict(total=float(sizes.sum()), mean=float(sizes.mean()), median=float(np.median(sizes)),
                 sd=float(sizes.std()), lo=float(sizes.min()), hi=float(sizes.max()),
                 p10=float(np.percentile(sizes, 10)), p90=float(np.percentile(sizes, 90)),
                 p99=float(np.percentile(sizes, 99)), cv=float(sizes.std() / sizes.mean()))
order = np.sort(sizes)
idxn = np.arange(1, len(order) + 1)
S["gini"] = float((2 * (idxn * order).sum()) / (len(order) * order.sum()) - (len(order) + 1) / len(order))
S["hhi_root"] = float(sum((v["bytes"] / S["total_bytes"]) ** 2 for v in S["per_root"].values()))
S["top10_share"] = float(np.sort(sizes)[-10:].sum() / sizes.sum())
S["top1pct_share"] = float(np.sort(sizes)[-max(1, len(sizes)//100):].sum() / sizes.sum())
S["over_1gb"] = int((sizes >= 1e9).sum())
S["under_1mb"] = int((sizes < 1e6).sum())
S["zero"] = int((sizes == 0).sum())

lags = np.array([regions[i]["hours_ago"] for i in ids if regions[i]["hours_ago"] is not None], dtype=float)
S["lag"] = dict(n=int(len(lags)), mean=float(lags.mean()), median=float(np.median(lags)), sd=float(lags.std()),
                lo=float(lags.min()), hi=float(lags.max()), p90=float(np.percentile(lags, 90)))
S["fresh_24h"] = int((lags <= 24).sum()); S["fresh_48h"] = int((lags <= 48).sum())
S["stale_7d"] = int((lags > 168).sum()); S["stale_30d"] = int((lags > 720).sum())
S["per_root_lag"] = {rt: round(float(np.median([regions[i]["hours_ago"] for i in ids if regions[i]["root"] == rt and regions[i]["hours_ago"] is not None])), 1) for rt in S["roots"]}
S["oldest"] = sorted([dict(id=i, hours=regions[i]["hours_ago"], size=regions[i]["size"], name=regions[i]["name"]) for i in ids if regions[i]["hours_ago"] is not None], key=lambda x: -x["hours"])[:6]
S["newest"] = sorted([dict(id=i, hours=regions[i]["hours_ago"], size=regions[i]["size"], name=regions[i]["name"]) for i in ids if regions[i]["hours_ago"] is not None], key=lambda x: x["hours"])[:6]

def _iso(v):
    if not v: return None
    return tuple(v) if isinstance(v, list) else (v,)
S["iso2"] = sum(1 for i in ids if regions[i]["iso2"])
S["iso2_unique"] = len({_iso(regions[i]["iso2"]) for i in ids if regions[i]["iso2"]})
S["iso2_sub"] = sum(1 for i in ids if regions[i]["iso2_sub"])
S["no_iso"] = S["n"] - S["iso2"]
S["comments"] = sum(1 for i in ids if regions[i]["comment"])
S["special"] = sum(1 for i in ids if regions[i]["special"])
S["missing_variant"] = {}
for i in ids:
    for v in ["geojson","gpkg","history","pbf","pbf-internal","poly","shp","taginfo","updates","mbtiles"]:
        if v not in regions[i]["urls"]:
            S["missing_variant"].setdefault(v, []).append(i)
S["url_variants"] = {}
for i in ids:
    for u in regions[i]["urls"]:
        S["url_variants"][u] = S["url_variants"].get(u, 0) + 1
S["regions"] = [dict(id=i, name=regions[i]["name"], parent=regions[i]["parent"], root=regions[i]["root"],
                     depth=regions[i]["depth"], size=regions[i]["size"], hours=regions[i]["hours_ago"],
                     iso2=regions[i]["iso2"], nurls=len(regions[i]["urls"]), urls=regions[i]["urls"], comment=regions[i]["comment"],
                     special=regions[i]["special"], lastmod=regions[i]["lastmod"]) for i in ids]
S["largest"] = sorted(S["regions"], key=lambda r: -r["size"])[:8]
S["smallest"] = sorted([r for r in S["regions"] if r["size"] > 0], key=lambda r: r["size"])[:8]

# size bands
bands = [(0, 1e6), (1e6, 1e7), (1e7, 1e8), (1e8, 1e9), (1e9, 1e10), (1e10, 1e11), (1e11, 1e12)]
S["bands"] = [dict(lo=int(lo), hi=int(hi), n=int(((sizes >= lo) & (sizes < hi)).sum()),
                   bytes=float(sizes[(sizes >= lo) & (sizes < hi)].sum())) for lo, hi in bands]

# the guide page itself: count its sections and outbound links to download routes
html = open(os.path.join(RAW, "osm-downloading-data.html"), encoding="utf-8").read()
heads = [re.sub(r"<[^>]+>", "", t).strip() for lvl, t in re.findall(r"<h([23])[^>]*>(.*?)</h\1>", html, flags=re.S)]
S["guide_headings"] = [h for h in heads if h]
links = re.findall(r'href="(https?://[^"]+)"', html)
S["guide_links"] = len(links)
dom = {}
for u in links:
    d = re.sub(r"^https?://(www\.)?", "", u).split("/")[0]
    dom[d] = dom.get(d, 0) + 1
S["guide_domains"] = dict(sorted(dom.items(), key=lambda x: -x[1])[:15])
S["guide_domain_count"] = len(dom)
S["guide_bytes"] = len(html)

S["files"] = {}
for f in sorted(os.listdir(RAW)):
    p = os.path.join(RAW, f)
    if os.path.isfile(p):
        S["files"][f] = dict(sha256=hashlib.sha256(open(p, "rb").read()).hexdigest(), bytes=os.path.getsize(p))

json.dump(S, open(os.path.join(HERE, "stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: S[k] for k in ["n", "root_count", "total_bytes", "gini", "top10_share", "fresh_24h", "stale_7d",
                                     "iso2", "leaves", "guide_links", "guide_domain_count"]}, ensure_ascii=False))
print(S["depth_hist"], S["max_children"], S["per_root_lag"])
