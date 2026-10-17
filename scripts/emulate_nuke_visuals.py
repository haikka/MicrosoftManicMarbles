#!/usr/bin/env python3
"""Actual nuke constructor, flight mesh/bindings and draw callbacks.

Allocation, debug/sound sinks and playfield bitmap pointer are supplied. Geometry,
projection, face culling, drawing and movement execute original instructions.
Flight samples avoid impact; complete-scene impact scheduling is separate.
"""
from pathlib import Path
import json,hashlib,base64,zlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];h=NativeHarness(root/'original/Mmarbles/App/marbles.mmb');h.trig();h.raster_tables();h.u.mem_map(0x300000,0x100000);h.u.mem_map(0x9000000,0x40000);heap=0x300000;camera=0x20b000
projection=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps'];shades=json.loads((root/'analysis/native_shade_palettes.json').read_text())['cases'];h.w(0x4e0b3c,camera);h.w(camera+40,projection['focal']);h.call(0x420c30);h.w(0x451960,0x4606f0);h.call(0x427e40)
for cell in range(324):h.w(0x4db358+44*cell,0x428710)
def finish(u,sp,pop,value=0):u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
def boundaries(u,a,size,data):
 global heap
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x43be10:
  n=h.r(sp+4);value=heap;heap+=(n+15)&~15;assert heap<0x400000;u.mem_write(value,b'\0'*n);finish(u,sp,0,value)
 elif a==0x426e80:finish(u,sp,0,0x9000000)
 else:finish(u,sp,{0x41d4f0:4,0x42d530:4}[a])
for a in [0x43be10,0x426e80,0x41d4f0,0x42d530]:h.u.hook_add(UC_HOOK_CODE,boundaries,begin=a,end=a)
background=bytes((i*37+29)%255 for i in range(76800));cases=[]
def snapshot(ptr):
 t=h.r(ptr+0x24);base=h.r(ptr+0x1c4);nodes=[]
 for i in range(33):
  a=base+i*0x78;nodes.append({'priority':h.r(a+8)&0xffffffff,'flags':h.r(a+0x70)&0xffffffff,'sourceOffset':h.r(a+0x14)-(0x4bdc00 if i<32 else 0x9000000),'quad':[[h.r(a+0x38+j*8+k*4) for k in range(2)] for j in range(4)]})
 return {'position':[h.r(t+12+j*4) for j in range(3)],'amplitude':h.r(ptr+0x3c),'vertices':[[h.r(h.r(t+4)+j*16+k*4) for k in range(4)] for j in range(35)],'projected':[[h.r(h.r(t+8)+j*16+k*4) for k in range(4)] for j in range(35)],'nodes':nodes}
for arena in [1,5,8]:
 shade=next(c for c in shades if c['arena']==arena);h.u.mem_write(0x4c31c0,bytes(shade['table']));source=zlib.decompress(base64.b64decode(bank[f'{arena}/playfield0{arena}.bmp']['indicesZlibBase64']));h.u.mem_write(0x9000000,source);h.call(0x4123c0,[arena])
 for pose in [0,1,2]:
  for i,v in enumerate(projection['cases'][pose]['matrix']):h.w(camera+56+i*4,v)
  heap=0x300000
  for a in [0x4bdc38,0x4bdc3c,0x479f48,0x479f4c]:h.w(a,0)
  ptr=h.call(0x436640);birth=snapshot(ptr);colors=list(h.u.mem_read(0x4bdc00,34));rows=[]
  for tick in range(3900,3932):
   h.w(0x44b5a0,tick);before=snapshot(ptr);h.call(0x436290,[ptr]);row={'tick':tick,'before':before,'expected':snapshot(ptr)}
   if tick%4==0:
    h.u.mem_write(0x4606f0,background);h.call(0x423b90);pixels=bytes(h.u.mem_read(0x4606f0,76800));row['raster']={'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()}
   rows.append(row)
  cases.append({'arena':arena,'matrix':projection['cases'][pose]['matrix'],'birth':birth,'colors':colors,'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256((root/'original/Mmarbles/App/marbles.mmb').read_bytes()).hexdigest(),'indices':[[h.r(0x44e2f8+i*16+j*4) for j in range(4)] for i in range(32)],'cases':cases}
(root/'tests/fixtures/native-nuke-visuals.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
summary={'scope':__doc__,'executableSha256':report['executableSha256'],'constructors':len(cases),'flightUpdates':sum(len(c['rows']) for c in cases),'rasters':sum(sum('raster' in r for r in c['rows']) for c in cases),'fixtureSha256':hashlib.sha256((root/'tests/fixtures/native-nuke-visuals.json').read_bytes()).hexdigest()}
(root/'analysis/native_nuke_visuals.json').write_text(json.dumps(summary,indent=2)+'\n')
print({'constructors':len(cases),'flights':sum(len(c['rows']) for c in cases),'rasters':sum(sum('raster' in r for r in c['rows']) for c in cases)})
