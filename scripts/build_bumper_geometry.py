#!/usr/bin/env python3
"""Recover original bumper face sources, UVs, indices and depth offsets."""
from pathlib import Path
import json,base64,zlib
from PIL import Image
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];frame=next(c for c in json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text())['cases'] if c['arena']==1);obj=next(o for o in frame['initialObjects'] if o['type']==4097);mesh=obj['mesh'];nodes=[];h=NativeHarness(root/'original/Mmarbles/App/marbles.mmb')
for node in frame['drawList']:
 b=node['binding']
 if b and mesh['projectedAddress']<=b['projectedAddress']<mesh['projectedAddress']+256:
  face=(node['address']-obj['address']-0xf0)//0x78;nodes.append({'face':face,'indices':b['indices'],'priorityOffset':h.r(0x44fbf0+face*4),**{k:node[k] for k in ['callback','flags','sourceOffset','uv','strideLog2']}})
assert len(nodes)==8;nodes.sort(key=lambda n:n['face']);(root/'outputs/browser/bumper-geometry-data.mjs').write_text('// Original43a580/43a360 face layout and playfield01 bitmap offsets.\nexport const BUMPER_FACES='+json.dumps(nodes,separators=(',',':'))+';\n');bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text());entry=bank['bitmaps']['1/playfield01.bmp'];raw=zlib.decompress(base64.b64decode(entry['indicesZlibBase64']));Image.frombytes('L',(entry['width'],entry['height']),raw).save(root/'outputs/browser/assets/native-playfield1.png');print({'faces':len(nodes)})
