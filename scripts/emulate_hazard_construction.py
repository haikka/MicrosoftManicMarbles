#!/usr/bin/env python3
"""Original platform/trap constructors, linked-list insertion and AI init.

Allocator supplied; only debug logging and depth-list presentation bypassed.
No hazard dimensions/types/AI-list writes are stubbed.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';reports=[]
for arena in [1,5,8]:
 h=NativeHarness(exe);h.trig();h.u.mem_map(0x300000,0x100000);heap=[0x300000];calls=[]
 def hook(uc,entry,size,user):
  if entry not in [0x43be10,0x41d4f0,0x4238e0,0x42ab30,0x41d210,0x41a0a0,0x4239a0]:return
  sp=uc.reg_read(UC_X86_REG_ESP);value=0;argbytes={0x43be10:0,0x41d4f0:4,0x4238e0:8,0x42ab30:8,0x41d210:4,0x41a0a0:12,0x4239a0:8}[entry]
  if entry==0x43be10:
   size=h.r(sp+4);value=heap[0];heap[0]+=(size+15)&~15
   if heap[0]>0x400000:raise RuntimeError('fixture allocator exhausted')
  uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+argbytes);uc.reg_write(UC_X86_REG_EAX,value)
 h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4bdc38,0);h.w(0x4bdc3c,0)
 for slot in range(4):h.w(0x4e0fe0+slot*4,0)
 h.call(0x4123c0,[arena])
 def objects():
  rows=[];ptr=h.r(0x4bdc38)
  while ptr:
   transform=h.r(ptr+0x24);rows.append({'address':ptr,'species':h.r(ptr+0x14),'position':[h.r(transform+0xc+i*4) for i in range(3)],'extents':[h.r(ptr+0x28),h.r(ptr+0x2c)]});ptr=h.r(ptr)
   if len(rows)>20:raise RuntimeError('unexpected object-list loop')
  return rows
 if arena==1:
  for y in [-4,4]:h.call(0x43a580,[0,y*65536,0])
  for x in range(-4,4):h.call(0x43b020,[x*65536,8*65536,0,0x400000])
 elif arena==5:
  for x,y in [(0,0),(5,5),(-5,5),(-5,-5),(5,-5)]:h.call(0x40d730,[x*65536,y*65536,0])
 else:h.call(0x421bc0,[0,0,0])
 before=objects();h.call(0x40edf0);selected=[h.r(0x4566d0+i*4) for i in range(10)]
 samples=[]
 for x in range(-9,10,2):
  for y in range(-9,10,2):
   h.actor(0x202000,{'direction':[65536,0,0],'speed':0,'position':[x*65536,y*65536,0]});h.w(0x4e0fe0,0x202000);h.w(0x202538,0x100000);h.w(0x202530,123);h.w(0x202534,456);h.call(0x40f480,[0]);samples.append({'position':[x*65536,y*65536],'result':{'previousHazard':h.r(0x20252c),'hazard':h.r(0x202538),'hazardPosition':[h.r(0x202530),h.r(0x202534)]}})
 if arena==5:
  for o in before:h.call(0x40d1a0,[o['address']])
 deaths=[]
 for i in range(4):
  h.actor(0x202000+i*0x1000,{'species':i,'direction':[65536,0,0],'speed':0,'position':[0,0,0]});h.w(0x202440+i*0x1000,0x20b000);h.w(0x4e0fe0+i*4,0x202000+i*0x1000);h.w(0x4f70d0+i*52,7)
 def resolve(ptr):
  code=h.u.mem_read(ptr,5);return ptr+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else ptr
 for i in range(2):
  h.call(0x4044b0,[0x202000+i*0x1000]);controller=h.r(0x4bdc38)
  while h.r(controller+0x14)!=0x4000+i:controller=h.r(controller)
  callback=resolve(h.r(controller+0x1c));bound=[]
  if callback!=0x4043e0:
   h.call(callback,[controller])
   for field in ([0x28,0x2c] if arena==5 else [0x28]):
    ptr=h.r(controller+field);o=next(o for o in before if o['address']==ptr);bound.append(o['position'][:2])
  deaths.append({'death':i,'entryCallback':hex(callback),'boundPositions':bound});h.w(0x4e0fe0+i*4,0)
 reports.append({'deaths':deaths,'arena':arena,'objectsBeforeFirstUpdate':before,'aiHazardAddresses':selected,'samples':samples})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'arenas':reports};(root/'analysis/native_hazard_construction.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-hazard-construction.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'arenas':len(reports),'combinedHazardSamples':sum(len(r['samples']) for r in reports)})
