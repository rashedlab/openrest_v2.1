# OpenRest Dataset v2.1

> **Integrated v2.1 release:** Use the master README for installation, migration, survey seeds and the synchronized Dataset/RDF publication workflow. All sibling applications must be deployed together. Preserve your prior data, Collector configuration and existing iPhone URL. The approved-data schema and ontology vocabulary remain unchanged.

Public dataset catalog and private release-management toolkit, compatible with OpenRest Collector schema 1.0 and OpenRest Map v2.1. Python 3.9+; standard library only. The public catalog is a static bilingual site. Initial release: **0 verified facilities**. No sample or fictional points are published.

## 1. Deploy public catalog
Create a public GitHub repository `openrest-dataset`. Upload the contents of this folder (not an enclosing directory). Enable Settings → Pages → Deploy from a branch → main → /(root). Expected URL if owner is `rashedlab`: `https://rashedlab.github.io/openrest-dataset/`. The actual URL is shown by GitHub. The catalog links to sibling `openrest-map` and `openrest-collector` repositories. Change the links in `index.html` if needed. For local preview run `python3 -m http.server 8000` then visit `http://localhost:8000/`.

Never upload private review folders, Collector ZIPs, raw observations, photos, credentials or private review CSVs. Keep private work outside the GitHub checkout.

## 2. Import survey ZIPs and prepare review
Ask each collector to export their survey ZIP and send it privately. On your Mac, open Terminal and `cd` to the local extracted `openrest-dataset` folder. Replace paths with actual files.

```sh
python3 tools/dataset.py prepare --existing data/openrest.json --out ../openrest-private-review-01 ~/Downloads/survey1.zip ~/Downloads/survey2.zip
```

Open `../openrest-private-review-01/review.html` in your browser (on macOS: `open ../openrest-private-review-01/review.html`). The review folder must be new. Photos are private. For each record:
- Inspect photographs, location, consent, public access and attributes; compare nearby records. The 15 m distance is a candidate flag only. Do not approve unverified records.
- Select `approved`, `pending` or `rejected`; tick all five checks only after actually verifying them. Set `facility_id` to the original observation ID for a new facility. For an update to an existing facility use that existing public ID. For repeat observations of a new facility in the same batch, approve only one of them and reject/hold the others.
- Click **Download review.csv**, then replace the generated `review.csv` in the private folder with the downloaded one (rename as necessary). You can resume using the saved CSV. Alternatively edit that CSV directly as plain text; avoid opening untrusted text as spreadsheet formulas. Decisions are not autosaved.

## 3. Create a release outside the public repo first
```sh
python3 tools/dataset.py publish --review ../openrest-private-review-01 --out ../openrest-release-01
python3 tools/dataset.py verify ../openrest-release-01
```
Check the generated JSON, quality report and record count. The program requires the five confirmations, recognized Collector consent, valid coordinates, enum fields and private evidence photo files. It only publishes approved independently collected observations. It is not a substitute for human review. The release folder contains exactly five public files: `openrest.json`, `openrest.csv`, `openrest.geojson`, `quality.json`, `release.json`.

Copy all five verified release files into this repository's `data/` folder and commit them together. OpenRest Map v2.1 reads these canonical files directly. Do not copy a second snapshot into Map. Use the root integration guide and `tools/release.py` to stage matching Dataset and Ontology outputs.

## 4. Add a second batch / resurvey
Always use the latest canonical public release when preparing a batch:
```sh
python3 tools/dataset.py prepare --existing data/openrest.json --out ../openrest-private-review-02 ~/Downloads/survey3.zip
# Review and save review.csv as above.
python3 tools/dataset.py publish --review ../openrest-private-review-02 --out ../openrest-release-02
python3 tools/dataset.py verify ../openrest-release-02
```
The prior public snapshot is retained in the private review directory. Use `--existing data/openrest.json` on publish if you want to confirm that the latest release still matches the reviewed snapshot. Unchanged prior facilities are preserved. A facility can be updated only by explicitly assigning its stable ID; duplicates are never silently merged. If the prior release changes after review, create a fresh review batch. The toolkit rejects conflicting IDs, multiple current approved observations for one facility, older observation dates and relocations over 50 m. A prior facility cannot be deleted using incremental publish; a coordinator must prepare a reviewed corrected full snapshot. Back up every public release and private review separately.

## 5. Supabase alternative
For trusted administrator-reviewed CSV exported using Collector `backend/approved_export.sql`:
```sh
python3 tools/dataset.py approved-csv ../approved.csv --out ../openrest-release-db
python3 tools/dataset.py verify ../openrest-release-db
```
This is a full replacement snapshot, not incremental. It relies on prior administrator review, consent verification and duplicate consolidation; the SQL CSV cannot prove those steps. It uses original observation IDs as facility IDs, so do not mix with the incremental pipeline without reconciling identifiers first. No direct Supabase connection is configured.

## 6. Contents and testing
- `index.html` — bilingual public download catalog and completeness table.
- `data/openrest.*` — empty, valid initial release. `data/*-candidates.*` — 459 real but unverified survey targets.
- `docs/` — data dictionary, JSON Schema, methodology and citation guidance.
- `tools/` — local review and release toolkit, including candidate importers (`import_municipal.py`, `import_osm.py`) and `candidates.py verify`. `legacy_publish.py` is now a helper library, not a command.
- `sources/` — reduced copies of the CC BY source tables used for the Aizuwakamatsu candidates.
- `tests/` — synthetic records generated in temporary directories only, never part of published data.

Run `python3 -m unittest discover -s tests -v` from this folder. The public site requires HTTP/HTTPS to fetch JSON. Use the GitHub Pages URL on iPhone. No actual GitHub deployment, real survey processing, or live browser/device testing is included in this package.

## 7. Terms
Published independent observations are intended for CC BY 4.0 under the Collector consent agreement. Cite OpenRest Japan / Rashed Lab and the release version. Third-party data and raw images are not included. Source code is provided for project use; select a separate software license before publicly distributing it as open-source software. See `docs/methodology.md` for limitations. RDF/JSON-LD are produced by the Ontology component; analytics is future work. Use integrated tools/release.py for all production releases.
