# OpenRest Japan — integrated release v2.1

**Rashed Lab · Kobe pilot · 28 December 2026**

One bilingual public-facing project, five interoperable applications, a single verified data source and a separate survey-target catalog. This release upgrades the original apps in place; it deliberately preserves the Collector v1.0 record schema and IndexedDB database, Dataset v1.1 public schema, and the ontology's published URI namespace/version. The application suite is v2.1, not a breaking data schema change. See `CHANGELOG.md` for what changed since v2.0.

## 1. Start here — deployment and migration

**Do not delete or recreate your existing Collector repository, clear iPhone browser data, change its URL, or uninstall the installed web app before exporting its saved observations.** Ask each contributor to export and securely back up their ZIP files first. Keep copies of your current GitHub repositories and any existing approved Dataset release. This package ships an EMPTY verified snapshot, so **if you have already published genuine observations, keep your existing Dataset `data/openrest.json`, CSV, GeoJSON, quality report and release manifest, and regenerate the RDF from them; do not overwrite them with the empty files.** Keep your existing configured `openrest-collector/config.js` (only public Supabase publishable/anon keys; never service role or secret keys). The bundled configuration is local-only.

Upload the contents of each corresponding folder to the root of its own repository. The project is designed for these six sibling GitHub Pages paths under the same account (`rashedlab`):

| Repository | Expected Pages URL | Role |
|---|---|---|
| `openrest` (new) | https://rashedlab.github.io/openrest/ | Main public project portal |
| `openrest-collector` | https://rashedlab.github.io/openrest-collector/ | Field survey PWA |
| `openrest-map` | https://rashedlab.github.io/openrest-map/ | Verified seating map |
| `openrest-dataset` | https://rashedlab.github.io/openrest-dataset/ | Canonical public data and survey queue |
| `openrest-ontology` | https://rashedlab.github.io/openrest-ontology/ | Linked open data |
| `openrest-ai` | https://rashedlab.github.io/openrest-ai/ | AI documentation and local processing |

Use Settings → Pages → Deploy from a branch → `main` → `/ (root)` for each repository. The listed URLs are expected URLs, not confirmed deployments. Do not put the entire ZIP in one of the individual repos. Upload directory contents, preserving paths. If your actual repo names differ, revise every sibling URL and the RDF namespace/source BEFORE publishing; do not change an already published RDF namespace. Delete old Map `data/` and `tools/` from the Map repo; they are retired and can produce divergent snapshots. Keep `tools/release.py` and master tests locally, not in the public root. All pages share identical `openrest-ui.css`, `openrest-ui.js`, icon, navigation and saved language preference. The copies are intentional for offline Collector support and independent Pages deployments.

Deploy Dataset first (canonical snapshot and seed files), then Ontology, then Map, Collector, AI and the new portal. On iPhone reopen the existing HTTPS Collector URL; the v2 service worker supersedes its old shell cache without deleting IndexedDB. Close/reopen if old UI persists. Validate data export before any clearing of caches or storage. To preview all sites together on your computer, run from this extracted root:

```sh
python3 -m http.server 8000
# open http://localhost:8000/openrest/
```

The shared Map requires internet for Leaflet and tiles; a text list works if the library is unavailable. GPS requires a secure context (HTTPS or localhost). AI is a local tool, NOT a browser model or a public upload service. All raw records, evidence photos, AI outputs and administrator decisions must remain outside public checkouts.

## 2. Initial data and survey campaign

`openrest-dataset/data/seed-candidates.json` and `.csv`: ten **actual, documented survey targets** based on factual place names from Kobe City publications: six parklets, three KOBE WOOD installation sites and the JR Motomachi east exit plaza. Three records have independently sourced Wikidata landmark coordinates (CC0); the other seven have no coordinates. `seed-candidates.geojson` contains only the three sourced landmark points, not exact seat positions. No source prose/photos were reproduced; municipal reference facts are not asserted to be CC BY data. These files are survey leads, not a verified bench database.

