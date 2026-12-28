# Pilot verification status

Passed in the development environment: JavaScript syntax checks, HTML element ID wiring, manifest asset checks, synthetic ZIP archive CRC/binary/JSON checks and CSV formula-prefix test.

v2.1: `tests/browser_test.py` ran the capture, GPS, save, reload and ZIP export workflow in desktop Chromium with simulated GPS and a generated image. The app has not been tested on a physical iPhone/Android device or with a live Supabase project. Before assigning students, follow the smoke test below.

1. Deploy all files to HTTPS. Open on iPhone Safari and Android Chrome. Switch languages; check layouts and all labels.
2. Capture one photograph of an empty bench, allow GPS, verify coordinates on map, choose facility details, consent and save. Verify no records appear if validation fails. Test GPS denial and manual coordinates.
3. Reload the page, open Saved records, verify the saved record. Export ZIP, check CSV, JSON, GeoJSON (longitude then latitude) and photos. Check GPS accuracy, unknown values and local status.
4. After one online load, turn on airplane mode, reopen and save another record. Export before clearing data. Reconnect.
5. Configure Supabase if desired. Test two separate accounts and signed-out requests; submit, retry, verify only one row per observation; confirm other users cannot read or change rows or photos. Review and approve via admin, run approved export, inspect for private fields and verify no public photos. Test account expiration and connectivity loss. Do not open public signups until the system is hardened.
