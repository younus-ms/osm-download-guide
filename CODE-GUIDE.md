# CODE-GUIDE — how the OSM download guide project is built and how to change it

## Files in source.zip
```
raw/geofabrik-index.json     the Geofabrik index, 554 features, unmodified
raw/geofabrik-head.csv       one row per extract: size in bytes and Last-Modified, from 554 HEAD requests
raw/osm-downloading-data.html  the wiki guide page as served
build/stats.py               every figure computed once -> build/stats.json
build/analyses_a_d.py        sections A-D: the guide and the index, sizes, the region tree, freshness
build/analyses_e_h.py        sections E-H: formats, coverage, continents, download planning
build/payload.py             assembles meta, KPIs, charts, quality issues, simulations, sources -> dist/index.html
verify/recompute.py          independent recomputation of 18 figures against the rendered page
fetch.sh                     the index URL, the guide URL, and the 554-request measurement loop
_shared/od.py, app.css, app.js   the analysis families and the runtime shared by all Open Data projects
```

## Rebuilding
```bash
bash fetch.sh                 # index + guide page + the HEAD measurement sweep (about 40 seconds)
python3 build/stats.py        # -> build/stats.json
python3 build/payload.py      # -> dist/index.html and build/payload.json
python3 verify/recompute.py   # -> verify/verify.json (needs google-chrome)
python3 build/payload.py      # re-run so the Method screen shows the verification table
```

## Where each part lives
| Part | File | Notes |
|---|---|---|
| Header, tabs, language switch | `_shared/app.js` `build()` | reads `?lang=` and `?screen=` first, then `localStorage` |
| Charts | `lineChart`, `barChart`, `groupedBars` | hand-written SVG, `<title>` on every mark |
| Simulations | `runBudget`, `runThreshold`, `runMonte`, `runOrdinal` | each prints a reverse calculation from a target |
| Styling and RTL | `_shared/app.css` | logical properties only |

## Changing an analysis
Use one of the families in `_shared/od.py` (`fam_share`, `fam_rank_table`, `fam_disp`, `fam_quantile`, `fam_ratio`, `fam_gap`, `fam_corr`, `fam_outlier`, `fam_derived`, `fam_check`, `fam_missing`, `fam_hhi`, `fam_topk`) or write a record with the seven fields per language: `title`, `detail`, `formula`, `assumption`, `conclusion`, `analogy`, `why`. Never type a number: every figure comes from `stats.json`.

## Adding a measured column
Add the measurement to `fetch.sh` (or the sweep in `stats.py`), then a field to `regions` in `stats.py`. The Data screen, the sample table and the analyses all read from there.

## Verification rules
- `verify/recompute.py` imports nothing from `build/`; it re-reads the index and the measurement CSV and recomputes each figure its own way.
- Each check names a title substring and the exact string the page must print; the printed value is read back from the DOM.
- A failing check prints `MISS` and is stored as `false`, shown on the Method screen as "differs".
