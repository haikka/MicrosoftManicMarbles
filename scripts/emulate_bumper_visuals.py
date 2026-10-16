#!/usr/bin/env python3
"""Execute original idle/width-pulse/height-pulse bumper callbacks and projections."""
from pathlib import Path
import json,hashlib,zlib,base64
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.raster_tables();h.u.mem_map(0x9000000,0x40000);fixture=json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text());scene=next(c for c in fixture['cases'] if c['arena']==1);mesh=next(o['mesh'] for o in scene['initialObjects'] if o['type']==4097);actor=0x202000;transform=0x204000;raw=0x205000;projected=0x206000;camera=0x20b000;h.w(0x4e0b3c,camera);h.w(camera+40,0x1e00000);h.call(0x420c30)
for i,value in enumerate(scene['camera']['matrix']):h.w(camera+56+i*4,value)
bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text());source=zlib.decompress(base64.b64decode(bank['bitmaps']['1/playfield01.bmp']['indicesZlibBase64']));h.u.mem_write(0x9000000,source);owner=next(o for o in scene['initialObjects'] if o['type']==4097);face_nodes=[next(n for n in scene['drawList'] if n['address']==owner['address']+0xf0+i*0x78) for i in range(8)]
def resolve(entry):
 code=bytes(h.u.mem_read(entry,5));return entry+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else entry
cases=[]
for start in [0,1,37,127]:
 for events in [{0:1},{0:2},{0:3,3:2,12:2},{0:2,4:1,12:1}]:
  h.u.mem_write(actor,b'\0'*0x600);h.u.mem_write(transform,b'\0'*0x100);h.w(actor+0x24,transform);h.w(actor+0x1c,0x43a360);h.w(transform,16);h.w(transform+4,raw);h.w(transform+8,projected)
  for i,value in enumerate(mesh['position']):h.w(transform+12+i*4,value)
  for i,vertex in enumerate(mesh['vertices']):
   for j,value in enumerate(vertex):h.w(raw+i*16+j*4,value)
  h.w(0x479f48,0);h.w(0x479f4c,0)
  for i,node in enumerate(face_nodes):
   address=actor+0xf0+i*0x78;h.w(address+8,node['priority']);h.w(address+0x14,0x9000000+node['sourceOffset']);h.w(address+0x68,node['strideLog2']);h.w(address+0x6c,0x43a570);h.w(address+0x70,node['flags']&0x7fffffff)
   for j,uv in enumerate(node['uv']):
    for k,value in enumerate(uv):h.w(address+0x18+j*8+k*4,value)
   h.call(0x4235f0,[address,0x479f48])
  rows=[]
  for step in range(24):
   tick=start+step;h.w(0x44b5a0,tick);h.w(0x4ed000,1 if step==0 else 0);h.w(actor+0x10,h.r(actor+0x10)|events.get(step,0));h.call(h.r(actor+0x1c),[actor]);rows.append({'tick':tick,'eventFlags':events.get(step,0),'flags':h.r(actor+0x10)&0xffffffff,'counter':h.r(actor+0x4b0),'callback':hex(resolve(h.r(actor+0x1c))),'vertices':[[h.r(raw+i*16+j*4) for j in range(4)] for i in range(16)],'projected':[[h.r(projected+i*16+j*4) for j in range(4)] for i in range(16)],'quads':[[[h.r(actor+0xf0+n*0x78+0x38+i*8+j*4) for j in range(2)] for i in range(4)] for n in range(8)]})
   if step in [0,1,4,8,9,10,13,16,20,23]:
    h.u.mem_write(0x4606f0,b'\0'*76800);h.call(0x423b90);pixels=bytes(h.u.mem_read(0x4606f0,76800));rows[-1]['raster']={'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()}
  cases.append({'startTick':start,'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'position':mesh['position'],'cameraMatrix':scene['camera']['matrix'],'initialVertices':mesh['vertices'],'faces':[[h.r(0x44fb30+i*16+j*4) for j in range(4)] for i in range(8)],'cases':cases}
for path in ['analysis/native_bumper_visuals.json','tests/fixtures/native-bumper-visuals.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'cases':len(cases),'callbacks':sum(len(c['rows']) for c in cases)})
