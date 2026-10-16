#!/usr/bin/env python3
"""Recover Trap Door's original floor bindings, door atlas and closed raw mesh."""
from pathlib import Path
import base64,json,zlib
from PIL import Image
root=Path(__file__).resolve().parents[1]
scene=next(c for c in json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text())['cases'] if c['arena']==8)
floor=next(o for o in scene['initialObjects'] if o.get('mesh') and len(o['mesh']['vertices'])==81)
door=next(o for o in scene['initialObjects'] if o['type']==32769)
fields=['address','priority','callback','flags','sourceOffset','uv','strideLog2']
nodes=[]
for i in range(64):
 n=next(n for n in scene['drawList'] if n['address']==floor['address']+0x50+i*0x78)
 row,col=divmod(i,8);base=row*9+col
 nodes.append({k:n[k] for k in fields}|{'indices':[base,base+1,base+10,base+9]})
panels=[]
for i in range(2):
 n=next(n for n in scene['drawList'] if n['address']==door['address']+0x50+i*0x78)
 panels.append({k:n[k] for k in fields}|{'indices':list(range(i*4,i*4+4))})
data={'vertices':floor['mesh']['vertices'],'position':floor['mesh']['position'],'nodes':nodes,'doorVertices':door['mesh']['vertices'],'panels':panels}
(root/'outputs/browser/trap-arena-data.mjs').write_text('// Original427890 grid and421bc0 hinged panels; source indices retain native row order.\nexport const TRAP_ARENA='+json.dumps(data,separators=(',',':'))+';\n')
bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps']['8/playfield08.bmp']
source=zlib.decompress(base64.b64decode(bank['indicesZlibBase64']))
Image.frombytes('L',(256,len(source)//256),source).save(root/'outputs/browser/assets/native-playfield8.png')
print({'floorQuads':len(nodes),'panels':len(panels),'atlasBytes':len(source)})
