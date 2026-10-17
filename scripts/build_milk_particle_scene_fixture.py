#!/usr/bin/env python3
"""Milk droplets in complete mixed-input native scene executions.

Reuses original winner-scene traces and their input fixtures. Records absence as
well as every observed droplet; original draw bindings retain projected points.
"""
from pathlib import Path
from research_trace import trace_bytes
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];h=NativeHarness(root/'original/Mmarbles/App/marbles.mmb');targets={};cases=[]
for arena in [1,5,8]:
 path=root/f'work/native-winner-scene{arena}.json';report=json.loads(trace_bytes(path));c=report['arenas'][0];rows=[]
 for r in c['rows']:
  particles=[];nodes={n['address']:n for n in r['drawList']}
  for e in r['effects']:
   cb=int(e['callback'],16)
   if cb not in targets:
    code=bytes(h.u.mem_read(cb,5));targets[cb]=cb+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else cb
   if targets[cb]!=0x434de0:continue
   n=nodes[e['address']+0xf0];particles.append({'position':e['position'],'direction':e['direction'],'age':e['age'],'removePending':bool(e['flags']&0x80000000),'priority':n['priority'],'quad':n['quad'],'scale':n['scale'],'flags':n['flags'],'sourceOffset':(n['source']-0x3000000)%0x40000,'projected':n['binding']['projectedPoints']})
  rows.append({'tick':r['tick'],'particles':particles})
 cases.append({'arena':arena,'character':c['character'],'seed':c['initialSeed'],'roundCount':c['roundCount'],'traceSha256':hashlib.sha256(trace_bytes(path)).hexdigest(),'rows':rows})
(root/'tests/fixtures/native-milk-particle-scenes.json').write_text(json.dumps({'scope':__doc__,'cases':cases},separators=(',',':'))+'\n');print({'updates':sum(len(c['rows']) for c in cases),'particles':sum(sum(len(r['particles']) for r in c['rows']) for c in cases)})
