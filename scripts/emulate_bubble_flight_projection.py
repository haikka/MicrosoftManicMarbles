#!/usr/bin/env python3
"""Actual4330c0 bubble flight with real two-vertex mesh and rectangle projection.

Only allocation and render-list reprioritization are supplied. Observes projection
entry without bypassing it. Flat original terrain; empty later contact list;
tracking disabled to isolate cached presentation versus final floor-snapped Z.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);camera_data=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());actor=0x202000;owner=0x204000;camera=0x200000;heap=0x20c000;observed=None;cases=[];rng=random.Random(5700)
def hook(u,a,size,data):
 global heap,observed
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x41d210:
  if h.r(sp+4)==actor+0x800:observed=[h.r(actor+0x80c+n*4) for n in range(3)]
  return
 if a==0x43be10:
  size=h.r(sp+4);ptr=heap;heap+=(size+15)&~15;u.mem_write(ptr,b'\0'*size);u.reg_write(UC_X86_REG_EAX,ptr);pop=0
 else:pop=8
 u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop)
for entry in [0x43be10,0x4239a0,0x41d210]:h.u.hook_add(UC_HOOK_CODE,hook,begin=entry,end=entry)
h.w(0x4e0b3c,camera);h.w(camera+40,camera_data['focal']);h.call(0x420c30)
for n in range(96):
 matrix=camera_data['cases'][n%len(camera_data['cases'])]['matrix']
 for j,v in enumerate(matrix):h.w(camera+56+j*4,v)
 angle=rng.randrange(0x1000000);state={'species':0x1be,'position':[rng.randrange(-5*65536,5*65536),rng.randrange(-5*65536,5*65536),[0,0x18000,0x30000][n%3]],'direction':[h.call(0x40b020,[angle]),h.call(0x40b000,[angle]),0],'speed':0x4a3d,'pending':[rng.randrange(-500,501),rng.randrange(-500,501),[0,4096,-4096][n%3]]};age=[0,20,59,60][n%4]
 h.actor(actor,state);h.actor(owner,{'species':5,'direction':[0,0,0],'speed':0});h.w(actor,0);h.w(actor+0xc,0x20000000);h.w(actor+0x168,0);h.w(actor+0x16c,-1);h.w(actor+0x170,angle);h.w(actor+0x10,age);h.w(owner+0x10,1);h.w(0x4e0fe0,owner)
 for j in range(1,4):h.w(0x4e0fe0+j*4,0)
 for j,v in enumerate(state['pending']):h.w(actor+0x190+j*4,v)
 heap=0x20c000;h.call(0x43b740,[actor,0x9999,0,0,2]);steps=[]
 for k in range(3):
  observed=None;tick=n*3+k;frame=rng.randrange(32768);h.w(0x44b5a0,tick);h.w(0x4e146c,frame);h.call(0x4330c0,[actor]);steps.append({'tick':tick,'frameRandom':frame,'projectedPosition':observed,'quad':[[h.r(actor+0x128+j*8),h.r(actor+0x12c+j*8)] for j in range(4)] if observed else None,'position':[h.r(actor+0x80c+j*4) for j in range(3)],'age':h.r(actor+0x10),'remove':bool(h.r(actor+0xc)&0x80000000)})
  if steps[-1]['remove']:break
 cases.append({'actor':state,'angle':angle,'age':age,'matrix':matrix,'steps':steps})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for name in ['analysis/native_bubble_flight_projection.json','tests/fixtures/native-bubble-flight-projection.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'initialStates':len(cases),'flightCallbacks':sum(len(c['steps']) for c in cases),'projections':sum(step['quad'] is not None for c in cases for step in c['steps'])})
