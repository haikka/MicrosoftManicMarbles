#!/usr/bin/env python3
"""Actual blast camera0x42ed40, shake setter0x42db10, CRT rand and matrix.

No behavior stubs. Supplied camera/tick/shared-random/seed states exercise
bounded camera sequences, not a complete original arena or actor update.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();camera=0x20b000;h.w(0x4e0b3c,camera);rng=random.Random(4700);cases=[]
def pose():return {'eye':[h.r(camera+j*4) for j in range(3)],'target':[h.r(camera+12+j*4) for j in range(3)],'up':[h.r(camera+24+j*4) for j in range(3)],'matrix':[h.r(camera+56+j*4) for j in range(16)]}
for n in range(48):
 eye=[rng.randrange(-4*65536,4*65536),rng.randrange(10*65536,21*65536),rng.randrange(6*65536,21*65536)];target=[rng.randrange(-2*65536,2*65536),rng.randrange(-2*65536,2*65536),rng.randrange(-65536,65536)];up=[0,-47514,45138]
 for j,v in enumerate(eye+target+up):h.w(camera+j*4,v)
 h.w(camera+56+15*4,65536);h.call(0x41c9d0,[camera]);initial=pose();remaining=[0,1,2,30][n%4];amplitude=[0x3ae1,0,0x1000][n%3];h.call(0x42db10,[remaining,amplitude]);seed=rng.randrange(0x100000000);h.w(0x44fe3c,seed);start=3900+n;rows=[]
 for tick in range(start,start+40):
  frame=rng.randrange(32768);h.w(0x44b5a0,tick);h.w(0x4e146c,frame);h.call(0x42ed40);rows.append({'tick':tick,'frameRandom':frame,'camera':pose(),'remaining':h.r(0x4bdbb8),'afterSeed':h.r(0x44fe3c)&0xffffffff,'dirty':h.r(0x4ed000)})
 cases.append({'initial':initial,'seed':seed,'shake':{'remaining':remaining,'amplitude':amplitude},'rows':rows})
# Real manager order: shared frame sample, controller priority64, then actor100.
manager_cases=[]
for n in range(32):
 controller=0x20c000;live=[15,14,7,3][n%4];seed=rng.randrange(0x100000000);tick=3950+n
 eye=[0,0x140000,0x130000];target=[0,0,0];up=[0,-47514,45138]
 for j,v in enumerate(eye+target+up):h.w(camera+j*4,v)
 h.w(camera+56+15*4,65536);h.call(0x41c9d0,[camera]);initial=pose();h.u.mem_write(controller,b'\0'*0x100);h.w(controller+8,64);h.w(controller+0x1c,0x42ed40);nodes=[controller];actors=[]
 for slot in range(4):
  ptr=0x202000+slot*0x1000;position=[rng.randrange(-6*65536,6*65536),rng.randrange(-6*65536,6*65536),rng.randrange(-65536,65536)];h.actor(ptr,{'position':position,'direction':[0,0,0],'speed':0});h.w(ptr+8,100);h.w(ptr+0x1c,0x4160d0);actors.append({'position':position,'alive':bool(live&(1<<slot))})
  if live&(1<<slot):nodes.append(ptr)
 for j,ptr in enumerate(nodes):h.w(ptr,nodes[j+1] if j+1<len(nodes) else 0);h.w(ptr+4,nodes[j-1] if j else 0)
 h.w(0x4bdc38,controller);h.w(0x44fe3c,seed);h.w(0x44b5a0,tick);frame=h.call(0x43bbc0);h.w(0x4e146c,frame);h.call(0x42db10,[30,0x3ae1]);h.call(0x439140)
 result=[]
 for slot,a in enumerate(actors):
  ptr=0x202000+slot*0x1000;result.append({'position':a['position'],'alive':a['alive'],'direction':[h.r(ptr+0x19c+j*4) for j in range(3)],'speed':h.r(ptr+0x1a8),'floor':h.r(ptr+0x1ac)})
 manager_cases.append({'tick':tick,'seed':seed,'frameRandom':frame,'initialCamera':initial,'actors':actors,'result':result,'camera':pose(),'remaining':h.r(0x4bdbb8),'afterSeed':h.r(0x44fe3c)&0xffffffff})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases,'managerCases':manager_cases}
for path in ['analysis/native_nuke_camera.json','tests/fixtures/native-nuke-camera.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'sequences':len(cases),'updates':sum(len(c['rows']) for c in cases),'managerEntries':len(manager_cases)})
