#!/usr/bin/env python3
"""Original43aa90 glass wobble,43a970 animation, projection and palette-mask pixels.

Only sound dispatch is supplied; geometry, animation and mask raster execute.
Includes normal/enlarged impacts, repeated impacts, zero-amplitude interruption
and all four panel normals. Captures the adjacent startup bytes read above the
nominal shade-table brightness range rather than clamping the original index.
"""
from pathlib import Path
import json,zlib,base64,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.raster_tables();h.u.mem_map(0x9000000,0x40000);actor=0x202000;transform=0x204000;raw=0x205000;projected=0x206000;camera=0x20b000;scene=json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text())['cases'][0];bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text());source=zlib.decompress(base64.b64decode(bank['bitmaps']['1/playfield01.bmp']['indicesZlibBase64']));h.u.mem_write(0x9000000,source);shade=json.loads((root/'analysis/native_shade_palettes.json').read_text())['cases'][0];h.u.mem_write(0x4c31c0,bytes(shade['table']));tail=bytes(h.u.mem_read(0x4c72c0,0x2010));h.w(0x4e0b3c,camera);h.w(camera+40,0x1e00000);h.call(0x420c30)
for i,value in enumerate(scene['camera']['matrix']):h.w(camera+56+i*4,value)
voices=[]
def sound(u,a,size,data):
 sp=u.reg_read(UC_X86_REG_ESP);voices.append(h.r(sp+4));u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+8)
h.u.hook_add(UC_HOOK_CODE,sound,begin=0x42d560,end=0x42d560)
background=bytes((i*37+29)%255 for i in range(76800));cases=[]
profiles=[{}, {0:(19655,14250,6553),10:(19655,14250,6553),24:(0,0,6553),30:(19655,14250,6553)}, {0:(32768,50750,7864),10:(32768,50750,7864),40:(32768,50750,7864)}, {0:(32768,51609,7864),3:(32768,51609,7864),8:(32768,51609,7864)}]
profiles += [{0:(32768,80227,7864),3:(32768,80227,7864)}, {0:(32768,96255,7864),5:(32768,96255,7864)}]
for normal in [0,0x400000,0x800000,0xc00000]:
 for profile in profiles:
  h.u.mem_write(actor,b'\0'*256);h.u.mem_write(transform,b'\0'*128);h.w(actor+0x24,transform);h.w(actor+0xc,0x20000000);h.w(actor+0x14,4098);h.w(actor+0xfc,normal);h.w(transform,4);h.w(transform+4,raw);h.w(transform+8,projected);position=[65536,5*65536,0]
  for i,value in enumerate(position):h.w(transform+12+i*4,value)
  axis=1 if normal in [0x400000,0xc00000] else 0;vertices=[[0,0,65536,65536],[65536 if axis else 0,0 if axis else 65536,65536,65536],[65536 if axis else 0,0 if axis else 65536,0,65536],[0,0,0,65536]]
  for i,vertex in enumerate(vertices):
   for j,value in enumerate(vertex):h.w(raw+i*16+j*4,value)
  for i,p in enumerate([[0,0],[31<<16,0],[31<<16,31<<16],[0,31<<16]]):
   for j,v in enumerate(p):h.w(actor+0x68+i*8+j*4,v)
  for off,value in {0xb8:8,0xc4:50,0xc8:0x4000,0xd0:4,0xd8:0x43a970,0xdc:0x43aa50,0xe0:0x44fc10,0xe4:0x9000000+81952}.items():h.w(actor+off,value)
  rows=[];voices.clear()
  for tick in range(64):
   event=profile.get(tick)
   if event:
    damage,amp,step=event;h.w(actor+0xf0,h.r(actor+0xf0)+damage);h.w(actor+0xf4,amp);h.w(actor+0xf8,step)
   h.call(0x43aa90,[actor]);active=bool(h.r(actor+0xc)&0x20000000);record={'tick':tick,'impact':list(event) if event else None,'amplitude':h.r(actor+0xf4),'wobbleStep':h.r(actor+0xf8),'offsets':[h.r(raw+axis*4),h.r(raw+16+axis*4)],'brightness':h.r(actor+0xc4),'damage':h.r(actor+0xf0),'phase':h.r(actor+0xcc),'active':active,'sourceOffset':h.r(actor+0x64)-0x9000000,'quad':[[h.r(actor+0x88+i*8+j*4) for j in range(2)] for i in range(4)],'vertices':[[h.r(raw+i*16+j*4) for j in range(4)] for i in range(4)]}
   if active and (tick%4==0 or tick in [1,2,3,9,10,11,24,30,40]):
    h.u.mem_write(0x4606f0,background);h.call(0x41a530,[actor+0x50]);pixels=bytes(h.u.mem_read(0x4606f0,76800));record['raster']={'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()};h.call(0x41a530,[actor+0x50]);double=bytes(h.u.mem_read(0x4606f0,76800));record['raster']['doubleIndexSha256']=hashlib.sha256(double).hexdigest();record['raster']['doubleOutputZlibBase64']=base64.b64encode(zlib.compress(double,9)).decode()
   rows.append(record)
   if not active:break
  cases.append({'normal':normal,'position':position,'rows':rows,'soundIds':list(voices)})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cameraMatrix':scene['camera']['matrix'],'shadeTail':list(tail),'shadeTailSha256':hashlib.sha256(tail).hexdigest(),'cases':cases}
for path in ['analysis/native_glass_visuals.json','tests/fixtures/native-glass-visuals.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'callbacks':sum(len(c['rows']) for c in cases),'rasters':sum('raster' in row for c in cases for row in c['rows']),'maximumBrightness':max(row['brightness'] for c in cases for row in c['rows'])})
