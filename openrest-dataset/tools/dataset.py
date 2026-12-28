#!/usr/bin/env python3
"""OpenRest Dataset: private review, stable facility IDs, public releases. Python 3.9+."""
import argparse, datetime as dt, hashlib, html, json, math, shutil, sys
from pathlib import Path
from collections import Counter
import legacy_publish as legacy

LICENSE=legacy.LICENSE
ATTRS=legacy.ATTRS
FIELDS=['id','observation_id',*legacy.FIELDS[1:]]
CHECKS=['privacy_checked','coordinates_checked','duplicate_checked','consent_checked','attributes_checked']
REVIEW_FIELDS=['id','decision','facility_id',*CHECKS,'review_note']
JST=dt.timezone(dt.timedelta(hours=9))

def read_json(path): return json.loads(path.read_text(encoding='utf-8-sig'))
def write_json(path, obj): legacy.write_json(path,obj)
def check_id(value):
    if not isinstance(value,str) or not legacy.ID.fullmatch(value) or not value[0].isalnum() or value.upper().startswith(legacy.RESERVED_PREFIXES):
        raise ValueError(f'Invalid or reserved ID: {value!r}')
    return value

def distance(a,b):
    la,lb=map(math.radians,(float(a['latitude']),float(b['latitude'])))
    dlat=lb-la; dlon=math.radians(float(b['longitude'])-float(a['longitude']))
    v=math.sin(dlat/2)**2+math.cos(la)*math.cos(lb)*math.sin(dlon/2)**2
    return 6371008.8*2*math.asin(min(1,math.sqrt(max(0,v))))

def candidates(r, others, radius=15):
    out=[]
    for o in others:
        if r.get('id')==o.get('id'): continue
        try:
            d=distance(r,o)
            if d<=radius: out.append((o['id'],round(d,1)))
        except (ValueError,TypeError,KeyError,OverflowError): pass
    return sorted(out,key=lambda x:x[1])

def validate_record(raw,facility_id=None,previous=False):
    if not isinstance(raw,dict): raise ValueError('Record must be an object')
    rid=check_id(raw['id']); fid=check_id(facility_id or rid)
    oid=check_id(raw.get('observation_id',rid) if previous else rid)
    if raw.get('source')!='field_survey': raise ValueError(f'{rid}: independent field survey required')
    if raw.get('free_access')!='yes': raise ValueError(f'{rid}: free public access not confirmed')
    if previous and raw.get('verification_status')!='approved': raise ValueError(f'{rid}: previous record not approved')
    if previous and raw.get('license')!=LICENSE: raise ValueError(f'{rid}: inconsistent license')
    for k,allowed in [('location_source',{'device_gps','manual','unknown'}),('condition',{'good','fair','poor','unknown'}),('material',{'wood','metal','stone','plastic','mixed','other','unknown'})]+[(k,{'yes','no','unknown'}) for k in ATTRS]:
        if raw.get(k) not in allowed: raise ValueError(f'{rid}: invalid or missing {k}')
    x=dict(raw)
    if not previous:
        if not isinstance(raw.get('photo_files'),list) or not 1<=len(raw['photo_files'])<=3: raise ValueError(f'{rid}: one to three private evidence photos required')
        if raw.get('schema_version')!='1.0': raise ValueError(f'{rid}: unsupported Collector schema')
        if raw.get('consent_version')!='1.0' or not raw.get('consent_at'): raise ValueError(f'{rid}: missing recognized consent')
        for key in ('observed_at','consent_at'):
            stamp=dt.datetime.fromisoformat(raw[key].replace('Z','+00:00'))
            if stamp.tzinfo is None: raise ValueError(f'{rid}: missing timestamp timezone')
            if key=='observed_at': x['observed_date']=stamp.astimezone(JST).date().isoformat()
    c=legacy.clean(x); c['id']=fid; c['observation_id']=oid
    return {k:c[k] for k in FIELDS}

