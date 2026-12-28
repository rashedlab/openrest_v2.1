#!/usr/bin/env python3
"""Convert the approved OpenRest Dataset v1.1 JSON snapshot to RDF."""
import argparse, json, hashlib, math, re, sys
from decimal import Decimal
from pathlib import Path
from datetime import date
from rdflib import Literal, URIRef, RDF, XSD, RDFS
from rdflib.compare import isomorphic
from jsonschema import Draft202012Validator, FormatChecker
from model import *
ROOT=Path(__file__).resolve().parents[1]
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'),parse_constant=lambda s: (_ for _ in ()).throw(ValueError('Nonfinite '+s)))
def validate_source(doc):
 Draft202012Validator(read(ROOT/'docs/source-schema.json'),format_checker=FormatChecker()).validate(doc)
 rows=doc['records'];
 if len(rows)!=doc['record_count']: raise ValueError('record_count mismatch')
 for k in ('id','observation_id'):
  if len({r[k] for r in rows})!=len(rows):raise ValueError('Duplicate '+k)
 if not re.fullmatch(r'[A-Za-z0-9._-]{1,100}',doc['release_version']):raise ValueError('Invalid release version')
 for r in rows:
  if date.fromisoformat(r['observed_date'])>date.fromisoformat(doc['release_date']):raise ValueError('Observation later than release')
  for k in ('latitude','longitude','gps_accuracy_m','seat_height_cm'):
   if r[k] is not None and not math.isfinite(r[k]):raise ValueError('Nonfinite '+k)
 return rows
def lit(v,t):
 if t==XSD.decimal:
  text=format(Decimal(str(v)),"f").rstrip("0").rstrip(".") if "." in format(Decimal(str(v)),"f") else format(Decimal(str(v)),"f")
  return Literal(text if "." in text else text+".0",datatype=t)
 if t==XSD.integer:return Literal(int(v),datatype=t)
 return Literal(v,datatype=t)
def make(doc):
 rows=validate_source(doc);g=graph();rel=RES['release-'+doc['release_version']];g.add((rel,RDF.type,DCAT.Dataset));g.add((rel,DCT.title,Literal(doc['title'])));g.add((rel,DCT.issued,lit(doc['release_date'],XSD.date)));g.add((rel,DCAT.version,Literal(doc['release_version'])));g.add((rel,DCT.license,LICENSE));g.add((rel,DCT.publisher,Literal('OpenRest Japan / Rashed Lab')));g.add((rel,DCT.rights,Literal(doc['attribution'])));g.add((rel,OR.recordCount,lit(len(rows),XSD.integer)));g.add((rel,PROV.wasDerivedFrom,URIRef(SOURCE)));g.add((rel,DCT.conformsTo,URIRef(BASE+'ontology.ttl')))
 for fname,mt in [('openrest.ttl','text/turtle'),('openrest.jsonld','application/ld+json'),('openrest.rdf','application/rdf+xml')]:
  d=RES['distribution-'+fname];g.add((rel,DCAT.distribution,d));g.add((d,RDF.type,DCAT.Distribution));g.add((d,DCAT.downloadURL,URIRef(BASE+'data/'+fname)));g.add((d,DCAT.mediaType,URIRef('https://www.iana.org/assignments/media-types/'+mt)));g.add((d,DCT.license,LICENSE))
 for r in sorted(rows,key=lambda x:x['id']):
  f=RES['facility-'+r['id']];o=RES['observation-'+r['observation_id']];p=RES['geometry-'+r['observation_id']]
  for s,c in [(f,OR.RestingFacility),(o,OR.SurveyObservation),(p,GEO.Geometry)]:g.add((s,RDF.type,c))
  g.add((f,OR.facilityIdentifier,lit(r['id'],XSD.string)));g.add((f,OR.latestObservation,o));g.add((f,GEO.hasGeometry,p));g.add((o,OR.observationIdentifier,lit(r['observation_id'],XSD.string)));g.add((o,OR.observedFacility,f));g.add((o,OR.observedGeometry,p));g.add((o,OR.inRelease,rel));g.add((o,DCT.license,LICENSE));g.add((o,PROV.wasDerivedFrom,URIRef(SOURCE)))
  lat=lit(r['latitude'],XSD.decimal);lon=lit(r['longitude'],XSD.decimal);g.add((p,WGS.lat,lat));g.add((p,WGS.long,lon));g.add((p,GEO.asWKT,Literal(f'<http://www.opengis.net/def/crs/OGC/1.3/CRS84> POINT({format(Decimal(str(r["longitude"])),"f")} {format(Decimal(str(r["latitude"])),"f")})',datatype=GEO.wktLiteral)))
  for field,prop,en,ja,kind,typ,bounds,required in FIELDS:
   val=r[field]
   if val is not None:g.add((o,OR[prop],concept(typ,val) if kind=='concept' else lit(val,typ)))
 return g
