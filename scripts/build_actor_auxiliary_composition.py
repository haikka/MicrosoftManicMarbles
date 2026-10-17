#!/usr/bin/env python3
"""Original raster replay of arena, actors, shadows and recovered auxiliary layers.

Unmodified original draw-list/raster callbacks replay recorded native nodes. Other
projectiles, trails, chips and effect layers are excluded from this component
reference. This does not establish complete-game or arbitrary global tie parity.
"""
from pathlib import Path
from research_trace import trace_bytes
import json,hashlib,zlib,base64
from replay_scene_nodes import SceneNodeReplay
root=Path(__file__).resolve().parents[1];cases=[]
for arena in [1,5,8]:
 path=root/f'work/native-winner-scene{arena}.json';report=json.loads(trace_bytes(path));c=report['arenas'][0];replay=SceneNodeReplay(root,c,json.loads((root/f"work/native-bitmapbank{c['character']}.json").read_text()));initial={n['address'] for n in c['initialDrawList']};actors=[o for o in c['objects'] if o['type'] in [0,2,5,8]];actor_nodes={o['address']+off for o in actors for off in [0x50,0x1c0,0x260,0x300,0x3a0,0x448]};selected_actors={o['address']+off for o in actors for off in [0x50,0x1c0,0x448]};selected_actors.update(o['address']+0x260 for o in actors if o['type']==5);rows=[]
 for r in c['rows']:
  if r['tick'] not in [60,80,100,120,160,200,240,300,400,548,560]:continue
  selected=[n for n in r['drawList'] if n['address'] in selected_actors or n['address']in initial and n['address']not in actor_nodes and n['binding']]
  raw=replay.render(selected,r['tick']);rows.append({'tick':r['tick'],'outputZlibBase64':base64.b64encode(zlib.compress(raw,9)).decode(),'indexSha256':hashlib.sha256(raw).hexdigest()})
 cases.append({'arena':arena,'character':c['character'],'seed':c['initialSeed'],'roundCount':c['roundCount'],'traceSha256':hashlib.sha256(trace_bytes(path)).hexdigest(),'samples':rows})
(root/'tests/fixtures/native-actor-auxiliary-compositions.json').write_text(json.dumps({'scope':__doc__,'cases':cases},separators=(',',':'))+'\n');print({'cases':len(cases),'rasters':sum(len(c['samples']) for c in cases)})
