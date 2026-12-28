# OpenRest Japan — methodology / 調査方法

## Scope
Independent field observations of fixed resting facilities accessible without a purchase or fee. One facility is one bench or a clearly defined group of contiguous seats of the same type. Record separate nearby benches individually when their attributes differ. Collect only from places where photography and surveying are permitted. Kobe is the intended pilot; geographic coverage is not yet established. The initial release contains no real records.

## Survey and validation
1. Photograph the unoccupied facility and approach; avoid faces, license plates, private property and other identifying details. Take one to three photos; these stay private. Capture GPS at a safe nearby position, check the actual facility location and measure seat height only when safe. Capacity is an estimate. Record yes/no/unknown; never infer unobserved features.
2. Verify that members of the public can rest without payment, purchase or membership. Limited opening times may apply; the current public schema does not publish unreviewed opening-hours text.
3. Transfer Collector ZIPs privately. The coordinator verifies consent (CC BY 4.0 for approved non-personal observations), photo privacy, coordinates, free access, attributes and duplicates. If corrections are necessary, recollect or document corrections in private records before approval. Do not publish raw files.
4. Compare candidates within 15 m, including the preceding release. This is a heuristic, not a duplicate classification. Assign the existing facility ID for a resurvey; only one latest accepted observation per facility is published. A date-order check prevents older dates replacing newer records. Same-day updates require manual comparison. Distinct nearby seats may remain separate. The tool rejects moves exceeding 50 m when updating an existing ID; resolve substantial location corrections separately through a reviewed full release.
5. Publish only approved non-personal fields. An observation date from a Collector timestamp is converted to Japan Standard Time. Legacy Map records retain their original date. Coordinates are WGS84; GeoJSON coordinate order is longitude, latitude. No exact capture time, contributor identity, private notes, photographs, unreviewed names or opening hours are released.
6. Generate a quality report, release version and SHA-256 checksums. Retain private review evidence and prior public releases securely. Remove or correct outdated/inaccurate facilities by rebuilding from an explicitly reviewed canonical release (do not treat absence in a new survey as removal). The public GitHub history may retain prior releases, so screen private information before committing.

## Limits
Completeness is the fraction of published records with known field values, not coverage of the city. A nearby-pair count is a quality indicator, not a count of actual duplicates. GPS accuracy is device-reported and not guaranteed positional error. Step-free approach and wheelchair space are observations, not certifications. There is no real-time occupancy, guarantee of access, or validated Restability Index. No AI-inferred attributes are published by this release process without human verification. Future extensions may include surveyed street coverage, measurement provenance by attribute, RDF and independent data sources; these are not implemented here.

## License and citation
Approved independent field observations: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/. Attribute OpenRest Japan / Rashed Lab, include release version and URL, and indicate changes. Third-party datasets and images are not included or relicensed. The map basemap has separate attribution. Contact the project coordinator through the lab website for corrections. No real survey data is bundled in the initial package.

日本語概要：現地調査で撮影・測定した休憩設備の情報を、同意、位置、属性、重複、プライバシーの確認後に公開します。写真、個人情報、非公開メモは公開しません。不明は「なし」を意味しません。施設IDは再調査時も維持し、最新の承認済み記録を公開します。利用可能性やバリアフリーを保証するものではありません。
