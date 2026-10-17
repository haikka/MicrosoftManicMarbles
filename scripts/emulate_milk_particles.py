#!/usr/bin/env python3
"""Actual434ff0 milk-impact particle birth/434de0 motion/billboard/raster.

Allocator and debug sink are supplied. A parent milk sprite and target pose are
controlled. Original mesh construction, projection, gravity, normalization,
scaling, billboard and indexed sprite raster execute unchanged instructions.
"""
from pathlib import Path
import json,hashlib,zlib,base64
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.raster_tables();h.u.mem_map(0x300000,0x100000);h.u.mem_map(0x9000000,0x40000);heap=0x300000;camera=0x20b000;parent=0x204000;target=0x202000
projection=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps'];source=zlib.decompress(base64.b64decode(bank['1/bessie.bmp']['indicesZlibBase64']));h.u.mem_write(0x9000000,source);frames=next(c['frames'] for c in json.loads((root/'analysis/afterimage_browser_assets.json').read_text())['characters'] if c['species']==8)
h.w(0x4e0b3c,camera);h.w(camera+40,projection['focal']);h.call(0x420c30);h.w(0x451960,0x4606f0);h.w(0x4db350,-2424)
def hook(u,a,size,data):
 global heap
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x43be10:
  n=h.r(sp+4);value=heap;heap+=(n+15)&~15;assert heap<0x400000;u.mem_write(value,b'\0'*n);pop=0
 else:value=0;pop=4
 u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
for a in [0x43be10,0x41d4f0]:h.u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
def snap(ptr):
 t=h.r(ptr+0x24);a=ptr+0xf0;return {'position':[h.r(t+12+i*4) for i in range(3)],'age':h.r(ptr+0x10),'removePending':bool(h.r(ptr+0xc)&0x80000000),'priority':h.r(a+8)&0xffffffff,'speed':h.r(ptr+0x1a8),'direction':[h.r(ptr+0x19c+i*4) for i in range(3)],'pending':[h.r(ptr+0x190+i*4) for i in range(3)],'projected':[[h.r(h.r(t+8)+i*16+j*4) for j in range(4)] for i in range(2)],'quad':[[h.r(a+0x38+i*8+j*4) for j in range(2)] for i in range(4)],'scale':[h.r(a+0xc),h.r(a+0x10)],'flags':h.r(a+0x70)&0xffffffff,'sourceOffset':h.r(a+0x14)-0x9000000}
cases=[];background=bytes((i*37+29)%255 for i in range(76800))
for pose in range(3):
 for random in [0,1996,32767]:
  heap=0x300000
  for a in [0x4bdc38,0x4bdc3c,0x479f48,0x479f4c]:h.w(a,0)
  for i,v in enumerate(projection['cases'][pose]['matrix']):h.w(camera+56+i*4,v)
  h.u.mem_write(parent,b'\0'*0x600);h.call(0x419d60,[parent+0xfc,55*65536,55*65536]);h.w(parent+0x104,0x9000000+frames[49+pose]);h.w(parent+0x158,9);h.w(parent+0x160,4);h.w(parent+0x170,pose*0x400000);h.w(0x4e146c,random);position=[(pose-1)*65536,-2*65536,pose*32768];h.actor(target,{'position':position,'direction':[0,0,0],'speed':0})
  ptr=h.call(0x434ff0,[parent,target]);rows=[]
  for tick in range(11):
   if tick:h.w(0x4e146c,(random+tick*97)&32767);h.call(0x434de0,[ptr])
   state=snap(ptr);row={'frameRandom':h.r(0x4e146c),'expected':state}
   if tick%2==0:
    h.u.mem_write(0x4606f0,background);h.call(0x423b90);raw=bytes(h.u.mem_read(0x4606f0,76800));row['raster']={'outputZlibBase64':base64.b64encode(zlib.compress(raw,9)).decode(),'indexSha256':hashlib.sha256(raw).hexdigest()}
   rows.append(row)
  assert any(row['expected']['quad'][0]!=row['expected']['quad'][2] for row in rows),'Degenerate particle projection; check original perspective initialization'
  cases.append({'position':position,'angle':pose*0x400000,'frameRandom':random,'frame':49+pose,'matrix':projection['cases'][pose]['matrix'],'rows':rows})
# Controlled full manager walks distinguish cached-next birth deferral.
manager_cases=[];h.u.mem_write(0x210100,b'\xc2\x04\x00')
for priority in [200,1000,4096]:
 for count in [0,1,2]:
  heap=0x300000
  for a in [0x4bdc38,0x4bdc3c,0x479f48,0x479f4c]:h.w(a,0)
  for i,v in enumerate(projection['cases'][0]['matrix']):h.w(camera+56+i*4,v)
  h.actor(target,{'position':[0,0,0],'direction':[0,0,0],'speed':0});h.w(0x4e0fe0,target);parent=h.call(0x4392b0,[0x1c0,0x435360]);h.call(0x439120,[parent,200]);h.w(parent+0x16c,0);h.call(0x419d60,[parent+0xfc,55*65536,55*65536]);h.w(parent+0x104,0x9000000+frames[49]);h.w(parent+0x158,9);h.w(parent+0x160,4)
  for _ in range(count):follower=h.call(0x4392b0,[0x50,0x210100]);h.call(0x439120,[follower,priority])
  rows=[]
  for tick in [1,2]:
   random=1996+tick*97;h.w(0x4e146c,random);h.call(0x439140);ptr=h.r(0x4bdc38);particles=[]
   while ptr:
    callback=h.r(ptr+0x1c);code=bytes(h.u.mem_read(callback,5));destination=callback+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else callback
    if destination==0x434de0:particles.append(snap(ptr))
    ptr=h.r(ptr)
   rows.append({'frameRandom':random,'particles':particles})
  manager_cases.append({'followingPriority':priority,'followingCount':count,'matrix':projection['cases'][0]['matrix'],'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases,'managerCases':manager_cases};(root/'tests/fixtures/native-milk-particles.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'births':len(cases),'updates':sum(len(c['rows'])-1 for c in cases),'rasters':sum(sum('raster'in r for r in c['rows']) for c in cases),'managerCases':len(manager_cases),'managerUpdates':sum(len(c['rows']) for c in manager_cases)})