def load_previous(path):
    if not path: return []
    obj=read_json(path)
    if not isinstance(obj,dict) or not isinstance(obj.get('records'),list) or obj.get('license')!=LICENSE: raise ValueError('Expected prior OpenRest public JSON under CC BY 4.0')
    rows=[validate_record(r,previous=True) for r in obj['records']]
    if len({r['id'] for r in rows})!=len(rows) or len({r['observation_id'] for r in rows})!=len(rows): raise ValueError('Duplicate IDs in prior release')
    return rows

def prepare(zips,out,existing=None):
    old=load_previous(existing)
    if out.exists(): raise ValueError('Choose a NEW private review directory (avoid replacing decisions).')
    try: _prepare(zips,out,existing,old)
    except BaseException:
        shutil.rmtree(out,ignore_errors=True) # no half-built review folder after a failed import
        raise

def _prepare(zips,out,existing,old):
    legacy.prepare(zips,out)
    records=read_json(out/'private_records.json')
    for r in records: check_id(r['id'])
    if existing: write_json(out/'previous_public.json',{'license':LICENSE,'records':old})
    rows=[dict(id=r['id'],decision='pending',facility_id=r['id'],**{k:'' for k in CHECKS},review_note='') for r in records]
    legacy.write_csv(out/'review.csv',REVIEW_FIELDS,rows)
    sections=[]
    for r in records:
        rid=r['id']; e=lambda x:html.escape(str(x),quote=True)
        nearby=candidates(r,records); prior=candidates(r,old)
        # The photo paths are constructed from validated IDs, not user input.
        imgs=''.join(f'<a href="photos/{e(rid)}-{i}.jpg"><img src="photos/{e(rid)}-{i}.jpg" alt="Private survey photo {i}" loading="lazy"></a>' for i in range(1,1+len(r.get('photo_files',[])[:3])))
        details=''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k,v in r.items() if k not in ('photo_files','id'))
        try: validate_record(r); warning='Structural checks passed; manual review required.'
        except (ValueError,KeyError,TypeError,AttributeError) as err: warning='Not publishable as submitted: '+str(err)
        neartext=lambda a: ', '.join(f'{i} ({d} m)' for i,d in a) or 'none'
        sections.append(f'''<article data-id="{e(rid)}"><h2>{e(rid)}</h2><p><strong>{e(warning)}</strong></p><p>Nearby in this batch: {e(neartext(nearby))}<br>Nearby prior facilities: {e(neartext(prior))}</p><div class="photos">{imgs}</div><details open><summary>Observation / 観察記録</summary><dl>{details}</dl></details><label>Decision / 判定 <select data-key="decision"><option>pending</option><option>approved</option><option>rejected</option></select></label><label>Facility ID / 施設ID <input data-key="facility_id" value="{e(rid)}"></label><div class="checks">{''.join(f'<label><input type="checkbox" data-key="{k}"> {k.replace("_"," ")}</label>' for k in CHECKS)}</div><label>Private review note <textarea data-key="review_note"></textarea></label></article>''')
    template=(Path(__file__).parent/'review-template.html').read_text(encoding='utf-8')
    (out/'review.html').write_text(template.replace('<!-- RECORDS -->',''.join(sections)),encoding='utf-8')

def quality(rows):
    counts=Counter(r['facility_type'] for r in rows)
    n=len(rows); known={k:sum(r[k] not in (None,'unknown') for r in rows) for k in ATTRS+['capacity','seat_height_cm','condition','material','gps_accuracy_m']}
    dates=[r['observed_date'] for r in rows]
    return {'record_count':n,'facility_types':dict(sorted(counts.items())),'known_attribute_counts':known,'completeness_percent':{k:round(100*v/n,1) if n else None for k,v in known.items()},'first_observation_date':min(dates,default=None),'last_observation_date':max(dates,default=None),'gps_accuracy_over_20m':sum(r['gps_accuracy_m'] is not None and r['gps_accuracy_m']>20 for r in rows),'nearby_pair_count_within_15m':sum(distance(a,b)<=15 for i,a in enumerate(rows) for b in rows[i+1:]),'interpretation':'Nearby points may be distinct facilities. Completeness measures recorded attributes, not geographic coverage or accessibility certification.'}

