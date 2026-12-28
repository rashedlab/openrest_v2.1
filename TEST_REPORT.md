# OpenRest Japan v2.1 — verification

Date: 2026-12-28 (JST). This covers software and data consistency. It is not a field check of any location.

| Check | Result |
|---|---|
| Dataset unit tests | 23/23 passed |
| Ontology unit tests | 12/12 passed |
| AI unit tests | 13/13 passed, model output mocked |
| Integration scenario | Passed, synthetic record in a temporary folder |
| Strict release build (`release.py build` with pySHACL) | Passed, synthetic record in a temporary folder |
| `release.py verify` | Passed: Dataset and RDF agree; 459 candidates consistent |
| Asset, link, schema and JavaScript syntax checks | Passed |
| Browser test, Chromium at 390 px over local HTTP | 7 pages in both languages; Map reported-places view; survey filters; Collector capture → reload → ZIP → private review |

## Not tested
- Real iPhone or Android camera, GPS, offline mode and home-screen install.
- Live GitHub Pages, map tiles, Supabase, live Overpass import and real Ollama/Qwen inference.
- Whether any candidate still exists or is usable. The Aizuwakamatsu source was last updated in January 2020.

## Run again

```sh
pip install -r openrest-ontology/requirements.txt beautifulsoup4 playwright && playwright install chromium
(cd openrest-dataset && python3 -m unittest discover -s tests -q)
(cd openrest-ontology && python3 -m unittest discover -s tests -q)
(cd openrest-ai && python3 -m unittest discover -s tests -q)
python3 tests/check_assets.py
python3 tests/integration.py
python3 tools/release.py verify
python3 tests/browser_test.py
```
