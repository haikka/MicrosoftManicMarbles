#!/usr/bin/env python3
"""Replay actual native scene draw nodes through original raster callbacks.

Checks arena-only replay against the earlier live original framebuffer, then
adds the original chip nodes in their saved native traversal order. This is
draw-node replay, not a fresh coupled manager run or Windows runtime trace.
"""
from pathlib import Path
import json,base64,zlib,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];h=NativeHarness(root/'original/Mmarbles/App/marbles.mmb');h.raster_tables();h.u.mem_map(0x300000,0x20000);h.u.mem_map(0x9000000,0x40000)
bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps']['1/playfield01.bmp'];h.u.mem_write(0x9000000,zlib.decompress(base64.b64decode(bank['indicesZlibBase64'])))
shade=json.loads((root/'analysis/native_shade_palettes.json').read_text())['cases'][0];h.u.mem_write(0x4c31c0,bytes(shade['table']))
fixture_path=root/'tests/fixtures/native-glass-shard-scenes.json';fixture=json.loads(fixture_path.read_text());checked=0;samples=0
def replay(nodes):
 for i,n in enumerate(nodes):
  a=0x300000+i*0x78;h.u.mem_write(a,b'\0'*0x78)
  for off,value in {0:a+0x78 if i+1<len(nodes) else 0,8:n['priority'],0xc:n['scale'][0],0x10:n['scale'][1],0x14:n['source']-0x3000000+0x9000000,0x68:n['strideLog2'],0x6c:int(n['callback'],16),0x70:n['flags'],0x74:n['brightness']}.items():h.w(a+off,value)
  for field,offset in [('uv',0x18),('quad',0x38)]:
   for j,p in enumerate(n[field]):
    for k,v in enumerate(p):h.w(a+offset+j*8+k*4,v)
 h.w(0x479f48,0x300000 if nodes else 0);h.u.mem_write(0x4606f0,b'\0'*76800);h.call(0x423b90);return bytes(h.u.mem_read(0x4606f0,76800))
for c in fixture['cases']:
 scene=json.loads((root/f"work/native-bumpers-arena{c['character']}.json").read_text())['arenas'][0];addresses=set()
 for o in scene['objects']:
  if o.get('mesh') and len(o['mesh']['vertices'])==81:addresses.update(o['address']+0x50+i*0x78 for i in range(64))
  if o['type']==4098:addresses.add(o['address']+0x50)
  if o['type']==4097:addresses.update(o['address']+0xf0+i*0x78 for i in range(8))
 assert len(addresses)==88
 previous=set()
 for r,saved in zip(scene['rows'],c['rows']):
  chips={e['address']+0x50 for e in r['effects'] if e['callback']=='0x401087'};birth=bool(chips-previous);previous=chips
  if 'render' not in r and not birth:continue
  arena=[n for n in r['drawList'] if n['address'] in addresses]
  if 'render' in r:
   assert hashlib.sha256(replay(arena)).hexdigest()==r['render']['indexSha256'];checked+=1
  pixels=replay([n for n in r['drawList'] if n['address'] in addresses|chips]);saved['raster']={'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()};samples+=1
fixture['compositionScope']=__doc__;fixture_path.write_text(json.dumps(fixture,separators=(',',':'))+'\n');print({'previousLiveFramesVerified':checked,'arenaChipSamples':samples})
