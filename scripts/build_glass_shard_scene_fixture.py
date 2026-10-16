#!/usr/bin/env python3
"""Preserve chip geometry/depth from the previously recovered native Bumpers scenes."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1];cases=[]
for character in [5,2]:
 trace=json.loads((root/f'work/native-bumpers-arena{character}.json').read_text());scene=trace['arenas'][0];rows=[]
 for r in scene['rows']:
  shards=[]
  for e in r['effects']:
   if e['callback']!='0x401087':continue
   node=next(n for n in r['drawList'] if n['address']==e['address']+0x50)
   shards.append({'position':e['position'],'removePending':bool(e['flags']&0x80000000),'visual':{k:node[k] for k in ['priority','flags','brightness','quad']}|{'sourceOffset':node['source']-0x3000000}})
  rows.append({'tick':r['tick'],'mask':r['humanMask'],'shards':shards})
 cases.append({'character':character,'seed':scene['initialSeed'],'roundCount':scene['roundCount'],'rows':rows})
report={'scope':'Glass chip state/visuals from two complete original Bumpers mixed-input scenes, sampled after actual native manager callbacks. Native draw-list and stored quads, including inherited birth rectangles, are retained.','executableSha256':trace['executable_sha256'],'cases':cases}
(root/'tests/fixtures/native-glass-shard-scenes.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'updates':sum(len(c['rows']) for c in cases),'chipObservations':sum(len(r['shards']) for c in cases for r in c['rows'])})
