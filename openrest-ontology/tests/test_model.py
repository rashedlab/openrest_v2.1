import unittest, tempfile, sys, copy, json
from pathlib import Path
from rdflib import Literal, RDF, XSD
from rdflib.compare import isomorphic
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from build import *
def sample():
 r={'id':'syntheticA','observation_id':'syntheticO','observed_date':'2026-12-27','latitude':34.69,'longitude':135.19,'location_source':'device_gps','gps_accuracy_m':6.5,'facility_type':'bench','capacity':3,'seat_height_cm':43,'backrest':'yes','armrests':'unknown','shelter':'no','free_access':'yes','step_free':'yes','wheelchair_space':'unknown','condition':'good','material':'wood','source':'field_survey','verification_status':'approved','license':str(LICENSE)}
 return {'title':'SYNTHETIC TEST ONLY','release_date':'2026-12-28','release_version':'synthetic-only','schema_version':'1.1','license':str(LICENSE),'attribution':'Synthetic fixture','record_count':1,'records':[r]}
class Tests(unittest.TestCase):
 def test_ontology(self):
  self.assertTrue(isomorphic(ontology(),graph().parse(ROOT/'ontology.ttl'))); self.assertTrue(isomorphic(ontology(),graph().parse(ROOT/'ontology.rdf'))); self.assertTrue(isomorphic(shapes(),graph().parse(ROOT/'shapes.ttl')))
 def test_roundtrip(self):
  with tempfile.TemporaryDirectory() as tmp:output(sample(),Path(tmp))
 def test_states(self):
  g=make(sample());o=RES['observation-syntheticO'];self.assertIn((o,OR.armrests,OR['Presence-unknown']),g);self.assertIn((o,OR.shelter,OR['Presence-no']),g)
 def test_location(self):
  g=make(sample());p=RES['geometry-syntheticO'];self.assertIn('POINT(135.19 34.69)',str(g.value(p,GEO.asWKT)))
 def test_null(self):
  d=sample();d['records'][0]['capacity']=None;g=make(d);self.assertIsNone(g.value(RES['observation-syntheticO'],OR.seatingCapacity));check(g)
 def test_private(self):
  d=sample();d['records'][0]['private_note']='secret';self.assertRaises(Exception,make,d)
 def test_pending(self):
  d=sample();d['records'][0]['verification_status']='pending';self.assertRaises(Exception,make,d)
 def test_duplicate(self):
  d=sample();d['records']*=2;d['record_count']=2;self.assertRaises(ValueError,make,d)
 def test_invalid_geometry(self):
  d=sample();d['records'][0]['latitude']=100;self.assertRaises(Exception,make,d)
 def test_mutated(self):
  g=make(sample());g.set((RES['observation-syntheticO'],OR.freeAccess,OR['Presence-no']));self.assertRaises(ValueError,check,g)
 def test_stable_id(self):
  d=sample();d['records'][0]['observation_id']='syntheticNext';g=make(d);self.assertIn((RES['facility-syntheticA'],OR.latestObservation,RES['observation-syntheticNext']),g)
 def test_queries(self):
  g=make(sample())+ontology()
  for q in (ROOT/'queries').glob('*.rq'):
   with self.subTest(q=q.name):list(g.query(q.read_text(encoding='utf-8')))
if __name__=='__main__':unittest.main()
