#!/usr/bin/env python3
"""Actual spit/bubble flight, actual flat floor, empty collision lists.

Only sprite/projection/depth-sort presentation bypassed. Three updates per
initial state, stopping once the actual callback marks removal.
"""
from pathlib import Path
import json,random,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);rng=random.Random(2400);Q=65536

def hook(uc,entry,size,user):
 bypass={0x4239a0:8,0x41d210:4,0x41a2a0:8,0x419e90:8}
 if entry in bypass:
  sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+bypass[entry]);uc.reg_write(UC_X86_REG_EAX,0)
h.u.hook_add(UC_HOOK_CODE,hook);cases=[]
for n in range(322):
 kind=['spit','bubble'][n%2];angle=rng.randrange(0x1000000);actor={'position':[rng.randrange(-7*Q,7*Q),rng.randrange(-7*Q,7*Q),rng.randrange(0,3*Q)],'direction':[h.call(0x40b020,[angle]),h.call(0x40b000,[angle]),0],'speed':0x6147 if kind=='spit' else 0x4a3d,'pending':[rng.randrange(-500,500),rng.randrange(-500,500),0x1999 if kind=='spit' else 0]};target=[rng.randrange(-7*Q,7*Q),rng.randrange(-7*Q,7*Q),0];age=n%62
 if n>=320:angle=0;actor.update(position=[0,0,0],direction=[Q,0,0],pending=[0,0,0x1999 if kind=='spit' else 0]);age=0
 h.actor(0x202000,actor);h.actor(0x204000,{'position':[0,0,0],'direction':[Q,0,0],'speed':0});h.actor(0x206000,{'position':target,'direction':[Q,0,0],'speed':0})
 for frame in range(72):h.w(0x20a000+frame*4,frame*65536)
 h.w(0x202104,(54 if kind=='spit' else 55)*65536)
 h.w(0x202168,0);h.w(0x20216c,-1);h.w(0x202170,angle);h.w(0x202010,age);h.w(0x202028,0x7333 if kind=='spit' else 0x9999);h.w(0x20200c,0x20000000);h.w(0x2040e0,0x20a000);h.w(0x204010,0x20001 if n%3 else 0)
 for i,ptr in enumerate([0x204000,0x206000,0,0]):h.w(0x4e0fe0+i*4,ptr)
 for i,v in enumerate(actor['pending']):h.w(0x202190+4*i,v)
 steps=[]
 for k in range(3):
  tick=n%8+k;frame=0x1234 if n>=320 else rng.randrange(32768);h.w(0x44b5a0,tick);h.w(0x4e146c,frame);h.call(0x4322d0 if kind=='spit' else 0x4330c0,[0x202000]);result={'position':[h.r(0x20280c+4*i) for i in range(3)],**h.state(0x202000),'angle':h.r(0x202170),'frame':h.r(0x202104)//65536,'age':h.r(0x202010),'remove':h.r(0x20200c)<0};steps.append({'tick':tick,'frameRandom':frame,'result':result})
  if result['remove']:break
 cases.append({'kind':kind,'actor':actor,'age':age,'angle':angle,'target':target,'tracking':bool(n%3),'steps':steps})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_projectile_flight.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-projectile-flight.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'initialStates':len(cases),'callbacks':sum(len(c['steps']) for c in cases)})
