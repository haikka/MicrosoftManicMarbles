#!/usr/bin/env python3
"""Original416a70 shadow mesh preparation,419220 projection and41a6c0 raster.

Actual fixed-point instructions execute without math/presentation hooks. Inputs
separate the preparation and projection poses to expose the pre-movement cache.
No global game manager or Windows runtime is claimed by this helper experiment.
"""
from pathlib import Path
import json,hashlib,random,zlib,base64
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.raster_tables();rng=random.Random(6600);camera=0x20b000;actor=0x202000;raw=0x20c000;projected=0x20d000
projection=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());h.w(0x4e0b3c,camera);h.w(camera+40,projection['focal']);h.call(0x420c30);h.u.mem_map(0x9000000,0x40000)
bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps'];shade=json.loads((root/'analysis/native_shade_palettes.json').read_text())['cases'][0];h.u.mem_write(0x4c31c0,bytes(shade['table']));background=bytes((i*37+29)%255 for i in range(76800));cases=[]
for i in range(512):
 species=[0,2,5,8][i%4];name={0:'wiggly',2:'shreck',5:'burp',8:'bessie'}[species];matrix=projection['cases'][(i//4)%len(projection['cases'])]['matrix'];position=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536),rng.randrange(-65536,4*65536)];floor=[-65536,0,2*65536][(i//4)%3];diameter=[0xcf5c,0xe666,0x15999,0x11999][(i//12)%4];mesh_diameter=[0xe666,0x11999,0x15999][(i//48)%3];after=[position[j]+rng.randrange(-20000,20000) for j in range(3)];offsets=[0,0] if i<384 else [rng.randrange(-32768,32768),rng.randrange(-32768,32768)]
 h.actor(actor,{'species':species,'position':position,'direction':[0,0,0],'speed':0,'floor':floor,'diameter':diameter});transform=actor+0x800;h.w(transform,10);h.w(transform+4,raw);h.w(transform+8,projected);h.u.mem_write(raw,b'\0'*160)
 for n in range(10):h.w(raw+n*16+12,65536)
 h.w(raw+16,mesh_diameter);h.w(actor+0x4c0,offsets[0]);h.w(actor+0x4c4,offsets[1]);h.call(0x416a70,[actor]);vertices=[[h.r(raw+n*16+j*4) for j in range(4)] for n in range(2,6)]
 for j,v in enumerate(after):h.w(transform+12+j*4,v)
 for j,v in enumerate(matrix):h.w(camera+56+j*4,v)
 h.call(0x419220,[actor]);quad=[[h.r(actor+0x480+n*8+j*4) for j in range(2)] for n in range(4)];row={'species':species,'beforePosition':position,'afterPosition':after,'floor':floor,'diameter':diameter,'meshDiameter':mesh_diameter,'offsets':offsets,'cameraMatrix':matrix,'vertices':vertices,'quad':quad}
 if i%4==i//4%4:
  source=zlib.decompress(base64.b64decode(bank[f'1/{name}.bmp']['indicesZlibBase64']));h.u.mem_write(0x9000000,source);node=actor+0x448;h.w(node+0x14,0x9000000);h.w(node+0x68,9);h.w(node+0x70,0x100);h.w(node+0x74,12)
  for n,p in enumerate([[0,0],[55<<16,0],[55<<16,55<<16],[0,55<<16]]):
   for j,v in enumerate(p):h.w(node+0x18+n*8+j*4,v)
  h.u.mem_write(0x4606f0,background);h.call(0x41a6c0,[node]);pixels=bytes(h.u.mem_read(0x4606f0,76800));row['raster']={'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()}
 cases.append(row)
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for path in ['analysis/native_player_shadows.json','tests/fixtures/native-player-shadows.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'geometryCases':len(cases),'actualSourceRasters':sum('raster' in c for c in cases)})
