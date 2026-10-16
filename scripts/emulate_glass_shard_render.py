#!/usr/bin/env python3
"""Original glass-chip constructor/flight/draw path, including inherited birth quad.

Only allocation is supplied. CRT RNG, mesh copy, transform/projection, depth-list
insertion/reprioritization and destination-palette raster instructions execute.
Parent masks/rectangles are controlled inputs, not a Windows runtime recording.
"""
from pathlib import Path
import json,hashlib,base64,zlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.raster_tables();h.u.mem_map(0x300000,0x100000);h.u.mem_map(0x9000000,0x40000);heap=0x300000;camera=0x20b000;parent=0x202000;rng=random.Random(6500)
scene=json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text())['cases'][0];node=next(n for n in scene['drawList'] if n['callback']=='0x41a530');matrix=scene['camera']['matrix']
bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps']['1/playfield01.bmp'];h.u.mem_write(0x9000000,zlib.decompress(base64.b64decode(bank['indicesZlibBase64'])))
shade=json.loads((root/'analysis/native_shade_palettes.json').read_text())['cases'][0];h.u.mem_write(0x4c31c0,bytes(shade['table']));h.w(0x4e0b3c,camera);h.w(camera+40,0x1e00000);h.call(0x420c30);h.w(0x4db350,-2424)
for i,v in enumerate(matrix):h.w(camera+56+i*4,v)
def allocate(u,a,size,data):
 global heap
 sp=u.reg_read(UC_X86_REG_ESP);n=h.r(sp+4);value=heap;heap+=(n+15)&~15;assert heap<0x400000;u.mem_write(value,b'\0'*n);u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EAX,value)
h.u.hook_add(UC_HOOK_CODE,allocate,begin=0x43be10,end=0x43be10)
background=bytes((i*37+29)%255 for i in range(76800))
def state(ptr):
 t=h.r(ptr+0x24);n=ptr+0x50
 return {'position':[h.r(t+12+i*4) for i in range(3)],'velocity':[h.r(ptr+0x28+i*4) for i in range(3)],'rotation':[h.r(t+24+i*4) for i in range(3)],'spin':h.r(ptr+0x10),'removePending':bool(h.r(ptr+0xc)&0x80000000),'visual':{'priority':h.r(n+8)&0xffffffff,'flags':h.r(n+0x70)&0xffffffff,'brightness':h.r(n+0x74),'sourceOffset':h.r(n+0x14)-0x9000000,'quad':[[h.r(n+0x38+i*8+j*4) for j in range(2)] for i in range(4)]}}
def raster(ptr):
 h.u.mem_write(0x4606f0,background);h.call(0x423b90);pixels=bytes(h.u.mem_read(0x4606f0,76800));return {'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()}
cases=[]
for normal in [0,0x400000,0x800000,0xc00000]:
 for brightness in [50,65,74,75]:
  for parity in [0,1]:
   heap=0x300000
   for a in [0x4bdc38,0x4bdc3c,0x479f48,0x479f4c]:h.w(a,0)
   position=[rng.randrange(-3*65536,3*65536),7*65536,0];frame=(rng.randrange(32768)&~1)|parity;seed=rng.randrange(0x100000000);h.actor(parent,{'position':position,'direction':[0,0,0],'speed':0});h.w(parent+0xfc,normal);h.w(parent+0xe0,0x44fc10);h.w(parent+0xe4,0x9000000+0x14020)
   for off,value in {0xb8:8,0xbc:0x41a530,0xc0:0,0xc4:brightness}.items():h.w(parent+off,value)
   for i,p in enumerate(node['uv']):
    for j,value in enumerate(p):h.w(parent+0x68+i*8+j*4,value)
   parent_quad=[[120,120],[155,121],[151,85],[119,86]]
   for i,p in enumerate(parent_quad):
    for j,value in enumerate(p):h.w(parent+0x88+i*8+j*4,value)
   h.w(0x4e146c,frame);h.w(0x44fe3c,seed);ptr=h.call(0x43b320,[parent]);birth=state(ptr);birth_raster=raster(ptr);rows=[]
   for tick in range(32):
    h.call(0x43b1f0,[ptr]);row={'state':state(ptr)}
    if tick in [0,1,3,7,11,15] or row['state']['removePending']:row['raster']=raster(ptr)
    rows.append(row)
    if row['state']['removePending']:break
   cases.append({'parent':position,'parentQuad':parent_quad,'normal':normal,'brightness':brightness,'frameRandom':frame,'seed':seed,'afterSeed':h.r(0x44fe3c)&0xffffffff,'birth':birth,'birthRaster':birth_raster,'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cameraMatrix':matrix,'uv':node['uv'],'cases':cases}
for path in ['analysis/native_glass_shard_render.json','tests/fixtures/native-glass-shard-render.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'births':len(cases),'updates':sum(len(c['rows']) for c in cases),'rasters':len(cases)+sum('raster' in r for c in cases for r in c['rows'])})