`osm-candidates.json` and `.geojson`: one mapped memorial bench in Nagata ward, outside the central pilot, sourced from OSM node 1911042192 as reported by Mapcarta. The live node was not retrievable here. This separate candidate layer is attributed to OpenStreetMap contributors under ODbL. It is unverified. Do not merge it with the CC BY field-survey database. See `openrest-dataset/docs/seed-methodology.md` for sources, limitations and licensing. `municipal-candidates.json`, `.csv` and `.geojson`: **448 real park benches and rest areas in Aizuwakamatsu, Fukushima**, from a third-party field survey published as CC BY open data (tm3594 / DATA for CITIZEN). It holds the complete source tables: 423 benches and 25 rest areas. To refresh from a newer official CSV, run `python3 openrest-dataset/tools/import_municipal.py --benches ~/Downloads/0parkbenchtable.csv`.

In total there are **459 candidates, 452 with a sourced position (3 approximate landmarks, 448 surveyed points, 1 mapped point), and 0 independently verified facilities**. The Map shows the 449 point-level candidates only after a visitor chooses "View reported places (unverified)". No invented real-world location or field measurement was added. Fictional Map demo remains explicitly separate and never enters downloads.

Open `https://rashedlab.github.io/openrest-dataset/seed.html` after deployment (or its local equivalent). The survey queue lists source links, a separate candidate map and a Start field survey button for each target. Collector carries the selected target ID privately, but never copies its coordinates or accessibility attributes; GPS and field checks must be performed at the actual seat. Each physical seating unit gets a new observation. A parklet may contain multiple units. If a site has been removed or is restricted, report that privately to the coordinator, do not create a fictitious seat record. A candidate is not a navigation guarantee. Re-inspect independently; do not copy third-party coordinates, tags or images into the CC BY release.

Suggested field campaign: assign five students two central targets each. At each site, first check whether seating is currently present and freely usable; take own photos of the whole seat, side and approach (avoid people/plates), acquire GPS, record only observed values and optionally measure seat height. Observe additional seats along the connecting pedestrian paths. Export each day's ZIP privately. A coordinator consolidates target coverage and assigns repeat checks. The optional Nagata target can be used for a separate survey. Initial goal: 50–100 independently reviewed facilities, not an assumed count.

### Expand the seed catalog with OSM (optional)

From this master root:

```sh
python3 openrest-dataset/tools/import_osm.py --municipality "Kobe, Hyogo, Japan" --out openrest-dataset/data/osm-candidates.json
python3 openrest-dataset/tools/candidates.py verify
```

This performs a single small Overpass query for `amenity=bench` nodes in central Kobe, producing separate JSON/GeoJSON with ODbL attribution. It writes JSON, GeoJSON and CSV and replaces the optional OSM layer on successful completion (archive the supplied Nagata example if desired). Explicitly private/no/customer-access nodes are excluded; all remaining records still require verification. If the API is unavailable, the previous files remain intact on fetch/validation failure. Do not flood public Overpass endpoints. You may also import a downloaded Overpass response (`--input response.json`, and set `--bbox S W N E` to its actual bounds). Live Overpass was not accessible in the development environment; the bundled code is tested against synthetic responses. Actual counts depend on data coverage.

Google Street View imagery and derived geographic data were NOT extracted: Google prohibits using applications to extract information from Street View imagery and constructing location indexes under its applicable policies. For a public open dataset use your own photographs or a source whose terms explicitly permit your intended extraction and redistribution (e.g. evaluate Mapillary separately under its applicable ODbL/imagery conditions). Never assume public visibility equals open licensing.

## 3. One review and publication workflow

Data flow: Collector private ZIP → Dataset prepare → (optional AI analysis and confirmed corrections → new Dataset review) → administrator approval → integrated release → canonical Dataset + RDF → Map and portal consume the same Dataset. Do not use old Map `publish.py`. All commands below assume this master root and Python 3.9+ (modern Python 3.11+ recommended for current dependencies). Use a private directory OUTSIDE the extracted project and outside Git checkouts. Keep reviewed originals/audit logs separately. Always use the latest approved snapshot for `--existing`.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r openrest-ontology/requirements.txt

