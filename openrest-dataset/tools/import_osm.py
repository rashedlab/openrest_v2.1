#!/usr/bin/env python3
"""Import OpenStreetMap amenity=bench nodes as ODbL survey targets, NOT verified facilities."""
import argparse, datetime, json, math, urllib.parse, urllib.request, sys
from pathlib import Path
import candidates
LICENSE='https://opendatacommons.org/licenses/odbl/1-0/'
DEFAULT_BBOX=(34.675,135.170,34.705,135.215)
RESTRICTED={'private','no','customers','permit','residents','employees','members'}
MATERIAL={'wood':'wood','metal':'metal','steel':'metal','aluminium':'metal','iron':'metal','stone':'stone','concrete':'stone','granite':'stone','brick':'stone','plastic':'plastic'}

def query(bbox):
    if len(bbox)!=4: raise ValueError('bbox must be south west north east')
    s,w,n,e=bbox
    if not all(math.isfinite(x) for x in bbox) or not(-90<=s<n<=90 and -180<=w<e<=180) or (n-s)*(e-w)>.05: raise ValueError('Use a valid small survey bounding box')
    return f'[out:json][timeout:60];node["amenity"="bench"]({s},{w},{n},{e});out meta;'

def attributes(tags):
    yesno=lambda k:tags.get(k) if tags.get(k) in ('yes','no') else 'unknown'
    raw=tags.get('material','').strip().lower()
    return {'backrest':yesno('backrest'),'armrests':yesno('armrest'),'shelter':yesno('covered'),
            'material':'unknown' if not raw else 'mixed' if ';' in raw else MATERIAL.get(raw,'other')}

def convert(doc, bbox, checked=None, municipality='Unconfirmed / 未確認'):
    query(bbox);s,w,n,e=bbox
    if not isinstance(doc,dict) or not isinstance(doc.get('elements'),list) or doc.get('remark'): raise ValueError('Invalid or incomplete Overpass response')
    today=checked or datetime.date.today().isoformat();rows={}
    for x in doc['elements']:
        tags=x.get('tags',{})
        if x.get('type')!='node' or tags.get('amenity')!='bench' or tags.get('access') in RESTRICTED: continue
        oid=x.get('id');lat=x.get('lat');lon=x.get('lon')
        if type(oid) is not int or oid<=0 or type(lat) not in (int,float) or type(lon) not in (int,float) or not(s<=lat<=n and w<=lon<=e):raise ValueError('Unexpected OSM node ID or position')
        cid=f'OSM-{oid}';url=f'https://www.openstreetmap.org/node/{oid}'
        rows[cid]={'id':cid,'name_en':f'Mapped bench {oid}','name_ja':f'地図登録ベンチ {oid}','facility_type_hint':'bench','municipality':municipality,'location_hint':'Mapped bench point; check actual position and public access in person.','latitude':lat,'longitude':lon,'coordinate_precision':'mapped_point_unverified','coordinate_source':url,'coordinate_license':LICENSE,'source_url':url,'source_type':'openstreetmap','source_checked_date':today,'source_object_timestamp':x.get('timestamp'),'status':candidates.STATUS,'reuse_note':'© OpenStreetMap contributors; ODbL. No confirmed public access or condition.','source_attributes':attributes(tags)}
    return {'schema_version':'1.0','title':'OpenRest survey targets — OpenStreetMap benches','notice':candidates.NOTICE,'license':LICENSE,'attribution':'© OpenStreetMap contributors','source_url':'https://www.openstreetmap.org/copyright','query_bbox':list(bbox),'source_snapshot':doc.get('osm3s',{}).get('timestamp_osm_base'),'candidate_count':len(rows),'candidates':sorted(rows.values(),key=lambda v:v['id'])}

def fetch(endpoint,q):
    if urllib.parse.urlsplit(endpoint).scheme!='https':raise ValueError('Use HTTPS endpoint')
    req=urllib.request.Request(endpoint,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'OpenRest-Japan/2.1 (https://rashedlab.github.io/openrest/)','Accept':'application/json'})
    with urllib.request.urlopen(req,timeout=100) as f:
        b=f.read(30_000_001)
    if len(b)>30_000_000:raise ValueError('Response too large; narrow the bbox')
    return json.loads(b)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bbox',type=float,nargs=4,default=DEFAULT_BBOX,metavar=('S','W','N','E'));p.add_argument('--input',type=Path,help='Use a locally downloaded Overpass JSON response');p.add_argument('--out',type=Path,required=True);p.add_argument('--endpoint',default='https://overpass-api.de/api/interpreter');p.add_argument('--municipality',default='Unconfirmed / 未確認',help='Label for the area filter, e.g. "Kobe, Hyogo, Japan"');p.add_argument('--allow-empty',action='store_true');a=p.parse_args();q=query(a.bbox)
    doc=json.loads(a.input.read_text(encoding='utf-8-sig')) if a.input else fetch(a.endpoint,q)
    result=convert(doc,a.bbox,municipality=a.municipality)
    if not result['candidate_count'] and not a.allow_empty:raise ValueError('No candidates; existing file left unchanged (use --allow-empty if intended)')
    candidates.write(result,a.out);print(f'{result["candidate_count"]} unverified ODbL bench candidates → {a.out}')
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit('ERROR: '+str(e))
