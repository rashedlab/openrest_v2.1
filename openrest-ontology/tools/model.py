from rdflib import Graph, Namespace, URIRef, Literal, RDF, RDFS, OWL, XSD, BNode
from rdflib.collection import Collection
BASE='https://rashedlab.github.io/openrest-ontology/'
OR=Namespace(BASE+'ontology.ttl#'); RES=Namespace(BASE+'data/openrest.ttl#')
GEO=Namespace('http://www.opengis.net/ont/geosparql#'); WGS=Namespace('http://www.w3.org/2003/01/geo/wgs84_pos#')
DCT=Namespace('http://purl.org/dc/terms/'); DCAT=Namespace('http://www.w3.org/ns/dcat#'); PROV=Namespace('http://www.w3.org/ns/prov#'); SKOS=Namespace('http://www.w3.org/2004/02/skos/core#'); SH=Namespace('http://www.w3.org/ns/shacl#'); SCHEMA=Namespace('https://schema.org/')
LICENSE=URIRef('https://creativecommons.org/licenses/by/4.0/')
SOURCE='https://rashedlab.github.io/openrest-dataset/data/openrest.json'
CLASSES={
 'RestingFacility':('Resting facility','休憩施設','A persistent identity for a publicly accessible resting facility.','一般利用可能な休憩施設の継続的な識別子。',GEO.Feature),
 'SurveyObservation':('Survey observation','現地観察記録','A dated, approved record of the observed facility attributes, not a live state.','観察日時点の承認済み施設属性。リアルタイム状態ではない。',PROV.Entity),
}
# field, property, EN, JA, kind, group or datatype, bounds, required
FIELDS=[
 ('facility_type','facilityType','Facility type','施設種別','concept','FacilityType',None,True),
 ('location_source','locationSource','Positioning method','位置取得方法','concept','LocationSource',None,True),
 ('gps_accuracy_m','gpsAccuracyMetres','Reported GPS accuracy (m)','GPS精度（m）','literal',XSD.decimal,(0,100000),False),
 ('capacity','seatingCapacity','Estimated seating capacity (persons)','推定着席人数（人）','literal',XSD.integer,(1,10000),False),
 ('seat_height_cm','seatHeightCentimetres','Measured seat height (cm)','実測座面高（cm）','literal',XSD.decimal,(0,300),False),
 ('backrest','backrest','Backrest','背もたれ','concept','Presence',None,True),
 ('armrests','armrests','Armrests','肘掛け','concept','Presence',None,True),
 ('shelter','shelter','Fixed overhead shelter','固定屋根','concept','Presence',None,True),
 ('free_access','freeAccess','Free public access','無料一般利用','concept','Presence',None,True),
 ('step_free','stepFreeApproach','Observed step-free approach','段差のない進入経路（観察）','concept','Presence',None,True),
 ('wheelchair_space','wheelchairSpace','Observed adjacent wheelchair space','隣接車椅子スペース（観察）','concept','Presence',None,True),
 ('condition','condition','Physical condition','状態','concept','Condition',None,True),
 ('material','material','Seating material','座席材質','concept','Material',None,True),
 ('source','source','Collection source','収集方法','concept','Source',None,True),
 ('verification_status','verificationStatus','Review status','審査状態','concept','Verification',None,True),
 ('observed_date','observedDate','Observation date (JST)','観察日（日本時間）','literal',XSD.date,None,True),
]
GROUPS={
 'FacilityType':('Facility types','施設種別',{'bench':('Bench','ベンチ'),'bus_stop':('Bus stop seating','バス停座席'),'indoor':('Indoor seating','屋内座席'),'other':('Other resting facility','その他休憩施設'),'parklet':('Parklet','パークレット'),'picnic':('Picnic seating','ピクニック座席'),'shelter':('Covered rest area','屋根付き休憩所')}),
 'Presence':('Observation states','観察状態',{'yes':('Observed present','あり'),'no':('Observed absent','なし'),'unknown':('Unknown or unobserved','不明・未確認')}),
 'LocationSource':('Positioning methods','位置取得方法',{'device_gps':('Device GPS','端末GPS'),'manual':('Manual positioning','手動位置指定'),'unknown':('Unknown','不明')}),
 'Condition':('Condition categories','状態区分',{'good':('Good','良好'),'fair':('Fair','普通'),'poor':('Poor','不良'),'unknown':('Unknown','不明')}),
 'Material':('Materials','材質',{'wood':('Wood','木材'),'metal':('Metal','金属'),'stone':('Stone','石材'),'plastic':('Plastic','プラスチック'),'mixed':('Mixed materials','複合材'),'other':('Other material','その他'),'unknown':('Unknown','不明')}),
 'Source':('Collection sources','収集方法',{'field_survey':('Field survey','現地調査')}),
 'Verification':('Review status','審査状態',{'approved':('Approved for publication','公開承認済み')})}