# Prepare private review, including the current prior approved snapshot
python openrest-dataset/tools/dataset.py prepare \
  --existing openrest-dataset/data/openrest.json \
  --out ../private-review-01 ~/Downloads/survey1.zip ~/Downloads/survey2.zip
```

Open the private `review.html` on Mac (`open ../private-review-01/review.html`). Verify consent, privacy, actual position, physical characteristics, free access and duplicates. Inspect possible duplicate pairs; assign the existing stable facility ID only after confirming identity. Approve only justified records and save the downloaded `review.csv` back to the review folder. Pending/rejected rows never publish. A candidate target ID is private provenance; it cannot be used as a public facility ID. Do not approve guesses based on source pages alone.

Optional AI before final approval: install Ollama locally and pull `qwen3-vl:8b`; keep server local. Use `openrest-ai/tools/openrest_ai.py` as documented. If you apply corrections, prepare a NEW Dataset review from the corrected ZIP with `--existing` and repeat the verification. Never reuse old decisions or combine original and corrected ZIPs in the same batch. AI only suggests six visually observable fields and never certifies access or changes GPS/physical measurements. Keep audit files private.

```sh
# Build synchronized public release. Independent pySHACL required by default.
python tools/release.py build --review ../private-review-01 \
  --existing openrest-dataset/data/openrest.json --out ../public-release-01

python tools/release.py verify \
  --dataset ../public-release-01/openrest-dataset/data \
  --ontology ../public-release-01/openrest-ontology/data
```

If you used corrected observations, substitute the final corrected review path. The integrated tool refuses to build from a review that did not include a prior public snapshot, preserves previous facilities, validates the output, and builds RDF before emitting a public-only bundle. It requires pySHACL by default; `--local-only` is for development, not the recommended public release. If a step fails no staged release is emitted. Copy only the five files in `../public-release-01/openrest-dataset/data/` and four in `../public-release-01/openrest-ontology/data/` to the matching repos. Do NOT replace entire `data/` directories: preserve seed files. The Map downloads and displays the canonical Dataset directly, so no Map files need updating. Portal counts update automatically. The ontology page flags any version mismatch with the canonical Dataset. After updating both repos, refresh and verify counts/versions. Archive the prior release; GitHub Pages deploys independently so there can be a temporary mismatch.

Optional Supabase remains available for private team submissions, but the integrated default is ZIP export + review. Live backend testing and a server-to-ZIP bridge are not part of this release. The older administrator SQL export/full-replacement option is not the recommended incremental pipeline. Never expose private photos, contact information, service role credentials or raw tables. Keep review work private.

## 4. Data licensing, limitations and reproducibility

- Approved independently generated data and ontology: CC BY 4.0, OpenRest Japan / Rashed Lab; cite the release. Municipal target place facts and source links are separate; no blanket license asserted for original municipal pages. Wikidata landmark coordinates: CC0; OSM data/seed layer: ODbL with attribution. Aizuwakamatsu layer: CC BY, credit tm3594 / DATA for CITIZEN. OSM tiles are separately attributed and subject to usage policy.
- No public photographs, personal notes, contributor IDs, raw capture timestamps or unverified locations are included in verified data. Unknown is not absent. No real-time availability, accessibility certification or complete geographic coverage claimed. Avoid false assurance for elderly or disabled users. Confirm local conditions.
- Stable public IDs and old snapshot support preserve identity across repeat surveys; current public RDF is the latest accepted snapshot rather than historical observation archive. Private audit/source records are retained separately.
- The existing AI and ontology software licenses remain unchanged. Other software files are supplied for your project; confirm software distribution licensing before wider reuse. See each module's README.

## 5. Validation and remaining deployment checks

Read `TEST_REPORT.md` for precisely what was exercised. Automated unit/integration tests, static link/schema checks and local Chromium tests are not a substitute for deployment testing. Live iPhone camera/GPS/IndexedDB/service worker, Supabase, external map tiles, Overpass and Ollama inference remain to be tested. Full pySHACL validation passed for the bundled release and is required by default for publication. No real observations or measured AI accuracy were provided. Run the smoke test in `TEST_REPORT.md` before recruiting the public.
