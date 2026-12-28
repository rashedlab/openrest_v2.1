import unittest,tempfile,sys,json,zipfile,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import dataset as d

def fixture(rid='synthetic-fixture-a',date='2026-01-28T01:00:00Z',lat=34.69):
    return dict(id=rid,schema_version='1.0',observed_at=date,consent_version='1.0',consent_at=date,latitude=lat,longitude=135.19,location_source='device_gps',gps_accuracy_m=5,facility_type='bench',capacity=3,seat_height_cm=43,condition='good',material='wood',source='field_survey',verification_status='pending',place_name='PRIVATE PLACE',notes='PRIVATE NOTE',collector_id='PRIVATE PERSON',photo_files=[f'photos/{rid}/1.jpg'],**{k:'yes' for k in d.ATTRS})
def pack(path,rows):
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('observations.json',json.dumps(rows))
        for r in rows:z.writestr(r['photo_files'][0],b'\xff\xd8\xff\xd9') # minimal header fixture, not a real photo

def approve(folder,ids,facility=None,missing=None):
    rows=d.legacy.read_csv(folder/'review.csv')
    for r in rows:
        if r['id'] in ids:
            r['decision']='approved';r.update({k:'yes' for k in d.CHECKS});r['facility_id']=facility or r['id']
            if missing:r[missing]=''
    d.legacy.write_csv(folder/'review.csv',d.REVIEW_FIELDS,rows)

class TestDataset(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory();self.p=Path(self.tmp.name)
    def tearDown(self):self.tmp.cleanup()
    def batch(self,rows,name='a',old=None):
        z=self.p/(name+'.zip');pack(z,rows);out=self.p/('review-'+name);d.prepare([z],out,old);return out
    def test_empty(self):
        out=self.p/'out';d.release([],out);d.verify(out);self.assertEqual(d.read_json(out/'quality.json')['record_count'],0)
    def test_approval_privacy_and_format(self):
        a=fixture();b=fixture('synthetic-fixture-b');f=self.batch([a,b]);approve(f,[a['id']]);out=self.p/'out';d.publish(f,out);d.verify(out)
        j=d.read_json(out/'openrest.json');self.assertEqual(len(j['records']),1);self.assertEqual(j['records'][0]['observation_id'],a['id'])
        for p in out.iterdir():self.assertNotIn('PRIVATE',p.read_text(encoding='utf-8-sig'))
        self.assertEqual(d.read_json(out/'openrest.geojson')['features'][0]['geometry']['coordinates'],[135.19,34.69])
    def test_missing_review(self):
        r=fixture();f=self.batch([r]);approve(f,[r['id']],missing='attributes_checked');self.assertRaises(ValueError,d.publish,f,self.p/'out')
    def test_consent_and_access(self):
        for i,key in enumerate(['consent_version','free_access','backrest']):
            r=fixture();r[key]='invalid';f=self.batch([r],str(i));approve(f,[r['id']]);self.assertRaises(ValueError,d.publish,f,self.p/'out')
    def test_repeat_update(self):
        a=fixture();f=self.batch([a]);approve(f,[a['id']]);old=self.p/'old';d.publish(f,old)
        b=fixture('synthetic-fixture-b','2026-01-29T00:00:00Z',34.69001);b['capacity']=5
        g=self.batch([b],'b',old/'openrest.json');approve(g,[b['id']],facility=a['id']);out=self.p/'new';d.publish(g,out);d.verify(out)
        rows=d.read_json(out/'openrest.json')['records'];self.assertEqual(len(rows),1);self.assertEqual(rows[0]['id'],a['id']);self.assertEqual(rows[0]['observation_id'],b['id']);self.assertEqual(rows[0]['capacity'],5)
    def test_prior_preservation(self):
        a=fixture();f=self.batch([a]);approve(f,[a['id']]);old=self.p/'old';d.publish(f,old)
        b=fixture('synthetic-fixture-b',lat=34.695);g=self.batch([b],'b',old/'openrest.json');approve(g,[b['id']]);out=self.p/'new';d.publish(g,out);d.verify(out);self.assertEqual(d.read_json(out/'release.json')['record_count'],2)
    def test_checksum(self):
        out=self.p/'out';d.release([],out);(out/'openrest.csv').write_text('corrupted');self.assertRaises(ValueError,d.verify,out)
    def test_reserved_id(self):self.assertRaises(ValueError,d.validate_record,fixture('DEMO-1'))
    def test_jst(self):self.assertEqual(d.validate_record(fixture(date='2026-01-28T18:00:00Z'))['observed_date'],'2026-01-29')
    def test_missing_photo(self):
        r=fixture();f=self.batch([r]);approve(f,[r['id']]);(f/'photos'/f"{r['id']}-1.jpg").unlink();self.assertRaises(ValueError,d.publish,f,self.p/'out')
    def test_future_observation(self):
        r=fixture(date='2999-01-01T00:00:00Z');f=self.batch([r]);approve(f,[r['id']]);self.assertRaises(ValueError,d.publish,f,self.p/'out');self.assertFalse((self.p/'out').exists())
    def test_no_overwrite(self):
        r=fixture();f=self.batch([r]);approve(f,[r['id']]);out=self.p/'out';d.publish(f,out);self.assertRaises(ValueError,d.release,[],out);d.verify(out)
    def test_failed_prepare_leaves_nothing(self):
        for i,bad in enumerate(['bad id','AIZU-B001']):
            self.assertRaises(ValueError,self.batch,[fixture(bad)],str(i));self.assertFalse((self.p/f'review-{i}').exists())
    def test_existing_review_kept(self):
        r=fixture();f=self.batch([r]);self.assertRaises(ValueError,d.prepare,[self.p/'a.zip'],f);self.assertTrue((f/'review.csv').is_file())
    def test_version_matches_records(self):
        import hashlib
        out=self.p/'out';d.release([],out)
        for n in ('openrest.json','release.json'):
            j=d.read_json(out/n);j['release_version' if n=='openrest.json' else 'version']='2026-01-01.000000000000';d.write_json(out/n,j)
        m=d.read_json(out/'release.json');b=(out/'openrest.json').read_bytes();m['files']['openrest.json']={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()};d.write_json(out/'release.json',m);self.assertRaises(ValueError,d.verify,out)
if __name__=='__main__': unittest.main()
