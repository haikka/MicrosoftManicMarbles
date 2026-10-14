#!/usr/bin/env python3
"""Original boundary probes/reflection and arena cell-table constructors."""
from pathlib import Path
import random,json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(2000)
def resolve(a):
 b=bytes(h.u.mem_read(a,5))
 return a+5+int.from_bytes(b[1:5],'little',signed=True) if b[0]==0xe9 else a
# Bumpers' geometry initialization requires a writable transform/mesh only.
h.w(0x4f70b0,0x210000);h.w(0x210024,0x204000);h.w(0x204004,0x206000)
grids={};cases=[]
for arena in [1,5,8]:
 h.call(0x427e40)
 if arena==1:h.call(0x439610)
 if arena==5:h.call(0x40c800)
 # Trap's arena factory replaces the surrounding cells with tilt callbacks.
 if arena==8:
  for n in range(324):h.w(0x4db354+n*44,0x428610);h.w(0x4db358+n*44,0x428710)
 grid=[]
 for x in range(18):
  for y in range(18):
   addr=0x4db354+(x*18+y)*44;grid.append({'cell':[x,y],'callback':hex(resolve(h.r(addr)&0xffffffff)),'floor':hex(resolve(h.r(addr+4)&0xffffffff))})
 grids[str(arena)]=grid
 probe={1:0x439520,5:0x40c700,8:0x427ab0}[arena];response={1:0x4395d0,5:0x40c7c0,8:0x427950}[arena]
 for n in range(160):
  pos=[rng.randrange(-9*65536,9*65536),rng.randrange(-9*65536,9*65536),rng.choice([-1,0,65536,4*65536])];diameter=rng.choice([0xcf5c,0xe666,0x15999]);direction=[rng.randrange(-65536,65537),rng.randrange(-65536,65537),10000]
  if n<40:pos[:2]=[[0,-8*65536],[0,8*65536],[-8*65536,0],[8*65536,0],[-8*65536,7*65536],[7*65536,8*65536],[4*65536,8*65536],[5*65536,8*65536]][n%8]
  actor={'position':pos,'direction':direction,'speed':18000,'diameter':diameter};h.actor(0x202000,actor);mask=h.call(probe,[*pos[:2],diameter//2]);
  if mask&15:h.call(response,[0x202000,*pos[:2],mask])
  cases.append({'arena':arena,'actor':actor,'mask':mask,'position':[h.r(0x20280c+i*4) for i in range(3)],'direction':[h.r(0x20219c+i*4) for i in range(3)],'speed':h.r(0x2021a8)})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'grids':grids,'cases':cases,'scope':'Real probes and reflections with real Bumpers/Four Corners base cell initialization. Trap surrounding cell assignment follows actual0x420df0 loop; central door/platform objects excluded. No function hooks.'}
(root/'analysis/native_perimeters.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-perimeters.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'cases':len(cases),'cells':sum(len(g) for g in grids.values())})