# A deliberately limited local checker for the exact SHACL Core subset used by this project.
# Not a general-purpose SHACL implementation; use --shacl for independent engine.
def local_check(g,sg):
 errors=[]
 for shape,cls in sg.subject_objects(SH.targetClass):
  for s in g.subjects(RDF.type,cls):
   for pshape in sg.objects(shape,SH.property):
    p=sg.value(pshape,SH.path);vals=list(g.objects(s,p));mi=sg.value(pshape,SH.minCount);ma=sg.value(pshape,SH.maxCount);dt=sg.value(pshape,SH.datatype);cl=sg.value(pshape,SH['class']);allowed=sg.value(pshape,SH['in']);lo=sg.value(pshape,SH.minInclusive);hi=sg.value(pshape,SH.maxInclusive);pattern=sg.value(pshape,SH.pattern)
    if (mi is not None and len(vals)<int(mi)) or (ma is not None and len(vals)>int(ma)):errors.append(f'{s} {p}: count')
    for v in vals:
     if dt is not None and (not isinstance(v,Literal) or v.datatype!=dt or v.ill_typed):errors.append(f'{s} {p}: datatype')
     if cl is not None and (not isinstance(v,URIRef) or (v,RDF.type,cl) not in g):errors.append(f'{s} {p}: class')
     if allowed is not None and v not in Collection(sg,allowed):errors.append(f'{s} {p}: enumeration')
     if pattern is not None and not re.search(str(pattern),str(v)):errors.append(f'{s} {p}: pattern')
     try:
      if (lo is not None and Decimal(str(v))<Decimal(str(lo))) or (hi is not None and Decimal(str(v))>Decimal(str(hi))):errors.append(f'{s} {p}: bounds')
     except Exception:errors.append(f'{s} {p}: numeric')
 for f,o in g.subject_objects(OR.latestObservation):
  if (o,OR.observedFacility,f) not in g or g.value(f,GEO.hasGeometry)!=g.value(o,OR.observedGeometry):errors.append('Facility/observation link mismatch')
 return errors
def check(g,full=False):
 errors=local_check(g,shapes())
 if errors:raise ValueError('\n'.join(errors))
 if full:
  from pyshacl import validate
  conforms,_,report=validate(g,shacl_graph=shapes(),inference='none')
  if not conforms:raise ValueError(report)
def output(doc,out,full=False):
 g=make(doc);check(g,full);out.mkdir(parents=True,exist_ok=True)
 files={}
 for name,fmt in [('openrest.ttl','turtle'),('openrest.jsonld','json-ld'),('openrest.rdf','xml')]:
  p=out/name;g.serialize(p,format=fmt,encoding='utf-8');back=graph().parse(p,format=fmt)
  if not isomorphic(g,back):raise ValueError('Serialization mismatch: '+name)
  b=p.read_bytes();files[name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 report={'source_release':doc['release_version'],'source_release_date':doc['release_date'],'facility_count':doc['record_count'],'triple_count':len(g),'ontology_version':'1.0.0','validation':'SHACL engine + local constraints' if full else 'local constraints (SHACL engine not run)','files':files}
 (out/'manifest.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2));return g
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('--out',type=Path,required=True);p.add_argument('--shacl',action='store_true');a=p.parse_args();output(read(a.source),a.out,a.shacl)
if __name__=='__main__':
 try:main()
 except Exception as e:sys.exit('ERROR: '+str(e))
