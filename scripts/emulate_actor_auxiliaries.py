#!/usr/bin/env python3
"""Original4306b0 charge geometry/binding/raster and419780 Bertha overlay.

Controlled actor poses/primary rectangles, original bitmap bytes and camera
matrices are supplied. Mesh/projection/clipping/animation/sampling execute actual
instructions. Charge target acquisition and whole-scene timing are separate.
"""
from pathlib import Path
import json,hashlib,zlib,base64,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.raster_tables();h.u.mem_map(0x9000000,0x80000);camera=0x20b000;actor=0x202000;raw=0x20c000;projected=0x20d000;node=actor+0x1c0;aux=0x20e000;frame_table=0x20f000
projection=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps'];frames=next(c['frames'] for c in json.loads((root/'analysis/afterimage_browser_assets.json').read_text())['characters'] if c['species']==5)
h.w(0x4e0b3c,camera);h.w(camera+40,projection['focal']);h.call(0x420c30);h.w(0x451960,0x4606f0)
for name,address in [('wiggly',0x9000000),('burp',0x9040000)]:h.u.mem_write(address,zlib.decompress(base64.b64decode(bank[f'1/{name}.bmp']['indicesZlibBase64'])))
for i,v in enumerate(frames):h.w(frame_table+i*4,v)
background=bytes((i*37+29)%255 for i in range(76800));rng=random.Random(1996);charges=[];bertha=[]
def raster():
 h.u.mem_write(0x4606f0,background);h.call(0x423b90);raw=bytes(h.u.mem_read(0x4606f0,76800));return {'outputZlibBase64':base64.b64encode(zlib.compress(raw,9)).decode(),'indexSha256':hashlib.sha256(raw).hexdigest()}
for pose in range(3):
 matrix=projection['cases'][pose]['matrix']
 for i,v in enumerate(matrix):h.w(camera+56+i*4,v)
 for case in range(16):
  position=[rng.randrange(-7*65536,7*65536),rng.randrange(-7*65536,7*65536),rng.randrange(0,3*65536)];angle=-65536 if case==0 else case*0x100000;scale=0xb333+(case-8)*1024;h.actor(actor,{'position':position,'direction':[0,0,0],'speed':0});h.w(actor+0x800,10);h.w(actor+0x804,raw);h.w(actor+0x808,projected);h.u.mem_write(raw,bytes(160))
  for i in range(10):h.w(raw+i*16+12,65536)
  h.w(0x479f48,0);h.w(0x479f4c,0);h.call(0x4238e0,[node,0]);h.call(0x419d60,[node+0xc,55*65536,55*65536]);h.w(node+0x14,0x9000000+0x230a8);h.w(node+0x68,9);h.w(node+0x6c,0x41a440);h.call(0x4306b0,[actor,angle-0x400000,scale,scale]);h.call(0x41d210,[actor+0x800]);h.call(0x41a2a0,[node+0xc,projected+96]);state={'vertices':[[h.r(raw+96+i*16+j*4) for j in range(4)] for i in range(4)],'projected':[[h.r(projected+96+i*16+j*4) for j in range(4)] for i in range(4)],'quad':[[h.r(node+0x38+i*8+j*4) for j in range(2)] for i in range(4)],'flags':h.r(node+0x70)&0xffffffff};charges.append({'position':position,'angle':angle,'scale':scale,'matrix':matrix,'expected':state,'raster':raster()})
for case in range(32):
 h.u.mem_write(aux,bytes(0xa0));h.w(0x479f48,0);h.w(0x479f4c,0);h.call(0x4238e0,[aux,0]);h.call(0x419d60,[aux+0xc,55*65536,55*65536]);h.w(aux+0x68,9);h.w(aux+0x6c,0x41a6c0);h.w(aux+0x70,4);h.w(aux+0x78,0x7ae1);h.w(aux+0x7c,49*65536);h.w(aux+0x90,frame_table);h.w(aux+0x94,0x9040000);rows=[]
 for tick in range(20):
  left=rng.randrange(-40,300);bottom=rng.randrange(0,220);width=rng.randrange(5,65);height=rng.randrange(5,65);quad=[[left,bottom+height],[left+width,bottom+height],[left+width,bottom],[left,bottom]]
  for i,point in enumerate(quad):
   for j,v in enumerate(point):h.w(actor+0x88+i*8+j*4,v)
  h.call(0x419780,[aux,actor]);row={'primaryQuad':quad,'phase':h.r(aux+0x7c),'sourceOffset':h.r(aux+0x14)-0x9040000,'quad':[[h.r(aux+0x38+i*8+j*4) for j in range(2)] for i in range(4)],'flags':h.r(aux+0x70)&0xffffffff}
  if case%4==0 and tick%5==0:row['raster']=raster()
  rows.append(row)
 bertha.append({'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'charge':charges,'bertha':bertha};(root/'tests/fixtures/native-actor-auxiliaries.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'chargeCases':len(charges),'chargeRasters':len(charges),'berthaUpdates':sum(len(c['rows']) for c in bertha),'berthaRasters':sum(sum('raster'in r for r in c['rows']) for c in bertha)})
