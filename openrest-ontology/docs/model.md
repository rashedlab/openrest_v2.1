# Semantic model / 意味モデル

Two domain classes: `RestingFacility` is the stable identity; `SurveyObservation` is the latest approved dated assertion set. A survey is a multi-attribute record, not modeled as one SOSA observation of one property. `geo:Geometry` contains a WGS84/CRS84 point. The latest facility geometry is also attached to the observation; past positions are not silently overwritten within archived graphs. `dcat:Dataset` represents the source-versioned RDF snapshot and `dcat:Distribution` its serializations.

`or:latestObservation` connects facility to observation; `or:observedFacility` connects back. `or:inRelease` connects the observation to the dataset. `prov:wasDerivedFrom` references the public JSON source URL, and the release version identifies the source snapshot. Stable IDs are used for facilities; distinct IDs identify new observations. All current attributes belong to the observation, including type and condition. The current dataset has only the latest accepted observation per facility. Retain older releases for longitudinal studies.

Controlled values are SKOS concepts with Japanese and English preferred labels and source codes. `Presence-yes`, `Presence-no`, `Presence-unknown` are distinct. Unknown numeric values produce no triple. `seatingCapacity` is persons; `seatHeightCentimetres` is cm; `gpsAccuracyMetres` is m. No inferred measurements or real-time occupancy.

Geometry: WKT `POINT(longitude latitude)` explicitly identifies OGC CRS84, which uses longitude first; WGS84 lat/long decimal values are provided for simple queries. No geospatial reasoner or routing is bundled. SHACL checks cardinality, datatypes, enumerations and bounds; converter additionally validates ID uniqueness, source count, schema and round-trip equality. WKT is generated from validated coordinates; independent SHACL validation does not itself check equality of WKT and coordinate literals.

Reused vocabularies: [GeoSPARQL](https://www.ogc.org/standard/geosparql/), [WGS84](https://www.w3.org/2003/01/geo/), [SKOS](https://www.w3.org/TR/skos-reference/), [PROV-O](https://www.w3.org/TR/prov-o/), [DCAT 3](https://www.w3.org/TR/vocab-dcat-3/), [Dublin Core](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/), [schema.org Place](https://schema.org/Place), [SHACL](https://www.w3.org/TR/shacl/). External OpenStreetMap tag documentation is linked through `rdfs:seeAlso`, not `owl:sameAs`; no verified external instance-level matches are present. Future work: attach checked municipal or OSM entity links separately with provenance and licensing review.

## Conceptual example (fictional, not a real facility)

```turtle
@prefix or: <https://rashedlab.github.io/openrest-ontology/ontology.ttl#> .
@prefix ex: <https://example.org/openrest/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
ex:example-facility a or:RestingFacility ;
    or:latestObservation ex:example-survey .
ex:example-survey a or:SurveyObservation ;
    or:observedFacility ex:example-facility ;
    or:facilityType or:FacilityType-bench ;
    or:backrest or:Presence-yes ;
    or:armrests or:Presence-unknown ;
    or:seatingCapacity 3 ;
    or:observedDate "2026-12-27"^^xsd:date .
```
This fragment illustrates structure only; a full record also requires geometry, source, license and other required fields. It is not a publishable instance.
