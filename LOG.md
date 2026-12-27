# LOG — how project 63 was built

## 2026-12-27 · 13:43 · the source
- Catalogue row 63 is *OpenStreetMap Data Download Guide*: `https://wiki.openstreetmap.org/wiki/Downloading_data`, licence ODbL for the data it links to.
- The page is a guide, not a dataset: 8 sections, 18 outbound links over 14 domains, 75 KB of HTML. Its machine-readable route is the Geofabrik index.
- Downloaded the index (`index-v1-nogeom.json`, 554 features) and the wiki page unmodified; sha256 of both recorded in `fetch.sh` and on the Sources screen.

## 13:44 · measuring the extracts
- One HEAD request per extract PBF, 16 threads: 554 of 554 answered 200 in 38 seconds. Recorded Content-Length and Last-Modified into `raw/geofabrik-head.csv`. No file was downloaded.
- Derived the root continent and depth of every region from the parent chain; the index itself carries no size or date, so these measurements are the only quantitative content in the project.

## 13:45 · computations
- `build/stats.py` writes `stats.json`: size distribution and Gini, per-continent totals and medians, depth and children counts, freshness (median, p90, per-continent medians, oldest and newest), ISO coverage, format coverage and which extracts lack which format, size bands, leaf and parent byte totals, plus the guide page's own structure.

## 13:46 · the analyses
- 100 numbered analyses in eight sections, generated from `stats.json` through the shared analysis families.
- Fixed after review: the "leaves hold X% of bytes" record was computing non-root regions rather than childless ones (65.7% vs the correct 57.1%); it now uses the childless set. A verification check caught this, which is what the check is for.

## 13:47 · verification
- `verify/recompute.py` reloads the index and the measurement file with its own code, recomputes 18 figures its own way and reads them back from the rendered page: **18/18 match**.

## 13:48 · packaging
- 14 screenshots (7 screens × 2 languages), source.zip with the index, the measurements, the guide page, scripts and fetch.sh, then upload to the Open Data Drive folder.

## Decisions worth keeping
- **The guide page is not dressed up as data.** Every number comes from the index or the HEAD measurements; the page contributes only its own structure (sections, links, domains).
- **Presence of a format is not assumed.** GeoPackage, shapefile and MBTiles are counted per extract, and the missing set is named.
- **Parent and child extracts are never added as if disjoint.** The planning section says which level to download.
