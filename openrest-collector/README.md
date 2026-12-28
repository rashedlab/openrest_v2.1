# OpenRest Collector v2.1

> **Integrated v2.1 release:** Use the master README for installation, migration, survey seeds and the synchronized Dataset/RDF publication workflow. All sibling applications must be deployed together. Preserve your prior data, Collector configuration and existing iPhone URL. The approved-data schema and ontology vocabulary remain unchanged.

Bilingual, mobile-first, offline-capable field data collector for public seating, designed for the OpenRest Japan pilot. No libraries, build tools or AI/API subscriptions are needed for local collection. The app records observations, not certified accessibility assessments. All submissions are pending moderation.

## Start immediately (no database)

1. Copy this directory to an existing GitHub Pages repository as `openrest-collector/` (all files must retain their relative locations). Alternatively host as the root of any HTTPS static site. Do not put collected ZIP files or private images in a public repository. The `backend/` SQL scripts contain no secrets, but can be omitted from the hosted folder.
2. For Rashed Lab's existing site the expected URL, **after you deploy**, is `https://rashedlab.github.io/openrest-collector/`. It does not exist merely because this package was created.
3. Open the URL on a phone; grant location access when prompted. On iPhone use Safari Share → Add to Home Screen. Android Chrome: menu → Install app / Add to Home screen (wording varies). Open online once to cache the app; then it works offline in supported browsers. GPS can work offline, but acquisition may be slower.
4. Photograph a resting spot (1–3 photos), capture GPS or enter coordinates manually, record attributes and consent, then save. Saved records persist in IndexedDB on the same browser/origin. Unsubmitted form fields are not autosaved. The device owner must keep the app open until saving finishes.
5. Saved records → Export ZIP. The export includes JSON, CSV, GeoJSON and compressed JPEG photos. Send the ZIP privately to the project coordinator. Export regularly: browser storage can be cleared or evicted, and installed apps may have separate storage from Safari. Photos and notes remain private; only approved non-personal observations are released. Local copies are not encrypted by the app. Don't share devices/accounts for collection.

Local desktop testing: from this directory run `python3 -m http.server 8000`, then open `http://localhost:8000/`. Opening index.html directly as a file may disable camera/GPS/storage/PWA features. HTTPS is required on actual phones. LAN HTTP URLs are not sufficient for device GPS/PWA.

## Optional shared collection (Supabase, team-only pilot)

Use a new dedicated Supabase project (https://supabase.com/dashboard). No project is provisioned in this package. Pricing/quotas depend on the chosen plan.

1. In SQL Editor, run `backend/setup.sql` **once** in the new project. It creates a private image bucket, observations table, row-level access policies and limited column insert privileges. Do not apply it blindly to an existing production database.
2. Disable public self-signups in Authentication settings. Create a confirmed email/password account per student using Authentication → Users. Do not distribute the same credentials. Use strong temporary passwords and handle changes/resets through your administrator. Pilot use only; no public anonymous submissions.
3. Copy project URL and public publishable key (or legacy anon key) into `config.js`. Never use a secret/service-role key in any web file or git repository. Redeploy. If the app was already open, reload online.
4. On phone, open Sync & help, sign in, then Saved records → Submit or Sync pending. The app uploads photos privately and inserts the observation. Retry if interrupted; stable IDs and photo paths prevent duplicate rows on repeat for the same account. A server confirmation is required before marking local record submitted. If an access token expires, sign in again. Sessions are held in memory, not saved; sign in after reload. Partial failed uploads can leave orphan photos: admin should clean them up only after checking the corresponding record/retry status.
5. Admin: inspect `openrest_observations` in Table Editor and photos in private Storage (`openrest-photos`). Check identity-free content, consent, coordinate plausibility, attribute validity, duplicates, free access and date. Edit corrected values with documented review procedure; set `review_status` to `approved` or `rejected` and `reviewed_at` when done. Run `backend/approved_export.sql` and export results to CSV. That query excludes collector IDs, contact info, free-text notes, raw images and photo paths. Do a final manual review before public release; no automatic publication is implemented. You can remove local copies after confirming receipt and backup; this does not delete server copies. Admin handles correction/deletion requests privately.
6. Security smoke test before collecting: create two accounts; verify each can only see its own rows and objects; verify signed-out requests cannot read or write; verify clients cannot set approval status or upload to another user's folder. This backend is a pilot scaffold and requires live verification in your project. Before public crowdsourcing, add robust server-side validation, abuse prevention/rate limits, retention and consent policies, and audit logging. Do not enable anonymous access.

## Data quality and licensing

- `yes`, `no`, `unknown` are distinct. Unknown is the default; don't infer absence. Capacity is estimated, seat height is measured. Step-free approach is observational, not an accessibility certification.
- Location source is device GPS or manual, with accuracy (meters) and fix time only for device GPS. WGS84 decimal degrees. GeoJSON uses longitude, latitude order. Coordinates refer to the seat, not a contributor's home. Timestamp is UTC ISO 8601.
- Observation IDs are UUIDs; repeated visits can generate distinct observations. Coordinator reconciles duplicate facilities across contributors; do not use the raw observation UUID as a permanent physical facility ID without deduplication.
- Images are re-encoded JPEG, longest edge 1600px, EXIF stripped by canvas; visual identifiers are not automatically blurred. HEIC compatibility depends on device browser; use JPEG if needed. Do not publish raw ZIP files. Photos are private by default. Contributor consent covers reviewed non-personal observations under CC BY 4.0; separate approval/rights review required for image publication.
- CSV values that may be interpreted as spreadsheet formulas are prefixed with an apostrophe; JSON is the canonical local exchange format. Local ZIP limited to 150 MiB of photos; export frequently. Source is field_survey, schema version 1.0, verification_status pending. No AI analysis, public map, RDF publication or automated de-duplication in this collector release. These are separate downstream modules.

## Files

`index.html`, `style.css`, `app.js`, `config.js`: collector. `sw.js`, manifest and icons: PWA. `docs/field-guide.html`: bilingual survey instructions. `backend/setup.sql`, `backend/approved_export.sql`: optional private team backend / reviewed export. `docs/data-dictionary.csv`: schema reference.

## Implementation references

- https://developer.mozilla.org/en-US/docs/Web/API/Geolocation
- https://supabase.com/docs/guides/storage/security/access-control
- https://supabase.com/docs/guides/storage/uploads/standard-uploads
- https://supabase.com/docs/guides/getting-started/api-keys

### Survey targets
Open the linked Dataset survey queue and tap Start field survey. The selected target ID is retained only as private provenance. Candidate coordinates are not copied; acquire actual GPS and verify each seat independently.
