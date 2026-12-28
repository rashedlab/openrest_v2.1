#!/usr/bin/env python3
"""Shared record cleaning, CSV/JSON output and Collector ZIP import. Library only: run dataset.py.

The v1.0 publish command was removed because it skipped the attribute review and stable-ID checks."""
import csv,datetime as dt,json,math,re,zipfile
from pathlib import Path
LICENSE='https://creativecommons.org/licenses/by/4.0/'
TYPES=set('bench shelter parklet bus_stop indoor picnic other'.split())
ATTRS='backrest armrests shelter free_access step_free wheelchair_space'.split()
FIELDS=['id','observed_date','latitude','longitude','location_source','gps_accuracy_m','facility_type','capacity','seat_height_cm',*ATTRS,'condition','material','source','verification_status','license']
ID=re.compile(r'^[A-Za-z0-9_-]{1,80}$')
# Prefixes of survey targets and fixtures. Never valid for a published facility or observation.
CANDIDATE_PREFIXES=('KOBE-','OSM-','AIZU-')
RESERVED_PREFIXES=('DEMO-','TEST-',*CANDIDATE_PREFIXES)
def fail(s): raise ValueError(s)
def number(v,lo,hi,integer=False):
    if v is None or v=='': return None
    if isinstance(v,bool): fail('Boolean numeric value')
    x=float(v)
    if not math.isfinite(x) or not lo<=x<=hi or (integer and not x.is_integer()): fail(f'Invalid numeric value: {v!r}')
    return int(x) if integer else x
def enum(v,allowed): return v if v in allowed else 'unknown'
def clean(r):
    if not isinstance(r.get('id'),str) or not ID.fullmatch(r['id']): fail('Invalid record ID')
    if r.get('facility_type') not in TYPES: fail('Invalid facility type')
    if r.get('free_access')!='yes': fail('Free public access must be confirmed')
    lat,lon=number(r.get('latitude'),-90,90),number(r.get('longitude'),-180,180)
    if lat is None or lon is None: fail('Missing coordinates')
    date=str(r.get('observed_date') or r.get('observed_at') or '')[:10]
    dt.date.fromisoformat(date)
    return dict(id=r['id'],observed_date=date,latitude=lat,longitude=lon,location_source=enum(r.get('location_source'),{'device_gps','manual'}),gps_accuracy_m=number(r.get('gps_accuracy_m'),0,100000),facility_type=r['facility_type'],capacity=number(r.get('capacity'),1,10000,True),seat_height_cm=number(r.get('seat_height_cm'),0,300),**{k:enum(r.get(k),{'yes','no','unknown'}) for k in ATTRS},condition=enum(r.get('condition'),{'good','fair','poor'}),material=enum(r.get('material'),{'wood','metal','stone','plastic','mixed','other'}),source='field_survey',verification_status='approved',license=LICENSE)
def read_csv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write_csv(p,fields,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
def write_json(p,data):p.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def prepare(inputs,out):
    if out.exists():fail('Choose a NEW private review directory (avoid replacing decisions).')
    out.mkdir(parents=True); (out/'photos').mkdir(); records={}
    for path in inputs:
        with zipfile.ZipFile(path) as z:
            info=z.getinfo('observations.json')
            if info.file_size>50_000_000:fail('Observation file too large')
            rs=json.loads(z.read(info))
            if not isinstance(rs,list):fail('Expected list of observations')
            for r in rs:
                if not isinstance(r,dict):fail('Expected observation objects')
                rid=r.get('id')
                if not isinstance(rid,str) or not ID.fullmatch(rid):fail('Invalid observation ID')
                if rid in records:
                    if records[rid]!=r:fail(f'Conflicting duplicate ID: {rid}')
                    continue
                records[rid]=r
                for i,name in enumerate(r.get('photo_files',[])[:3],1):
                    if name!=f'photos/{rid}/{i}.jpg':fail(f'Unexpected photo path: {name}')
                    info=z.getinfo(name)
                    if info.file_size>15_000_000:fail('Photo too large')
                    b=z.read(info)
                    if not b.startswith(b'\xff\xd8\xff'):fail('Expected JPEG photo')
                    (out/f'photos/{rid}-{i}.jpg').write_bytes(b)
    write_json(out/'private_records.json',list(records.values()))
    print(f'{len(records)} observations prepared in {out}. Keep this directory PRIVATE.')
