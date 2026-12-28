#!/usr/bin/env python3
import argparse,csv,sys
from pathlib import Path
from rdflib import Graph
p=argparse.ArgumentParser(description='Run a local SELECT query against the OpenRest snapshot and vocabulary.')
p.add_argument('query',type=Path);p.add_argument('--data',type=Path,default=Path(__file__).resolve().parents[1]/'data/openrest.ttl');a=p.parse_args()
g=Graph().parse(Path(__file__).resolve().parents[1]/'ontology.ttl',format='turtle');g.parse(a.data,format='turtle')
r=g.query(a.query.read_text(encoding='utf-8'));w=csv.writer(sys.stdout);w.writerow(r.vars)
for row in r:w.writerow(['' if x is None else str(x) for x in row])
