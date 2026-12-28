# OpenRest Ontology v1.0.0 / 休憩施設オントロジー

> **Integrated v2.1 release:** Use the master README for installation, migration, survey seeds and the synchronized Dataset/RDF publication workflow. All sibling applications must be deployed together. Preserve your prior data, Collector configuration and existing iPhone URL. The approved-data schema and ontology vocabulary remain unchanged.

A bilingual RDF/OWL vocabulary and reproducible conversion pipeline for the independently collected, human-approved OpenRest Dataset v1.1. The initial graph has **zero real facilities**. Test fixtures are fictional and exist only in tests, not the public release.

## Deploy on GitHub Pages

1. Create the `openrest-ontology` repository under `rashedlab` and upload the contents of this folder (not the outer folder).
2. Enable Settings → Pages → Deploy from a branch → `main` → `/ (root)`.
3. Open https://rashedlab.github.io/openrest-ontology/ after deployment. This URL is proposed and not checked live.
4. **Keep this repository name and account:** vocabulary namespace `https://rashedlab.github.io/openrest-ontology/ontology.ttl#` and instance namespace `https://rashedlab.github.io/openrest-ontology/data/openrest.ttl#` are fixed throughout the package. If deploying elsewhere, revise all namespace constants, query files, portal and regenerate before publishing; avoid changing published URIs later.

## Generate RDF after every approved Dataset release

On macOS/Linux, in this folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python tools/build.py ../openrest-dataset/data/openrest.json --out data --shacl
python -m unittest discover -s tests -v
python tools/query.py queries/03-step-free-backrest.rq
```

Use the actual path of the verified public JSON release (not the private survey ZIPs). The converter validates the source schema, requires approved free-access field surveys, rejects unexpected fields/duplicate IDs and verifies isomorphic Turtle, JSON-LD and RDF/XML round trips. `--shacl` additionally runs pySHACL and fails on validation errors. Without that switch it uses a limited local checker for this project's constraint subset; it is **not** a generic SHACL validator. The bundled release passed `--shacl`; keep using it before publishing real data. Upload the four updated `data/` files to GitHub; no Map or Collector changes are needed. Archive each dated release privately or in versioned Git history; the public graph is the latest snapshot, not a complete observation history. Never include private photos, review files, names, or notes.

## Files

- `ontology.ttl`, `ontology.rdf`: same bilingual OWL vocabulary in two formats.
- `shapes.ttl`: SHACL Core constraints.
- `docs/source-schema.json`: unchanged public Dataset schema v1.1.
- `docs/model.md`: semantic model, constraints, mappings and limitations.
- `docs/terms.csv`: bilingual field mapping.
- `data/openrest.ttl`, `data/openrest.jsonld`, `data/openrest.rdf`: same public instance graph; load together with **one** ontology serialization for labels.
- `data/manifest.json`: source release, counts, validation method and SHA-256 checksums.
- `queries/`: eight executable SPARQL SELECT examples. Run with `tools/query.py`; no live public SPARQL endpoint is provided by GitHub Pages.
- `tools/model.py`, `tools/build.py`, `tools/query.py`: generation and query software.
- `tests/test_model.py`: twelve automated tests, with synthetic records only.

## Licenses and scope

Vocabulary and independently collected approved public observations: CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/), attribution OpenRest Japan / Rashed Lab. Source code: MIT (see LICENSE-CODE). No OSM imagery or database records have been imported; external links point to tag documentation and are not asserted entity equivalences. Do not claim that a facility is accessible merely because a step-free approach was observed. Capacity is not real-time availability, and absence from the dataset does not establish absence on the ground. The source release version is recorded but the source URL points to the current snapshot; preserve old releases in Git or a separate archive for reproducibility. The initial release contains no surveyed points.
