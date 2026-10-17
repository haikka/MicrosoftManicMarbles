#!/usr/bin/env python3
"""Extract flight-only spit/milk draw nodes from existing complete native traces."""
from pathlib import Path
import json,base64,zlib,hashlib
from replay_scene_nodes import SceneNodeReplay
root=Path(__file__).resolve().parents[1];cases=[];observations=0
for path in ['native-bumpers-arena5','native-bumpers-arena2','native-trap-arena5','native-trap-arena2','native-corners-1996','native-corners-42']:
 s=json.loads((root/f'work/{path}.json').read_text())['arenas'][0];rows=[];replay=None;shadows={o['address']+0x448 for o in s['objects'] if o['type'] in [0,2,5,8]}
 for r in s['rows']:
  effects=[]
  for e in r.get('effects',[]):
   if e['callback'] not in ['0x4014f6','0x4017cb','0x401ed8']:continue
   node=next((n for n in r['drawList'] if n['address']==e['address']+0xf0),None)
   if node:effects.append({'kind':{258:'spit',444:'milk',446:'bubble'}[e['type']],'position':e['position'],'age':e['age'],'quad':node['quad'],'flags':node['flags'],'priority':node['priority']});observations+=1
  row={'tick':r['tick'],'mask':r['humanMask'],'projectiles':effects}
  if effects and 'render' in r:
   if replay is None:replay=SceneNodeReplay(root,s,json.loads((root/f"work/native-bitmapbank{s['character']}.json").read_text()))
   old=set(r['arenaDrawList']);raw=replay.render([n for n in r['drawList'] if n['address'] in old],r['tick']);assert hashlib.sha256(raw).hexdigest()==r['render']['indexSha256']
   chips={e['address']+0x50 for e in r.get('effects',[]) if e['callback']=='0x401087'};shots={e['address']+0xf0 for e in r.get('effects',[]) if e['callback'] in ['0x4014f6','0x4017cb','0x401ed8']};selected=old|chips|shadows|shots;raw=replay.render([n for n in r['drawList'] if n['address'] in selected],r['tick']);row['raster']={'outputZlibBase64':base64.b64encode(zlib.compress(raw,9)).decode(),'indexSha256':hashlib.sha256(raw).hexdigest()}
  rows.append(row)
 cases.append({'arena':s['arena'],'character':s['character'],'seed':s['initialSeed'],'roundCount':s['roundCount'],'rows':rows})
report={'scope':__doc__,'cases':cases,'observations':observations};(root/'tests/fixtures/native-planar-projectile-scenes.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'cases':len(cases),'observations':observations,'compositions':sum(sum('raster' in r for r in c['rows']) for c in cases)})
