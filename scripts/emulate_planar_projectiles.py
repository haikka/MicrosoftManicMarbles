#!/usr/bin/env python3
"""Original spit/milk raw meshes, projection/direct binding and flight cache timing.

Projection/binding instructions execute unhooked. Flight uses actual flat floor,
empty collision lists and a recording depth-list replacement; no Windows runtime
or full scene composition is claimed. Source raster callback runs separately.
"""
from pathlib import Path
import json,hashlib,random,struct,zlib,base64
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];h=NativeHarness(root/'original/Mmarbles/App/marbles.mmb');h.trig();h.raster_tables();h.call(0x427e40);camera=0x20b000;actor=0x202000;raw=0x20c000;projected=0x20d000;owner=0x204000;target=0x206000;rng=random.Random(6700)
projection=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());h.w(0x4e0b3c,camera);h.w(camera+40,projection['focal']);h.call(0x420c30);h.u.mem_map(0x9000000,0x40000)
frame_manifest=json.loads((root/'analysis/afterimage_browser_assets.json').read_text())['characters'];frame_offsets={c['species']:c['frames'] for c in frame_manifest}
meshes={k:[list(struct.unpack('<4i',h.pe.get_data(a-0x400000+i*16,16))) for i in range(4)] for k,a in [('spit',0x44e1b8),('milk',0x44e2b8)]}
def setup(kind,position,angle,matrix):
 h.actor(actor,{'position':position,'direction':[h.call(0x40b020,[angle]),h.call(0x40b000,[angle]),0],'speed':0x6147 if kind=='spit' else 0x570a});transform=actor+0x800;h.w(transform,4);h.w(transform+4,raw);h.w(transform+8,projected);h.w(transform+32,angle)
 for i,row in enumerate(meshes[kind]):
  for j,v in enumerate(row):h.w(raw+i*16+j*4,v)
 for i,v in enumerate(matrix):h.w(camera+56+i*4,v)
 h.w(actor+0x160,4);h.call(0x419d60,[actor+0xfc,55<<16,55<<16]);return transform
def visual():return {'flags':h.r(actor+0x160)&0xffffffff,'quad':[[h.r(actor+0x128+i*8+j*4) for j in range(2)] for i in range(4)]}
cases=[];bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps'];background=bytes((i*37+29)%255 for i in range(76800))
for i in range(384):
 kind=['spit','milk'][i%2];position=[rng.randrange(-12*65536,12*65536),rng.randrange(-12*65536,12*65536),rng.randrange(-3*65536,5*65536)];angle=rng.randrange(-0x1000000,0x2000000);matrix=projection['cases'][i%len(projection['cases'])]['matrix'];transform=setup(kind,position,angle,matrix);old=[[101,102],[103,104],[105,106],[107,108]]
 for n,p in enumerate(old):
  for j,v in enumerate(p):h.w(actor+0x128+n*8+j*4,v)
 h.call(0x41d210,[transform]);h.call(0x41a2a0,[actor+0xfc,projected]);row={'kind':kind,'position':position,'rotation':angle,'matrix':matrix,'before':{'flags':4,'quad':old},'expected':visual()}
 if i%4<2:
  name='wiggly' if kind=='spit' else 'bessie';source=zlib.decompress(base64.b64decode(bank[f'1/{name}.bmp']['indicesZlibBase64']));h.u.mem_write(0x9000000,source);frame=(54 if kind=='spit' else 49)+i%3;offset=frame_offsets[0 if kind=='spit' else 8][frame];h.w(actor+0x104,0x9000000+offset);h.w(actor+0x158,9);h.u.mem_write(0x4606f0,background)
  if not h.r(actor+0x160)&0x80000000:h.call(0x41a440,[actor+0xf0])
  pixels=bytes(h.u.mem_read(0x4606f0,76800));row['raster']={'species':0 if kind=='spit' else 8,'frame':frame,'offset':offset,'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()}
 cases.append(row)
def depth(u,a,size,data):
 sp=u.reg_read(UC_X86_REG_ESP);h.w(h.r(sp+4)+8,h.r(sp+8));u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+12)
h.u.hook_add(UC_HOOK_CODE,depth,begin=0x4239a0,end=0x4239a0);flights=[]
for n in range(32):
 kind=['spit','milk'][n%2];position=[rng.randrange(-3*65536,3*65536),rng.randrange(-3*65536,3*65536),65536];angle=rng.randrange(0x1000000);rotation=(angle+0x180000)&0xffffff;matrix=projection['cases'][0]['matrix'];transform=setup(kind,position,rotation,matrix)
 for j,v in enumerate([h.call(0x40b020,[angle]),h.call(0x40b000,[angle]),0]):h.w(actor+0x19c+j*4,v)
 h.actor(owner,{'position':[0,0,0],'direction':[65536,0,0],'speed':0});target_pos=[2*65536,-2*65536,0];h.actor(target,{'position':target_pos,'direction':[0,0,0],'speed':0})
 for i in range(72):h.w(0x20a000+i*4,i*65536)
 h.w(owner+0xe0,0x20a000);h.w(owner+0x10,0x400);h.w(actor+0x168,0);h.w(actor+0x16c,1);h.w(actor+0x170,angle);h.w(actor+0x10,0);h.w(actor+0x28,0x7333 if kind=='spit' else 0xe666);h.w(actor+0xc,0x20000000);h.w(actor+0x198,0x1999 if kind=='spit' else 0);h.w(0x4deb04,0x439520);h.w(0x4db350,-2424)
 for i,p in enumerate([owner,target,0,0]):h.w(0x4e0fe0+i*4,p)
 rows=[]
 for i in range(4):
  tick=n+i;h.w(0x44b5a0,tick);h.call(0x4322d0 if kind=='spit' else 0x4353b0,[actor]);rows.append({'tick':tick,'position':[h.r(transform+12+j*4) for j in range(3)],'angle':h.r(actor+0x170),'rotation':h.r(transform+32),'priority':h.r(actor+0xf8)&0xffffffff,**visual()})
 flights.append({'kind':kind,'position':position,'angle':angle,'rotation':rotation,'target':target_pos,'matrix':matrix,'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256((root/'original/Mmarbles/App/marbles.mmb').read_bytes()).hexdigest(),'meshes':meshes,'cases':cases,'flights':flights};(root/'analysis/native_planar_projectiles.json').write_text(json.dumps(report,separators=(',',':'))+'\n');(root/'tests/fixtures/native-planar-projectiles.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'meshes':meshes,'geometry':len(cases),'rasters':sum('raster' in c for c in cases),'flightUpdates':sum(len(c['rows']) for c in flights)})