def content_digest(rows): return hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def release(rows,out):
    if (out/'openrest.json').exists(): raise ValueError('Refusing to overwrite an existing dataset; choose a NEW release directory')
    rows=sorted(rows,key=lambda r:r['id'])
    if len({r['id'] for r in rows})!=len(rows) or len({r['observation_id'] for r in rows})!=len(rows): raise ValueError('Duplicate facility or observation IDs')
    if any(set(r)!=set(FIELDS) for r in rows): raise ValueError('Unexpected public fields')
    today=dt.datetime.now(JST).date().isoformat(); version=f'{today}.{content_digest(rows)[:12]}'
    late=[r['id'] for r in rows if r['observed_date']>today]
    if late: raise ValueError(f'{late[0]}: observation date is in the future; check the phone clock')
    out.mkdir(parents=True,exist_ok=True)
    meta={'title':'OpenRest Japan — approved public resting places','release_date':today,'release_version':version,'schema_version':'1.1','license':LICENSE,'attribution':'OpenRest Japan / Rashed Lab','record_count':len(rows),'records':rows}
    write_json(out/'openrest.json',meta)
    legacy.write_csv(out/'openrest.csv',FIELDS,rows)
    write_json(out/'openrest.geojson',{'type':'FeatureCollection','license':LICENSE,'features':[{'type':'Feature','id':r['id'],'geometry':{'type':'Point','coordinates':[r['longitude'],r['latitude']]},'properties':{k:v for k,v in r.items() if k not in {'latitude','longitude'}}} for r in rows]})
    write_json(out/'quality.json',quality(rows))
    manifest={'title':meta['title'],'version':version,'release_date':today,'schema_version':'1.1','license':LICENSE,'attribution':meta['attribution'],'record_count':len(rows),'geographic_scope':'Independently surveyed public resting places; Kobe pilot planned','spatial_reference':'WGS84 (EPSG:4326)','provenance':'Contributor field survey, consent and human review; latest accepted observation per facility','limitations':'Not exhaustive; no real-time occupancy, route guarantee, or accessibility certification. Unknown is not no. No private photos or notes.','files':{}}
    for name in ('openrest.json','openrest.csv','openrest.geojson','quality.json'):
        b=(out/name).read_bytes();manifest['files'][name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
    write_json(out/'release.json',manifest)
    print(f'{len(rows)} public facilities; version {version}; output {out}')

def publish(folder,out,existing=None):
    oldpath=folder/'previous_public.json'
    old=load_previous(existing or (oldpath if oldpath.exists() else None))
    if existing and oldpath.exists() and old!=load_previous(oldpath): raise ValueError('Prior release differs from reviewed snapshot; prepare a fresh batch')
    records={r['id']:r for r in read_json(folder/'private_records.json')}; reviews=legacy.read_csv(folder/'review.csv')
    ids=[r['id'] for r in reviews]
    if len(set(ids))!=len(ids) or set(ids)!=set(records): raise ValueError('Review CSV must contain exactly one row per imported observation')
    by_id={r['id']:r for r in old}; used={}; previous_obs={r['observation_id']:r['id'] for r in old}
    for rev in reviews:
        decision=rev['decision'].strip().lower(); rid=rev['id']
        if decision not in {'approved','pending','rejected'}: raise ValueError(f'{rid}: invalid decision')
        if decision!='approved': continue
        if any(rev.get(k,'').strip().lower()!='yes' for k in CHECKS): raise ValueError(f'{rid}: missing required review checks')
        fid=check_id(rev.get('facility_id','').strip()); r=validate_record(records[rid],fid)
        if any(not (folder/'photos'/f'{rid}-{i}.jpg').is_file() for i in range(1,1+len(records[rid]['photo_files']))): raise ValueError(f'{rid}: missing private evidence photo')
        if fid in used: raise ValueError(f'Multiple approved observations for {fid}; select one current record')
        if rid in previous_obs and previous_obs[rid]!=fid: raise ValueError(f'{rid}: previously assigned to a different facility')
        if fid!=rid and fid not in by_id: raise ValueError(f'{rid}: facility_id must be its own ID or a prior public facility ID')
        if fid in by_id and r['observed_date']<by_id[fid]['observed_date']: raise ValueError(f'{fid}: older observation cannot replace newer record')
        if fid in by_id and distance(r,by_id[fid])>50: raise ValueError(f'{fid}: relocation exceeds 50 m; verify identity and handle correction separately')
        used[fid]=rid; by_id[fid]=r
    release(list(by_id.values()),out)

def verify(folder):
    m=read_json(folder/'release.json'); rows=load_previous(folder/'openrest.json')
    for k in ('openrest.json','openrest.csv','openrest.geojson','quality.json'):
        b=(folder/k).read_bytes(); entry=m['files'][k]
        if entry['bytes']!=len(b) or entry['sha256']!=hashlib.sha256(b).hexdigest(): raise ValueError(f'Checksum mismatch: {k}')
    j=read_json(folder/'openrest.json'); g=read_json(folder/'openrest.geojson'); c=legacy.read_csv(folder/'openrest.csv')
    if any(set(r)!=set(FIELDS) for r in j['records']): raise ValueError('Unexpected JSON fields')
    if m['record_count']!=len(rows) or j['record_count']!=len(rows) or m['version']!=j['release_version'] or len(c)!=len(rows) or len(g['features'])!=len(rows): raise ValueError('Release metadata/count mismatch')
    if j['release_version']!=f"{j['release_date']}.{content_digest(j['records'])[:12]}" or m['release_date']!=j['release_date']: raise ValueError('Release version does not match its records')
    if any(r['observed_date']>j['release_date'] for r in rows): raise ValueError('Observation later than release')
    for r,cr,gr in zip(rows,c,g['features']):
        if set(cr)!=set(FIELDS) or any(cr[k]!=('' if r[k] is None else str(r[k])) for k in FIELDS): raise ValueError('CSV mismatch')
        if gr['geometry']!={'type':'Point','coordinates':[r['longitude'],r['latitude']]} or gr['id']!=r['id'] or gr['properties']!={k:v for k,v in r.items() if k not in ('latitude','longitude')}: raise ValueError('GeoJSON mismatch')
    if read_json(folder/'quality.json')!=quality(rows): raise ValueError('Quality report mismatch')
    print(f'PASS: {len(rows)} records; formats, quality and checksums agree')

def main():
    p=argparse.ArgumentParser(description=__doc__); s=p.add_subparsers(dest='cmd',required=True)
    a=s.add_parser('prepare');a.add_argument('--out',type=Path,required=True);a.add_argument('--existing',type=Path);a.add_argument('zips',type=Path,nargs='+')
    a=s.add_parser('publish');a.add_argument('--review',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--existing',type=Path)
    a=s.add_parser('verify');a.add_argument('folder',type=Path)
    a=s.add_parser('init-empty');a.add_argument('--out',type=Path,required=True)
    a=s.add_parser('approved-csv');a.add_argument('csv',type=Path);a.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.cmd=='prepare':prepare(args.zips,args.out,args.existing)
    elif args.cmd=='publish':publish(args.review,args.out,args.existing)
    elif args.cmd=='verify':verify(args.folder)
    elif args.cmd=='init-empty':release([],args.out)
    else:
        # Trusted administrator export only; SQL approval/consent and deduplication must already be complete.
        rows=legacy.read_csv(args.csv)
        for r in rows:r.setdefault('source','field_survey')
        release([validate_record(r,previous=True) for r in rows],args.out)
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,TypeError,AttributeError,legacy.zipfile.BadZipFile) as e:sys.exit(f'ERROR: {e}')
