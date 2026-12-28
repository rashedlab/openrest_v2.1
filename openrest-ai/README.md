# OpenRest AI v2.1

> **Integrated v2.1 release:** Use the master README for installation, migration, survey seeds and the synchronized Dataset/RDF publication workflow. All sibling applications must be deployed together. Preserve your prior data, Collector configuration and existing iPhone URL. The approved-data schema and ontology vocabulary remain unchanged.
Private, local vision-language extraction for OpenRest Japan / Rashed Lab. Public GitHub Pages documentation is `index.html`; the actual AI program runs on a trusted Mac or Linux GPU workstation, not on GitHub Pages or iPhone. Python 3.9+, standard library only. Local Ollama and a vision model are required for inference. No API key. No cloud upload by this program. Configure Ollama in local-only mode (disable cloud features, keep server on loopback, avoid remote model aliases); do not expose its port. Check model license before distribution. Model weights are not bundled.

## 1. Prepare a private Collector batch
Use the existing Dataset software, with actual Collector ZIP(s):
```sh
cd /path/to/openrest-dataset
python3 tools/dataset.py prepare --existing data/openrest.json --out ../private-review-01 ~/Downloads/survey1.zip
```
If this is an incremental release, use `--existing data/openrest.json`. All survey ZIPs and review folders must stay outside public repositories. Review or redact identifying imagery as needed before inference; obtain appropriate permission to process photographs. AI receives only image bytes, not coordinates, notes, names or consent information. Reports are private, not anonymized.

## 2. Install local inference
Install Ollama from https://ollama.com/download. Start the app or `ollama serve` if it is not already running. On the same machine:
```sh
ollama pull qwen3-vl:8b
cd /path/to/openrest-ai
python3 tools/openrest_ai.py check
```
On Linux use a GPU-enabled local Ollama installation. Default is Qwen3-VL 8B, chosen as a practical starting point rather than a validated best model; smaller local model tags may work, e.g. `qwen3-vl:4b`, if available. Use `--model qwen3-vl:4b` for both check and analyze. RAM/VRAM and speed depend on quantization, image size and context; no hardware performance has been measured. Local `/api/tags` and `/api/chat` are used, with JSON schema and base64 JPEG bytes. No proxies or redirects. Downloading weights needs internet; after installing use local-only Ollama settings. 

## 3. Generate suggestions
```sh
python3 tools/openrest_ai.py analyze --review ../private-review-01 --out ../private-ai-01
```
Choose a new output folder every run. Each photo is independently processed; incomplete/invalid responses are recorded as failed views. Only clear reported visual evidence is retained. Conflicting clear observations abstain. Output: `suggestions.json`, `summary.json`, `review.html`, private photo copies. The manifest binds the source record bytes and image hashes to the report and records model tag/digest and prompt hash. Evidence ratings are model self-reports, NOT calibrated probabilities. No field is automatically changed. If a run fails partway, retain the old folder for diagnosis and rerun in a new folder. 

## 4. Human correction (optional)
Open `../private-ai-01/review.html` locally (Mac: `open ../private-ai-01/review.html`). Compare every suggestion and original entry with photos and field evidence. Change values only when justified, and check Confirm change per field. Selecting a new value clears confirmation. Download `corrections.json`. Original entries remain unchanged for unchecked fields. A numeric estimate is not a measurement. Facility type cannot be unknown in the Collector; keep the original or select a verified valid type. Never use AI to certify accessibility.
```sh
python3 tools/openrest_ai.py apply --review ../private-review-01 --ai ../private-ai-01 --decisions ~/Downloads/corrections.json --out ../private-corrected-01.zip
```
This outputs a new Collector-compatible ZIP plus `.audit.json`, both private. Source ZIP and review untouched; all records pending. Do not combine original and corrected ZIPs in the same Dataset batch because they share observation IDs. Do not reuse prior approval decisions; review again. Corrections JSON is tied to source hashes, not an authentication/signature mechanism; only authorized staff should access this workflow.

## 5. Publish through Dataset and Ontology as usual
```sh
cd ../openrest-dataset
python3 tools/dataset.py prepare --existing data/openrest.json --out ../private-final-review-01 ../private-corrected-01.zip
# always include the current public snapshot with --existing
# open review.html, perform all five verification checks, download and replace review.csv
python3 tools/dataset.py publish --review ../private-final-review-01 --out ../openrest-release-01
python3 tools/dataset.py verify ../openrest-release-01
```
For production, use the master tools/release.py build with the final approved review instead of an independent publish. Copy only approved Dataset and Ontology release files to their repositories; Map reads the canonical Dataset directly. No changes to public schemas, IDs or ontology namespace are needed. This workflow does not publish AI provenance per field; keep the private audit, model digest, suggestions and evaluation reports for reproducibility, and publish aggregate nonpersonal methodological information only after review.

## 6. Validate model performance
Independently label a held-out set of images before seeing AI results. Record `id,field,value` in a private CSV (one row per independently known field). Use the same schema; omit uncertain labels or mark unknown. For capacity use independent field estimate and consider recording absolute error in a separate analysis. Run:
```sh
python3 tools/evaluate.py ../private-ai-01/suggestions.json ../private-ground-truth.csv --out ../private-evaluation.json
```
Report coverage, selective exact-match accuracy, overall correct fraction, conflicts and denominators separately per field. Compare manual time vs AI-assisted review time; split by facility not photograph. See docs/protocol.md. No real model accuracy is supplied.

## 7. Deploy only public documentation
Create repository `openrest-ai` and upload this clean package only. Enable GitHub Pages main / root. The expected URL is https://rashedlab.github.io/openrest-ai/ (not yet deployed). The landing page includes bilingual documentation and links to the other components. Never upload private AI folders, raw photos, Collector ZIPs, correction decisions or individual predictions. `.gitignore` is a convenience, not a privacy guarantee. Code license MIT; third-party model weights are subject to their own terms.

## 8. Tests
`python3 -m unittest discover -s tests -v`. Tests use mocked inference and synthetic fixtures; Ollama/model inference and physical-device integration must be checked separately. JPEG test fixtures are intentionally minimal byte markers, not real images. Public landing page is static; it does not run AI itself.
