#!/usr/bin/env python3
"""Original433fd0 sonic-wave constructor/433d00 movement/41a6e0 line raster.

Allocation and debug sink are supplied. Camera/floor and an empty collision list
are controlled; geometry, projection, normalization, colors and raster execute
original instructions. This measures visual waves, not sonic attack force.
"""
from pathlib import Path
import json,hashlib,base64,zlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.raster_tables();h.u.mem_map(0x300000,0x100000);heap=0x300000;camera=0x20b000
projection=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());h.w(0x4e0b3c,camera);h.w(camera+40,projection['focal']);h.call(0x420c30);h.w(0x451960,0x4606f0);h.call(0x427e40)
for cell in range(324):h.w(0x4db358+44*cell,0x428710)
def hook(u,a,size,data):
 global heap
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x43be10:
  n=h.r(sp+4);value=heap;heap+=(n+15)&~15;assert heap<0x400000;u.mem_write(value,b'\0'*n);pop=0
 else:value=0;pop=4
 u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
for a in [0x43be10,0x41d4f0]:h.u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
def snap(ptr):
 t=h.r(ptr+0x24);return {'position':[h.r(t+12+i*4) for i in range(3)],'rotation':[h.r(t+24+i*4) for i in range(3)],'scale':h.r(ptr+0x10),'color':h.r(ptr+0x164),'removePending':bool(h.r(ptr+0xc)&0x80000000),'priority':h.r(ptr+0xf8)&0xffffffff,'speed':h.r(ptr+0x1a8),'direction':[h.r(ptr+0x19c+i*4) for i in range(3)],'vertices':[[h.r(h.r(t+4)+i*16+j*4) for j in range(4)] for i in range(8)],'projected':[[h.r(h.r(t+8)+i*16+j*4) for j in range(4)] for i in range(8)]}
cases=[];background=bytes((i*37+29)%255 for i in range(76800))
for pose in range(3):
 for angle in [0,0x200000,0x400000,0x900000,0xc00000,0xf00000]:
  heap=0x300000
  for a in [0x4bdc38,0x4bdc3c,0x479f48,0x479f4c]:h.w(a,0)
  for i,v in enumerate(projection['cases'][pose]['matrix']):h.w(camera+56+i*4,v)
  position=[(pose-1)*65536,-2*65536,pose*32768];frameRandom=1996+pose*3;h.w(0x4e146c,frameRandom);h.actor(0x202000,{'species':2,'position':position,'direction':[0,0,0],'speed':0});h.w(0x4e0fe0,0x202000)
  ptr=h.call(0x433fd0,[0x202000,angle]);birth=snap(ptr);rows=[]
  for tick in range(14):
   before=snap(ptr)
   if tick:h.call(0x433d00,[ptr])
   row={'before':before,'expected':snap(ptr)}
   if tick%2==0:
    h.u.mem_write(0x4606f0,background);h.call(0x423b90);raw=bytes(h.u.mem_read(0x4606f0,76800));row['raster']={'indexSha256':hashlib.sha256(raw).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(raw,9)).decode()}
   rows.append(row)
  cases.append({'position':position,'angle':angle,'frameRandom':frameRandom,'matrix':projection['cases'][pose]['matrix'],'birth':birth,'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'mesh':[[h.r(0x44e1f8+i*16+j*4) for j in range(4)] for i in range(8)],'cases':cases};(root/'tests/fixtures/native-scream-visuals.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'constructors':len(cases),'updates':sum(len(c['rows'])-1 for c in cases),'rasters':sum(sum('raster'in r for r in c['rows']) for c in cases)})
