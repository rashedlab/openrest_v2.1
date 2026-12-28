#!/usr/bin/env python3
"""Measure selective accuracy against independently human-labeled private ground truth."""
import argparse,csv,json,sys
from pathlib import Path
from openrest_ai import FIELDS,valid,unknown,read,dump

def evaluate(suggestions,truth):
    pred={r['id']:r['suggestions'] for r in suggestions['records']}; totals={k:{'labeled':0,'answered':0,'correct':0,'abstained':0,'conflicts':0} for k in FIELDS};seen=set()
    for r in truth:
        rid,k=r['id'],r['field'];raw=r['value']
        if rid not in pred or k not in FIELDS or (rid,k) in seen:raise ValueError('Unknown or duplicate label')
        seen.add((rid,k))
        v=(None if raw=='' or raw=='unknown' else int(raw)) if k=='capacity' else raw
        if not valid(k,v):raise ValueError('Invalid ground truth value')
        if v==unknown(k):continue # no independent label, no accuracy claim
        t=totals[k];t['labeled']+=1;p=pred[rid][k];pv=p['value'];t['conflicts']+=int(p['status']=='conflicting_views')
        if pv==unknown(k):t['abstained']+=1
        else:t['answered']+=1;t['correct']+=int(pv==v)
    for t in totals.values():
        t['coverage']=t['answered']/t['labeled'] if t['labeled'] else None
        t['selective_accuracy']=t['correct']/t['answered'] if t['answered'] else None
        t['overall_correct_fraction']=t['correct']/t['labeled'] if t['labeled'] else None
    return {'fields':totals,'note':'Exact match on independently verified known labels. Unknown ground truth excluded; no claim about accessibility, population coverage or model calibration.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('suggestions',type=Path);p.add_argument('truth',type=Path);p.add_argument('--out',required=True,type=Path);a=p.parse_args()
    if a.out.exists():raise ValueError('Choose new report path')
    with a.truth.open(encoding='utf-8-sig',newline='') as f: result=evaluate(read(a.suggestions),list(csv.DictReader(f)))
    dump(a.out,result);print(json.dumps(result,indent=2))
if __name__=='__main__':
    try:main()
    except (ValueError,KeyError,OSError,TypeError) as e:sys.exit('ERROR: '+str(e))
