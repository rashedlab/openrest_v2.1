import sys,tempfile,zipfile,json,csv,subprocess
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'openrest-ai/tools'),str(ROOT/'openrest-dataset/tools')]
existing=ROOT/'openrest-dataset/data/openrest.json'
import openrest_ai as a, dataset as d
with tempfile.TemporaryDirectory() as t:
 p=Path(t); rid='integration-example'; z=p/'input.zip'; row={'id':rid,'survey_target_id':'KOBE-P01','schema_version':'1.0','observed_at':'2026-01-28T02:00:00Z','latitude':34.69,'longitude':135.19,'location_source':'device_gps','gps_accuracy_m':5,'facility_type':'bench','capacity':None,'seat_height_cm':43,'condition':'good','material':'unknown','free_access':'yes','backrest':'unknown','armrests':'unknown','shelter':'unknown','step_free':'unknown','wheelchair_space':'unknown','source':'field_survey','verification_status':'pending','consent_version':'1.0','consent_at':'2026-01-28T02:00:00Z','photo_files':[f'photos/{rid}/1.jpg']}
 with zipfile.ZipFile(z,'w') as f:f.writestr('observations.json',json.dumps([row]));f.writestr(row['photo_files'][0],b'\xff\xd8\xfffixture')
 d.prepare([z],p/'review',existing); pred={k:{'value':a.unknown(k),'evidence':'not_visible'} for k in a.FIELDS};pred['backrest']={'value':'yes','evidence':'clear'}
 with patch.object(a,'local_model',return_value={'name':a.MODEL,'digest':'mock'}),patch.object(a,'infer',return_value=a.normalize(pred)):a.analyze(p/'review',p/'ai')
 a.dump(p/'decisions.json',{'schema_version':'1.0','batch_sha256':a.batch(p/'review')[1],'changes':[{'id':rid,'field':'backrest','value':'yes','human_confirmed':True}]})
 a.apply(p/'review',p/'ai',p/'decisions.json',p/'corrected.zip');d.prepare([p/'corrected.zip'],p/'final-review',existing);assert d.read_json(p/'final-review/private_records.json')[0]['survey_target_id']=='KOBE-P01'
 d.publish(p/'final-review',p/'pending-release');assert d.read_json(p/'pending-release/openrest.json')['record_count']==0
 rows=d.legacy.read_csv(p/'final-review/review.csv');rows[0].update(decision='approved',**{k:'yes' for k in d.CHECKS});d.legacy.write_csv(p/'final-review/review.csv',d.REVIEW_FIELDS,rows)
 d.publish(p/'final-review',p/'approved-release');d.verify(p/'approved-release');r=d.read_json(p/'approved-release/openrest.json')['records'][0];assert r['backrest']=='yes' and r['seat_height_cm']==43 and r['step_free']=='unknown';assert set(r)==set(d.FIELDS)
 subprocess.run([sys.executable,str(ROOT/'tools/release.py'),'build','--review',str(p/'final-review'),'--existing',str(existing),'--out',str(p/'synchronized'),'--local-only'],check=True)
 assert not any(x.name in ('private_records.json','review.csv','photos') for x in (p/'synchronized').rglob('*'));assert 'KOBE-P01' not in (p/'synchronized/openrest-ontology/data/openrest.ttl').read_text(encoding='utf-8')
 print('PASS: Collector ZIP → Dataset prepare → mocked AI → correction → fresh Dataset review → pending excluded → approved release verified')
