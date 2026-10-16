#!/usr/bin/env python3
"""Recover native Bumpers floor grid, glass sources and adjacent shade lookup bytes."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1];frame=json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text())['cases'][0];floor=next(o for o in frame['initialObjects'] if o.get('mesh') and len(o['mesh']['vertices'])==81);mesh=floor['mesh'];nodes=[]
for n in frame['drawList']:
 b=n['binding']
 if b and b['kind']=='gridQuad' and mesh['projectedAddress']<=b['projectedAddress']<mesh['projectedAddress']+81*16:
  base=(b['projectedAddress']-mesh['projectedAddress'])//16;nodes.append({k:n[k] for k in ['address','priority','callback','flags','sourceOffset','uv','strideLog2']}|{'indices':[i+base for i in b['indices']]})
glass=[]
for n in frame['drawList']:
 owner=next((o for o in frame['initialObjects'] if o['type']==4098 and n['address']==o['address']+0x50),None)
 if owner:glass.append({'position':owner['mesh']['position'],'normal':0x400000,**{k:n[k] for k in ['address','priority','callback','flags','uv','strideLog2']},'sourceOffset':0x14020})
assert len(nodes)==64 and len(glass)==8;data={'vertices':mesh['vertices'],'position':mesh['position'],'nodes':nodes,'glass':glass};(root/'outputs/browser/bumpers-arena-data.mjs').write_text('// Original4270e0 floor and439820/43b020 north glass bindings.\nexport const BUMPERS_ARENA='+json.dumps(data,separators=(',',':'))+';\n');tail=json.loads((root/'tests/fixtures/native-glass-visuals.json').read_text())['shadeTail'];(root/'outputs/browser/glass-shade-data.mjs').write_text('// Original initialized memory following65 shade rows; needed by strong glass flashes.\nexport const GLASS_SHADE_TAIL='+json.dumps(tail,separators=(',',':'))+';\n');print({'floorNodes':len(nodes),'glassNodes':len(glass),'tailBytes':len(tail)})
