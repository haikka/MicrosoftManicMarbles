#!/usr/bin/env python3
"""Normal scene camera0x42e1e0 with actual bounds0x42d9e0 and zoom0x42e0c0.

No hooks: original calls and matrix refresh run. Two/three/four players are
present; team mode and shake are disabled, avoiding winner/nuke/Windows paths.
Projected first vertices are generated using actual0x41d210 each update.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);fixture=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());rng=random.Random(4200);camera=0x200000;controller=0x201000;cases=[]
h.w(0x4e0b3c,camera);h.w(camera+40,fixture['focal']);h.call(0x420c30);h.call(0x42d980,[1,0xdc000,0x68000,0x140000,0x130000,0x50000,0x43333]);h.w(0x456728,0)
def state():return {'eye':[h.r(camera+i*4) for i in range(3)],'target':[h.r(camera+12+i*4) for i in range(3)],'up':[h.r(camera+24+i*4) for i in range(3)],'matrix':[h.r(camera+56+i*4) for i in range(16)]}
for n in range(97):
 count=2+n%3;pose=fixture['cases'][1];positions=[[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536),rng.randrange(0,3*65536)] for _ in range(count)];start=195 if n%4==0 else 240
 h.u.mem_write(controller,b'\0'*0x100);h.u.mem_write(camera+56,bytes(h.u.mem_read(0x44b5a8,64)))
 for i,v in enumerate(pose['eye']+pose['target']+pose['up']):h.w(camera+i*4,v)
 if n==96:
  count=3;positions=[[-8*65536,0,0],[8*65536,0,0],[0,0,0]];start=240;h.w(camera,65536);h.w(camera+12,65536)
 h.call(0x41c9d0,[camera]);steps=[];initial=state()
 for tick in range(start,start+12):
  players=[]
  for slot in range(4):
   ptr=0x202000+slot*0x2000;h.w(0x4e0fe0+slot*4,ptr if slot<count else 0)
   if slot>=count:continue
   position=positions[slot];h.actor(ptr,{'position':position,'direction':[0,0,0],'speed':0});mesh=ptr+0x800;h.w(mesh,1);h.w(mesh+4,0x20c000+slot*0x100);h.w(mesh+8,0x20d000+slot*0x100);h.w(0x20c00c+slot*0x100,65536);h.call(0x41d210,[mesh]);projected=[h.r(0x20d000+slot*0x100+i*4) for i in range(4)];players.append({'position':position.copy(),'projected':projected})
  h.w(0x44b5a0,tick);h.call(0x42e1e0,[controller]);steps.append({'tick':tick,'players':players,'result':state(),'dirty':bool(h.r(0x4ed000))})
  for position in ([] if n==96 else positions):
   position[0]+=rng.randrange(-12000,12001);position[1]+=rng.randrange(-12000,12001)
 cases.append({'initial':initial,'steps':steps})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_camera_tracking.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-camera-tracking.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'sequences':len(cases),'updates':sum(len(c['steps']) for c in cases)})
