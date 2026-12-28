import sys, tempfile, unittest, json, zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import openrest_ai as a
import evaluate as ev

def raw(v='yes',e='clear'):
    return {k:{'value': (3 if k=='capacity' else 'bench' if k=='facility_type' else 'wood' if k=='material' else v),'evidence':e} for k in a.FIELDS}
class AI(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name);self.folder=self.root/'review';self.folder.mkdir();(self.folder/'photos').mkdir()
        self.r={'id':'sample-1','schema_version':'1.0','photo_files':['photos/sample-1/1.jpg'],'facility_type':'bench','backrest':'unknown','armrests':'unknown','shelter':'unknown','material':'unknown','capacity':None,'free_access':'yes','step_free':'unknown','seat_height_cm':42,'consent_at':'2026-12-28T00:00:00Z','consent_version':'1.0','verification_status':'pending'}
        a.dump(self.folder/'private_records.json',[self.r]);(self.folder/'photos/sample-1-1.jpg').write_bytes(b'\xff\xd8\xffmock');self.out=self.root/'ai'
    def tearDown(self):self.t.cleanup()
    def analyze(self):
        with patch.object(a,'local_model',return_value={'name':a.MODEL,'digest':'mock'}),patch.object(a,'infer',return_value=a.normalize(raw())):a.analyze(self.folder,self.out)
    def decision(self,field='backrest',value='yes',confirmed=True):
        d=self.root/'decisions.json';a.dump(d,{'schema_version':'1.0','batch_sha256':a.batch(self.folder)[1],'changes':[{'id':self.r['id'],'field':field,'value':value,'human_confirmed':confirmed}]});return d
    def test_normalize_limited(self):self.assertEqual(a.normalize(raw(e='limited'))['backrest']['value'],'unknown')
    def test_conflict(self):self.assertEqual(a.aggregate([a.normalize(raw()),a.normalize(raw('no'))])['backrest']['status'],'conflicting_views')
    def test_agree(self):self.assertEqual(a.aggregate([a.normalize(raw())]*2)['capacity']['status'],'multi_view_agreement')
    def test_boolean_capacity_reject(self):
        x=raw();x['capacity']['value']=True
        with self.assertRaises(ValueError):a.normalize(x)
    def test_unknown_extra_reject(self):
        x=raw();x['free_access']={'value':'yes','evidence':'clear'}
        with self.assertRaises(ValueError):a.normalize(x)
    def test_failed_view(self):
        with patch.object(a,'local_model',return_value={'name':a.MODEL,'digest':'mock'}),patch.object(a,'infer',side_effect=ValueError('bad')):a.analyze(self.folder,self.out)
        self.assertEqual(a.read(self.out/'suggestions.json')['records'][0]['suggestions']['backrest']['value'],'unknown')
    def test_apply_preserves(self):
        self.analyze();z=self.root/'corrected.zip';a.apply(self.folder,self.out,self.decision(),z)
        with zipfile.ZipFile(z) as f:r=json.loads(f.read('observations.json'))[0];self.assertEqual(f.read('photos/sample-1/1.jpg'),b'\xff\xd8\xffmock')
        self.assertEqual(r,{**self.r,'backrest':'yes'});self.assertEqual(a.read(self.folder/'private_records.json'),[self.r]);self.assertTrue(z.with_suffix('.audit.json').is_file())
    def test_no_auto_confirm(self):
        self.analyze()
        with self.assertRaises(ValueError):a.apply(self.folder,self.out,self.decision(confirmed=False),self.root/'bad.zip')
    def test_protected_field(self):
        self.analyze()
        with self.assertRaises(ValueError):a.apply(self.folder,self.out,self.decision('step_free','yes'),self.root/'bad.zip')
    def test_hash_binding(self):
        self.analyze();d=self.decision();(self.folder/'photos/sample-1-1.jpg').write_bytes(b'\xff\xd8\xffchanged')
        with self.assertRaises(ValueError):a.apply(self.folder,self.out,d,self.root/'bad.zip')
    def test_cloud_refusal(self):
        with self.assertRaises(ValueError):a.local_model('qwen3-vl:cloud')
    def test_evaluation(self):
        self.analyze();s=a.read(self.out/'suggestions.json');r=ev.evaluate(s,[{'id':'sample-1','field':'backrest','value':'yes'},{'id':'sample-1','field':'capacity','value':'4'}]);self.assertEqual(r['fields']['backrest']['selective_accuracy'],1);self.assertEqual(r['fields']['capacity']['selective_accuracy'],0)
    def test_request_schema(self):
        with patch.object(a,'request',return_value={'done':True,'message':{'content':json.dumps(raw())}}) as req:a.infer(a.MODEL,self.folder/'photos/sample-1-1.jpg')
        payload=req.call_args.args[1];self.assertEqual(payload['format'],a.SCHEMA);self.assertTrue(payload['messages'][0]['images'])
if __name__=='__main__':unittest.main()
