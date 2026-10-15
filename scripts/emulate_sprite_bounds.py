#!/usr/bin/env python3
"""Original0x419220 player rectangle generation, including actual mesh projection.

Supplies zero-rotation ten-vertex player meshes as0x43b740/0x414a00 initialize
and resize them. No presentation hooks or Windows imports execute. Camera
matrices come from separately executed original camera setup fixtures.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);projection=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());rng=random.Random(4100);camera=0x200000;actor=0x202000;raw=0x20c000;out=0x20d000
h.w(0x4e0b3c,camera);h.w(camera+40,projection['focal']);h.call(0x420c30);cases=[]
for n in range(512):
 pose=projection['cases'][1 if n<256 else n%len(projection['cases'])];matrix=pose['matrix']
 for i,v in enumerate(matrix):h.w(camera+56+i*4,v)
 position=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536),rng.randrange(-3*65536,4*65536)];diameter=[0xe666,0x11999,0x15999,0xcf5c][n%4]
 h.actor(actor,{'position':position,'direction':[0,0,0],'speed':0});mesh=actor+0x800;h.w(mesh,10);h.w(mesh+4,raw);h.w(mesh+8,out);h.u.mem_write(raw,b'\0'*160)
 for i in range(10):h.w(raw+i*16+12,65536)
 h.w(raw+16,diameter);h.call(0x419220,[actor]);quad=[[h.r(actor+0x88+i*8),h.r(actor+0x8c+i*8)] for i in range(4)];cases.append({'position':position,'diameter':diameter,'matrix':matrix,'quad':quad,'firstVertex':[h.r(out+i*4) for i in range(4)]})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_sprite_bounds.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-sprite-bounds.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'rectangles':len(cases)})
