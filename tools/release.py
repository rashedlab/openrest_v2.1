#!/usr/bin/env python3
"""Build and check a synchronized release; never include private inputs or upload files."""
import argparse, hashlib, json, pathlib, shutil, subprocess, sys, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
DATA=ROOT/'openrest-dataset'; ONT=ROOT/'openrest-ontology'
DATA_FILES=('openrest.json','openrest.csv','openrest.geojson','quality.json','release.json')
RDF_FILES=('openrest.ttl','openrest.jsonld','openrest.rdf','manifest.json')
def run(*args):subprocess.run([sys.executable,*map(str,args)],check=True)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def check(data,rdf):
    run(DATA/'tools/dataset.py','verify',data)
    meta=read(data/'release.json');m=read(rdf/'manifest.json')
    if m['source_release']!=meta['version'] or m['facility_count']!=meta['record_count']:raise ValueError('Dataset/ontology release mismatch')
    for name in RDF_FILES[:-1]:
        b=(rdf/name).read_bytes();f=m['files'][name]
        if f['bytes']!=len(b) or f['sha256']!=hashlib.sha256(b).hexdigest():raise ValueError('RDF checksum mismatch: '+name)
    from rdflib import Graph, Namespace, RDF
    from rdflib.compare import isomorphic
    graphs=[Graph().parse(rdf/name,format=fmt) for name,fmt in zip(RDF_FILES[:-1],['turtle','json-ld','xml'])]
    if any(not isomorphic(graphs[0],g) for g in graphs[1:]):raise ValueError('RDF serialization mismatch')
    OR=Namespace('https://rashedlab.github.io/openrest-ontology/ontology.ttl#');rows=read(data/'openrest.json')['records'];g=graphs[0]
    ids={str(x) for x in g.objects(None,OR.facilityIdentifier)}
    if ids!={x['id'] for x in rows} or len(g)!=m['triple_count']:raise ValueError('RDF facility IDs/triple count mismatch')
    sys.path.insert(0,str(ONT/'tools'))
    from build import make
    if not isomorphic(g,make(read(data/'openrest.json'))):raise ValueError('RDF content does not match canonical data')
    print('PASS: canonical Dataset and RDF snapshot agree: '+meta['version'])
def build(review,out,existing,full):
    if out.exists():raise ValueError('Choose a NEW release directory')
    if not existing.is_file():raise ValueError('Previous canonical public JSON required (even initial empty release)')
    # Publishing from an explicitly reviewed batch that includes the same prior release prevents silent data loss.
    if not (review/'previous_public.json').is_file():raise ValueError('Prepare review with --existing <canonical openrest.json> before publication')
    with tempfile.TemporaryDirectory() as tmp:
        base=pathlib.Path(tmp);data=base/'openrest-dataset/data';rdf=base/'openrest-ontology/data'
        run(DATA/'tools/dataset.py','publish','--review',review,'--existing',existing,'--out',data)
        args=[ONT/'tools/build.py',data/'openrest.json','--out',rdf]
        if full:args.append('--shacl')
        run(*args);check(data,rdf)
        # Only public outputs are copied to a new release bundle; no input files.
        out.mkdir(parents=True);shutil.copytree(base/'openrest-dataset',out/'openrest-dataset');shutil.copytree(base/'openrest-ontology',out/'openrest-ontology')
    print('Release staged: copy these public files into the corresponding repositories. Map reads Dataset directly.')
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    v=sub.add_parser('verify');v.add_argument('--dataset',type=pathlib.Path,default=DATA/'data');v.add_argument('--ontology',type=pathlib.Path,default=ONT/'data')
    b=sub.add_parser('build');b.add_argument('--review',type=pathlib.Path,required=True);b.add_argument('--existing',type=pathlib.Path,default=DATA/'data/openrest.json');b.add_argument('--out',type=pathlib.Path,required=True);b.add_argument('--local-only',action='store_true',help='Skip independent pySHACL, run local checks only')
    a=p.parse_args()
    if a.cmd=='verify':
        check(a.dataset,a.ontology)
        if (a.dataset/'seed-candidates.json').is_file():run(DATA/'tools/candidates.py','verify',a.dataset)
    else:build(a.review,a.out,a.existing,not a.local_only)
if __name__=='__main__':
    try:main()
    except Exception as e:sys.exit('ERROR: '+str(e))
