#!/usr/bin/env python3
"""Shared writer and checker for UNVERIFIED survey-target layers. Python 3.9+, standard library only.

Candidate layers never enter openrest.json. Each layer keeps the licence of its own source.
"""
import argparse, json, math, sys
from pathlib import Path
import legacy_publish as legacy

LAYERS=('seed-candidates','municipal-candidates','osm-candidates')
STATUS='unverified_candidate'
NOTICE='UNVERIFIED SURVEY TARGETS; not approved resting facilities'
FIELDS=['id','name_en','name_ja','facility_type_hint','municipality','location_hint','latitude','longitude','coordinate_precision','coordinate_source','coordinate_license','source_url','source_type','source_checked_date','status','reuse_note']
# Attributes as REPORTED BY THE SOURCE. Values use the OpenRest vocabulary; missing means unknown.
ATTRS={'backrest':{'yes','no','unknown'},'armrests':{'yes','no','unknown'},'shelter':{'yes','no','unknown'},
       'material':{'wood','metal','stone','plastic','mixed','other','unknown'}}
PRECISION={'unknown','landmark_only','mapped_point_unverified','source_survey_point'}

def check_rows(rows):
    seen=set()
    for c in rows:
        cid=c.get('id')
        if not isinstance(cid,str) or not legacy.ID.fullmatch(cid) or not cid.upper().startswith(legacy.CANDIDATE_PREFIXES): raise ValueError(f'Invalid candidate ID: {cid!r}')
        if cid in seen: raise ValueError(f'Duplicate candidate ID: {cid}')
        seen.add(cid)
        missing=[k for k in FIELDS if k not in c]
        if missing: raise ValueError(f'{cid}: missing {", ".join(missing)}')
        if c['status']!=STATUS: raise ValueError(f'{cid}: candidates must stay {STATUS}')
        if c['facility_type_hint'] not in legacy.TYPES: raise ValueError(f'{cid}: unknown facility type')
        if c['coordinate_precision'] not in PRECISION: raise ValueError(f'{cid}: unknown coordinate precision')
        if not str(c['source_url']).startswith('https://'): raise ValueError(f'{cid}: HTTPS source required')
        lat,lon=c['latitude'],c['longitude']
        if (lat is None)!=(lon is None) or (lat is None)!=(c['coordinate_precision']=='unknown'): raise ValueError(f'{cid}: coordinates and precision disagree')
        if lat is not None:
            if type(lat) not in (int,float) or type(lon) not in (int,float) or not (math.isfinite(lat) and math.isfinite(lon) and abs(lat)<=90 and abs(lon)<=180): raise ValueError(f'{cid}: invalid position')
            if not c['coordinate_source'] or not c['coordinate_license']: raise ValueError(f'{cid}: position needs a source and licence')
        for k,v in c.get('source_attributes',{}).items():
            if k not in ATTRS or v not in ATTRS[k]: raise ValueError(f'{cid}: invalid source attribute {k}={v!r}')
    return rows

def geojson(doc):
    return {'type':'FeatureCollection','notice':NOTICE,'attribution':doc['attribution'],'license':doc['license'],
            'features':[{'type':'Feature','id':c['id'],'geometry':{'type':'Point','coordinates':[c['longitude'],c['latitude']]},
                         'properties':{k:v for k,v in c.items() if k not in ('latitude','longitude')}} for c in doc['candidates'] if c['latitude'] is not None]}

def flat(c):
    row={k:c[k] for k in FIELDS}
    row.update({'source_'+k:c.get('source_attributes',{}).get(k,'unknown') for k in ATTRS})
    return row

def write(doc,out):
    """Validate, then write JSON, GeoJSON and CSV beside each other. Nothing is replaced if validation fails."""
    if out.suffix!='.json': raise ValueError('--out must be a .json path')
    for k in ('attribution','license'):
        if not doc.get(k): raise ValueError('Layer needs '+k)
    check_rows(doc['candidates']); doc['candidate_count']=len(doc['candidates'])
    out.parent.mkdir(parents=True,exist_ok=True)
    targets=[out,out.with_suffix('.geojson'),out.with_suffix('.csv')]; temps=[t.with_name(t.name+'.tmp') for t in targets]
    legacy.write_json(temps[0],doc); legacy.write_json(temps[1],geojson(doc))
    legacy.write_csv(temps[2],[*FIELDS,*('source_'+k for k in ATTRS)],[flat(c) for c in doc['candidates']])
    for a,b in zip(temps,targets): a.replace(b)

def load(path): return json.loads(path.read_text(encoding='utf-8-sig'))

def verify(folder):
    ids=set(); total=located=0
    for name in LAYERS:
        doc=load(folder/(name+'.json')); rows=check_rows(doc['candidates'])
        if doc['candidate_count']!=len(rows): raise ValueError(name+': candidate_count mismatch')
        clash=ids&{c['id'] for c in rows}
        if clash: raise ValueError('ID used in two layers: '+min(clash))
        ids|={c['id'] for c in rows}
        if load(folder/(name+'.geojson'))!=geojson(doc): raise ValueError(name+': GeoJSON differs from JSON')
        table=legacy.read_csv(folder/(name+'.csv'))
        if table!=[{k:'' if v is None else str(v) for k,v in flat(c).items()} for c in rows]: raise ValueError(name+': CSV differs from JSON')
        total+=len(rows); located+=sum(c['latitude'] is not None for c in rows)
    public=folder/'openrest.json'
    if public.is_file() and ids&{r[k] for r in load(public)['records'] for k in ('id','observation_id')}: raise ValueError('A candidate ID appears in the verified dataset')
    print(f'PASS: {total} unverified candidates in {len(LAYERS)} layers; {located} with a sourced position')
    return total,located

def main():
    p=argparse.ArgumentParser(description=__doc__); s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('verify',help='Check all candidate layers in a data folder'); a.add_argument('folder',type=Path,nargs='?',default=Path(__file__).resolve().parents[1]/'data')
    a=s.add_parser('rebuild',help='Regenerate GeoJSON and CSV after editing a candidate JSON'); a.add_argument('json',type=Path)
    args=p.parse_args()
    if args.cmd=='verify': verify(args.folder)
    else: write(load(args.json),args.json); print('Rebuilt',args.json)
if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,OSError,TypeError) as e: sys.exit(f'ERROR: {e}')
