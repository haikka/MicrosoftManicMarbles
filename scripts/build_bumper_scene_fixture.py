#!/usr/bin/env python3
"""Preserve native complete-scene bumper state and original per-bumper draw order."""
from pathlib import Path
import json,collections
root=Path(__file__).resolve().parents[1];cases=[];callbacks=collections.Counter()
for seed in [42,1996]:
 n=json.loads((root/f'work/native-bumper-scene-{seed}.json').read_text());c=n['arenas'][0];objects=[o for o in c['objects'] if o['type']==4097];rows=[]
 for row in c['rows']:
  visuals=[]
  for b,obj in zip(row['bumperVisuals'],objects):
   face_order=[(node['address']-obj['address']-0xf0)//0x78 for node in row['drawList'] if 0<=node['address']-obj['address']-0xf0<8*0x78 and (node['address']-obj['address']-0xf0)%0x78==0];assert len(face_order)==8;visuals.append({**b,'faceOrder':face_order});callbacks[b['callback']]+=1
  record={'tick':row['tick'],'mask':row['humanMask'],'bumperVisuals':visuals}
  if seed==1996 and row['tick']>=888:record['fallHandoff']={'seed':row['seed'],'camera':row['camera'],'actors':row['actors'],'glassShardCount':sum(e['type']==-1 for e in row.get('effects',[]))}
  rows.append(record)
 cases.append({'seed':seed,'roundCount':c['roundCount'],'character':c['character'],'rows':rows})
report={'scope':'Actual full native scene callbacks; sampled bumper geometry/flags/priority state only.','executableSha256':n['executable_sha256'],'cases':cases};(root/'tests/fixtures/native-bumper-scenes.json').write_text(json.dumps(report,separators=(',',':'))+'\n');(root/'analysis/native_bumper_scene_recovery.json').write_text(json.dumps({'scope':report['scope'],'executableSha256':report['executableSha256'],'updates':sum(len(c['rows']) for c in cases),'bumperObservations':sum(callbacks.values()),'callbacks':dict(callbacks)},indent=2)+'\n');print({'updates':sum(len(c['rows']) for c in cases),'callbacks':dict(callbacks)})
