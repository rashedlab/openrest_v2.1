import copy,json,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
import candidates as c, import_municipal as m, import_osm as o, legacy_publish as legacy, dataset as d
BENCH={'ParkName':'街区公園 試験公園','Latitude':'37.5','Longitude':'139.93','Backrest':'有り','Color':'青','Material':'コンクリート'}
class Candidates(unittest.TestCase):
    def test_bundled_layers(self):c.verify(ROOT/'data')
    def test_bundled_layer_matches_sources(self):
        doc=c.load(ROOT/'data/municipal-candidates.json');src=legacy.read_csv(ROOT/'sources/aizuwakamatsu-park-benches.csv')+legacy.read_csv(ROOT/'sources/aizuwakamatsu-park-rest-areas.csv')
        self.assertEqual([(r['ParkName'],float(r['Latitude']),float(r['Longitude'])) for r in src],[(x['location_hint'],x['latitude'],x['longitude']) for x in doc['candidates']])
    def test_mapping(self):
        x=m.convert([BENCH],'bench','2026-01-01')[0];self.assertEqual(x['source_attributes'],{'backrest':'yes','material':'stone'});self.assertEqual(x['source_color'],'blue');self.assertNotIn('free_access',x)
    def test_unmapped_value_rejected(self):self.assertRaises(ValueError,m.convert,[{**BENCH,'Material':'竹製'}],'bench','2026-01-01')
    def test_swapped_coordinates(self):self.assertRaises(ValueError,m.convert,[{**BENCH,'Latitude':'139.93','Longitude':'37.5'}],'bench','2026-01-01')
    def test_candidate_cannot_be_published(self):
        x=c.load(ROOT/'data/municipal-candidates.json')['candidates'][0];self.assertRaises(ValueError,d.validate_record,{**x,'source':'field_survey','free_access':'yes'})
    def test_approved_status_rejected(self):
        doc=c.load(ROOT/'data/municipal-candidates.json');doc['candidates'][0]['status']='approved'
        with tempfile.TemporaryDirectory() as t:
            self.assertRaises(ValueError,c.write,doc,Path(t)/'x.json');self.assertEqual(list(Path(t).iterdir()),[])
    def test_osm(self):
        n={'id':1,'type':'node','lat':34.69,'lon':135.19,'tags':{'amenity':'bench','backrest':'yes','material':'concrete'}}
        doc={'elements':[n]+[{**n,'id':i,'tags':{'amenity':'bench','access':a}} for i,a in enumerate(sorted(o.RESTRICTED),2)]}
        r=o.convert(doc,o.DEFAULT_BBOX,'2026-01-01');self.assertEqual(r['candidate_count'],1);self.assertEqual(r['candidates'][0]['source_attributes'],{'backrest':'yes','armrests':'unknown','shelter':'unknown','material':'stone'})
        with tempfile.TemporaryDirectory() as t:c.write(r,Path(t)/'osm.json');self.assertEqual(len(list(Path(t).iterdir())),3)
if __name__=='__main__':unittest.main()
