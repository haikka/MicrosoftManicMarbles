#!/usr/bin/env python3
"""Compact native wave observations in already-recorded mixed-input full scenes."""
from pathlib import Path
from research_trace import trace_bytes
import json,hashlib
root=Path(__file__).resolve().parents[1];cases=[]
for arena in [1,5,8]:
 path=root/f'work/native-winner-scene{arena}.json';report=json.loads(trace_bytes(path));c=report['arenas'][0];rows=[]
 for r in c['rows']:
  nodes=[n for n in r['drawList'] if n['callback']=='0x41a6e0'];waves=[]
  for n in nodes:
   e=next(e for e in r['effects'] if e['address']==n['address']-0xf0);waves.append({'position':e['position'],'direction':e['direction'],'scale':e['age'],'color':n['brightness'],'priority':n['priority'],'removePending':bool(e['flags']&0x80000000)})
  rows.append({'tick':r['tick'],'waves':waves})
 cases.append({'arena':arena,'character':c['character'],'seed':c['initialSeed'],'roundCount':c['roundCount'],'traceSha256':hashlib.sha256(trace_bytes(path)).hexdigest(),'rows':rows})
(root/'tests/fixtures/native-scream-scenes.json').write_text(json.dumps({'scope':__doc__,'cases':cases},separators=(',',':'))+'\n');print({'updates':sum(len(c['rows']) for c in cases),'observations':sum(sum(len(r['waves']) for r in c['rows']) for c in cases)})
