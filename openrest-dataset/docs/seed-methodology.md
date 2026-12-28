# OpenRest survey-target data (separate from verified data)

Compiled 2026-12-28. This is a survey queue of real documented sites, not an approved resting facility dataset. No Google imagery or derived geographic data are used. Candidate existence/current access/seat capacity/condition have not been independently verified. No photographs or source prose are reproduced. Only factual place names and location descriptions are recorded. Unknown coordinates remain null; map displays only positions with sources. A building/landmark point is not a seat point, and should not be used to establish accessibility or navigation to a precise seat. Record actual GPS and measurements independently, rather than copying any candidate coordinates or attributes.

| IDs | Evidence of potential seating | Source |
|---|---|---|
| KOBE-P01–P06 | Six parklets listed by the city (page updated 2025-02-21) | https://www.city.kobe.lg.jp/a83166/kobeparklet.html |
| KOBE-W01–W03 | Three KOBE WOOD installations (announced 2026-09-03), one may require visitor registration | https://www.city.kobe.lg.jp/a36279/926306357387.html |
| KOBE-M01 | East exit plaza seating | https://www.city.kobe.lg.jp/a55197/kobe_vision_jrmotomachiekimae.html |
| OSM-1911042192 | Mapped bench / memorial in Nagata, not confirmed usable seating | https://mapcarta.com/ja/N1911042192 (OSM node reference https://www.openstreetmap.org/node/1911042192; direct node unavailable during compilation) |

Landmark coordinates: museum Q3330666, Hankyu Q11270319 and City Hall Q3198121 on Wikidata (CC0). Municipality data is not copied from Google Maps linked by the parklet page. For museum coordinates cross-check https://world-art-galleries.com/en/galeries/kobe-city-museum/ and https://www.wikidata.org/wiki/Q3330666. Original city pages have their own terms; this dataset records factual survey leads, and does not redistribute original media or text. OSM candidates are separate under https://opendatacommons.org/licenses/odbl/1-0/ — © OpenStreetMap contributors https://www.openstreetmap.org/copyright. A refresh with `tools/import_osm.py` replaces this layer. Do not include these candidates in `openrest.json` (CC BY). Do not claim OSM-derived points as independently measured. Only independently surveyed and approved observations enter public verified data and RDF. The source target ID remains in private records.

Street View restrictions: https://developers.google.com/maps/documentation/streetview/policies and https://about.google/brand-resource-center/products-and-services/geo-guidelines/ . Mapillary policy reference: https://help.mapillary.com/hc/en-us/articles/115001777705-OpenStreetMap-compatibility . A future optional Mapillary workflow needs a separate license review; no Mapillary scraping or inference is included.

## Aizuwakamatsu layer (`municipal-candidates.*`)

| Source | Imported | Licence stated by source | Dataset last updated |
|---|---|---|---|
| [会津若松市内公園内ベンチ設置状況](https://data.data4citizen.jp/dataset/10060049) | 423 of 423 | CC BY (no version stated) | 2020-01-06 |
| [会津若松市内公園内休憩所など設置状況](https://data.data4citizen.jp/dataset/10060042) | 25 of 25 | CC BY (no version stated) | 2020-01-06 |

Author: tm3594, published on DATA for CITIZEN (Aizuwakamatsu City). The author visited city parks and recorded positions and photographs. OpenRest has not visited these sites.

- IDs are `AIZU-B` or `AIZU-S` plus the row number in the source file.
- `source_attributes` holds what the source reported: backrest (有り → yes, 無し → no) and material (木製 → wood, 金属製 → metal, コンクリート → stone, プラスチック → plastic). An unknown source value stops the import.
- The source has no fields for armrests, roof, free access, step-free approach, capacity or condition, so none are claimed. Rest areas do not imply a confirmed roof.
- Phone, operator and photo-link columns were left out.
- Three parks (中央児童公園, 愛宕山公園, 千石東の杜公園) have no park category because it was not visible when the rows were read. 不明 (material) → unknown.
- The rows were read through a web reader because the build environment could not download the file directly. Each bench was checked to lie near the other records of its named park. Re-importing the official CSV replaces them.

After hand-editing any candidate JSON, run `tools/candidates.py rebuild <file>` and then `tools/candidates.py verify`.