COMMENTS={'stepFreeApproach':('Observed approach only; not accessibility certification.','観察結果であり、バリアフリー認証ではない。'),'wheelchairSpace':('Observed adjacent space; not a guarantee of accessibility.','隣接空間の観察結果であり、利用可能性を保証しない。'),'freeAccess':('Public release requires observed free public access.','公開データは無料一般利用が確認されたものに限る。'),'seatingCapacity':('Estimated capacity, not current seat availability.','推定着席人数であり、現在の空席数ではない。')}
LINKS={'FacilityType-bench':['https://wiki.openstreetmap.org/wiki/Tag:amenity%3Dbench'],'FacilityType-bus_stop':['https://wiki.openstreetmap.org/wiki/Tag:highway%3Dbus_stop'],'FacilityType-shelter':['https://wiki.openstreetmap.org/wiki/Tag:amenity%3Dshelter'],'backrest':['https://wiki.openstreetmap.org/wiki/Key:backrest'],'armrests':['https://wiki.openstreetmap.org/wiki/Key:armrest']}
def graph():
 g=Graph()
 for p,n in [('or',OR),('rest',RES),('geo',GEO),('wgs',WGS),('dct',DCT),('dcat',DCAT),('prov',PROV),('skos',SKOS),('sh',SH),('schema',SCHEMA),('owl',OWL),('xsd',XSD)]: g.bind(p,n)
 return g
def labels(g,s,en,ja,p=RDFS.label):
 g.add((s,p,Literal(en,lang='en')));g.add((s,p,Literal(ja,lang='ja')))
def concept(group,key): return OR[group+'-'+key]
def ontology():
 g=graph(); ont=URIRef(BASE+'ontology.ttl');g.add((ont,RDF.type,OWL.Ontology));labels(g,ont,'OpenRest Ontology','OpenRest 休憩施設オントロジー');g.add((ont,OWL.versionInfo,Literal('1.0.0')));g.add((ont,DCT.license,LICENSE));g.add((ont,DCT.creator,Literal('OpenRest Japan / Rashed Lab')))
 for k,(en,ja,ce,cj,parent) in CLASSES.items():
  s=OR[k];g.add((s,RDF.type,OWL.Class));labels(g,s,en,ja);labels(g,s,ce,cj,RDFS.comment);g.add((s,RDFS.subClassOf,parent));g.add((s,RDFS.isDefinedBy,ont))
 g.add((OR.RestingFacility,RDFS.subClassOf,SCHEMA.Place))
 for group,(en,ja,values) in GROUPS.items():
  s=OR[group];g.add((s,RDF.type,SKOS.ConceptScheme));labels(g,s,en,ja)
  for key,(e,j) in values.items():
   c=concept(group,key);g.add((c,RDF.type,SKOS.Concept));g.add((c,SKOS.inScheme,s));g.add((c,SKOS.notation,Literal(key)));labels(g,c,e,j,SKOS.prefLabel)
 for field,prop,en,ja,kind,typ,bounds,required in FIELDS:
  p=OR[prop];g.add((p,RDF.type,OWL.ObjectProperty if kind=='concept' else OWL.DatatypeProperty));g.add((p,RDFS.domain,OR.SurveyObservation));g.add((p,RDFS.range,SKOS.Concept if kind=='concept' else typ));labels(g,p,en,ja);g.add((p,RDFS.isDefinedBy,ont))
  if prop in COMMENTS:labels(g,p,*COMMENTS[prop],RDFS.comment)
 for p,en,ja,domain,rng in [('latestObservation','Latest approved observation','最新承認済み観察',OR.RestingFacility,OR.SurveyObservation),('observedFacility','Observed facility','観察対象施設',OR.SurveyObservation,OR.RestingFacility),('observedGeometry','Observed position','観察位置',OR.SurveyObservation,GEO.Geometry),('inRelease','Included in release','収録リリース',OR.SurveyObservation,DCAT.Dataset)]:
  s=OR[p];g.add((s,RDF.type,OWL.ObjectProperty));g.add((s,RDFS.domain,domain));g.add((s,RDFS.range,rng));labels(g,s,en,ja);g.add((s,RDFS.isDefinedBy,ont))
 for p,en,ja,domain,typ in [('facilityIdentifier','Facility identifier','施設識別子',OR.RestingFacility,XSD.string),('observationIdentifier','Observation identifier','観察識別子',OR.SurveyObservation,XSD.string),('recordCount','Published facility count','公開施設数',DCAT.Dataset,XSD.integer)]:
  s=OR[p];g.add((s,RDF.type,OWL.DatatypeProperty));g.add((s,RDFS.domain,domain));g.add((s,RDFS.range,typ));labels(g,s,en,ja);g.add((s,RDFS.isDefinedBy,ont))
 for k,urls in LINKS.items():
  for u in urls:g.add((OR[k],RDFS.seeAlso,URIRef(u)))
 return g
