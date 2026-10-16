#!/usr/bin/env python3
"""Build live 4 Corners geometry from original constructor/binding snapshots."""
from pathlib import Path
import json,base64,zlib
from PIL import Image
root=Path(__file__).resolve().parents[1];frame=next(c for c in json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text())['cases'] if c['arena']==5);bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text());objects=[]
for obj in frame['initialObjects']:
 mesh=obj.get('mesh')
 if not mesh or obj['type'] in [0,2,5,8]:continue
 nodes=[]
 for node in frame['drawList']:
  b=node['binding']
  if b and mesh['projectedAddress']<=b['projectedAddress']<mesh['projectedAddress']+len(mesh['vertices'])*16:
   base=(b['projectedAddress']-mesh['projectedAddress'])//16;indices=[i+base for i in b['indices']];nodes.append({k:node[k] for k in ['address','priority','callback','flags','sourceOffset','uv','quad','strideLog2']}|{'indices':indices})
 objects.append({'address':obj['address'],'position':mesh['position'],'vertices':mesh['vertices'],'nodes':nodes})
assert len(objects)==6 and len(objects[0]['nodes'])==64 and all(len(o['nodes'])==4 for o in objects[1:]);(root/'outputs/browser/corners-geometry-data.mjs').write_text('// Original constructor meshes, UVs, fixed floor priorities and node bindings.\nexport const CORNERS_GEOMETRY='+json.dumps(objects,separators=(',',':'))+';\n');ids={n['address'] for o in objects for n in o['nodes']};initial=json.loads((root/'work/native-platform-rise.json').read_text())['arenas'][0]['initialDrawList'];initial=[n for n in initial if n['address'] in ids];assert len(initial)==84
with (root/'outputs/browser/corners-geometry-data.mjs').open('a') as file:file.write('export const CORNERS_INITIAL_ORDER='+json.dumps(initial,separators=(',',':'))+';\n')
entry=bank['bitmaps']['5/playfield05.bmp'];raw=zlib.decompress(base64.b64decode(entry['indicesZlibBase64']));Image.frombytes('L',(entry['width'],entry['height']),raw).save(root/'outputs/browser/assets/native-playfield5.png')
cases=[]
for name in ['native-platform-rise','native-corners-42','native-corners-1996']:
 trace=json.loads((root/f'work/{name}.json').read_text());case=trace['arenas'][0];samples=[]
 for row in case['rows']:
  if 'render' not in row:continue
  addresses=set(row['arenaDrawList']);samples.append({'tick':row['tick'],'camera':row['camera'],'nodes':[{k:n[k] for k in ['address','priority','flags','source','callback','quad','uv','scale','strideLog2']} for n in row['drawList'] if n['address'] in addresses],'meshes':row['objectMeshes'],'indexSha256':row['render']['indexSha256'],'outputZlibBase64':base64.b64encode(zlib.compress(Path(row['render']['indexPath']).read_bytes(),9)).decode()})
 cases.append({'seed':case['initialSeed'],'roundCount':case['roundCount'],'character':case['character'],'inputMasks':[r['humanMask'] for r in case['rows']],'samples':samples})
fixture={'executableSha256':trace['executable_sha256'],'scope':'Actual original arena-only draw-list traversal; actor nodes temporarily omitted for raster, restored before next update. Original scene simulation and geometry callbacks execute.','cases':cases};(root/'tests/fixtures/native-corners-arena.json').write_text(json.dumps(fixture,separators=(',',':'))+'\n');print({'objects':len(objects),'nodes':sum(len(o['nodes']) for o in objects),'samples':sum(len(c['samples']) for c in cases),'sceneUpdates':sum(len(c['inputMasks']) for c in cases)})
