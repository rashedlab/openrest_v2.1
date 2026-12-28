#!/usr/bin/env python3
"""Import Aizuwakamatsu park benches and rest areas (CC BY open data) as UNVERIFIED survey targets.

Accepts the official CSV downloads unchanged, or the reduced copies in sources/.
Benches:    https://data.data4citizen.jp/dataset/10060049
Rest areas: https://data.data4citizen.jp/dataset/10060042
"""
import argparse, datetime as dt, math, sys
from pathlib import Path
import candidates, legacy_publish as legacy

ROOT=Path(__file__).resolve().parents[1]
LICENSE='http://www.opendefinition.org/licenses/cc-by'  # exactly what the portal links to; it states CC BY without a version
PORTAL='https://data.data4citizen.jp/dataset/'
ATTRIBUTION='tm3594 / DATA for CITIZEN (Aizuwakamatsu City), CC BY; converted by OpenRest Japan'
BOUNDS=(37.30,139.75,37.65,140.10)  # generous box around Aizuwakamatsu City, catches swapped or mistyped coordinates
BACKREST={'有り':'yes','無し':'no'}
MATERIAL={'木製':'wood','金属製':'metal','コンクリート':'stone','プラスチック':'plastic'}
COLOR={'青':'blue','黄':'yellow','緑':'green','赤':'red','茶':'brown'}

def lookup(table,value,what,n):
    value=(value or '').strip()
    if value in ('','指定無し','不明'): return 'unknown'
    if value not in table: raise ValueError(f'row {n}: unrecognised {what} {value!r}; extend the mapping instead of guessing')
    return table[value]

def convert(rows,kind,checked,first_row=1):
    out=[]; bench=kind=='bench'; dataset='10060049' if bench else '10060042'
    for n,r in enumerate(rows,first_row):
        park=(r.get('ParkName') or '').strip()
        if not park: raise ValueError(f'row {n}: missing ParkName')
        try: lat,lon=float(r['Latitude']),float(r['Longitude'])
        except (KeyError,TypeError,ValueError): raise ValueError(f'row {n}: invalid position')
        s,w,no,e=BOUNDS
        if not (math.isfinite(lat) and math.isfinite(lon) and s<=lat<=no and w<=lon<=e): raise ValueError(f'row {n}: position outside Aizuwakamatsu')
        category,_,name=park.rpartition(' '); url=PORTAL+dataset
        c=dict(id=f'AIZU-{"B" if bench else "S"}{n:03d}',
               name_en=f'{name} · {"bench" if bench else "park rest area"} {n}',name_ja=f'{name}・{"ベンチ" if bench else "休憩所"} {n}',
               facility_type_hint='bench' if bench else 'shelter',municipality='Aizuwakamatsu, Fukushima, Japan',
               location_hint=park,latitude=lat,longitude=lon,coordinate_precision='source_survey_point',coordinate_source=url,coordinate_license=LICENSE,
               source_url=url,source_type='municipal_open_data',source_checked_date=checked,status=candidates.STATUS,
               reuse_note='Third-party field survey, dataset last updated January 2020. Current existence, access and condition not checked by OpenRest.',
               source_row=n)
        if bench:
            c['source_attributes']={'backrest':lookup(BACKREST,r.get('Backrest'),'Backrest',n),'material':lookup(MATERIAL,r.get('Material'),'Material',n)}
            c['source_color']=lookup(COLOR,r.get('Color'),'Color',n)
        out.append(c)
    return out

def build(benches,rests,checked,total=None):
    b=legacy.read_csv(benches); s=legacy.read_csv(rests)
    if not b or not s: raise ValueError('Empty source CSV')
    if total is not None and total<len(b): raise ValueError('--bench-total is smaller than the number of rows supplied')
    return {'schema_version':'1.0','title':'OpenRest survey targets — Aizuwakamatsu park benches and rest areas (third-party open data)',
            'notice':candidates.NOTICE,'license':LICENSE,'attribution':ATTRIBUTION,'source_url':PORTAL+'10060049',
            'sources':[{'title':'会津若松市内公園内ベンチ設置状況','url':PORTAL+'10060049','rows_imported':len(b),'rows_in_source':total or len(b)},
                       {'title':'会津若松市内公園内休憩所など設置状況','url':PORTAL+'10060042','rows_imported':len(s),'rows_in_source':len(s)}],
            'license_note':'Creative Commons Attribution (CC BY); the source page does not state a version.','changes':'Attribute values mapped to the OpenRest vocabulary (concrete → stone). Phone, operator and photo links omitted.',
            'candidate_count':0,'candidates':convert(b,'bench',checked)+convert(s,'rest',checked)}

def main():
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--benches',type=Path,default=ROOT/'sources/aizuwakamatsu-park-benches.csv'); p.add_argument('--rest-areas',type=Path,default=ROOT/'sources/aizuwakamatsu-park-rest-areas.csv')
    p.add_argument('--bench-total',type=int,help='Rows in the full source file, when --benches is only its first part')
    p.add_argument('--checked',default=dt.date.today().isoformat()); p.add_argument('--out',type=Path,default=ROOT/'data/municipal-candidates.json'); a=p.parse_args()
    dt.date.fromisoformat(a.checked); doc=build(a.benches,a.rest_areas,a.checked,a.bench_total); candidates.write(doc,a.out)
    print(f'{doc["candidate_count"]} unverified CC BY candidates → {a.out}')
if __name__=='__main__':
    try: main()
    except (ValueError,KeyError,OSError) as e: sys.exit(f'ERROR: {e}')