def shapes():
 g=graph()
 def node(name,cls):
  s=OR[name];g.add((s,RDF.type,SH.NodeShape));g.add((s,SH.targetClass,cls));return s
 def constraint(s,p,required=True,datatype=None,cls=None,values=None,bounds=None,pattern=None):
  b=BNode();g.add((s,SH.property,b));g.add((b,SH.path,p));g.add((b,SH.maxCount,Literal(1))); 
  if required:g.add((b,SH.minCount,Literal(1)))
  if datatype:g.add((b,SH.datatype,datatype))
  if cls:g.add((b,SH['class'],cls));g.add((b,SH.nodeKind,SH.IRI))
  if values is not None:
   head=BNode();Collection(g,head,values);g.add((b,SH['in'],head))
  if bounds:g.add((b,SH.minInclusive,Literal(bounds[0])));g.add((b,SH.maxInclusive,Literal(bounds[1])))
  if pattern:g.add((b,SH.pattern,Literal(pattern)))
 f=node('FacilityShape',OR.RestingFacility);o=node('ObservationShape',OR.SurveyObservation);geom=node('GeometryShape',GEO.Geometry)
 pattern='^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$'
 constraint(f,OR.facilityIdentifier,datatype=XSD.string,pattern=pattern);constraint(f,OR.latestObservation,cls=OR.SurveyObservation);constraint(f,GEO.hasGeometry,cls=GEO.Geometry)
 constraint(o,OR.observationIdentifier,datatype=XSD.string,pattern=pattern);constraint(o,OR.observedFacility,cls=OR.RestingFacility);constraint(o,OR.observedGeometry,cls=GEO.Geometry);constraint(o,OR.inRelease,cls=DCAT.Dataset)
 constraint(o,DCT.license,values=[LICENSE])
 for field,prop,en,ja,kind,typ,bounds,required in FIELDS:
  values=[concept(typ,k) for k in GROUPS[typ][2]] if kind=='concept' else None
  if field=='free_access':values=[concept('Presence','yes')]
  constraint(o,OR[prop],required,datatype=typ if kind=='literal' else None,values=values,bounds=bounds)
 constraint(geom,GEO.asWKT,datatype=GEO.wktLiteral);constraint(geom,WGS.lat,datatype=XSD.decimal,bounds=(-90,90));constraint(geom,WGS.long,datatype=XSD.decimal,bounds=(-180,180))
 return g
