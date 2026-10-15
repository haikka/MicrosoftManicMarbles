#!/usr/bin/env python3
"""Actual manager updates with attached bubble plus normal/fall/nuke actors.

Real player/forced callbacks, capture0x432eb0 and list removal0x439320 run.
Projection/depth and auxiliary sprites are bypassed; free is a no-op, rand0.
The capture is supplied already attached; no Windows startup/AI executes.
"""
from pathlib import Path
from itertools import product
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);h.call(0x4151a0,[32,65536]);stats=json.loads((root/'analysis/character_tables.json').read_text());cases=[];Q=65536
skip={0x423b00:8,0x4239a0:8,0x4239d0:8,0x419220:4,0x41d210:4,0x41a2a0:8,0x419e90:8,0x43bbc0:0,0x43be90:0}
def hook(uc,entry,size,user):
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry in skip or (entry==0x42ab30 and h.r(sp+4) not in [0x202050,0x204050]):
  uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+(8 if entry==0x42ab30 else skip[entry]));uc.reg_write(UC_X86_REG_EAX,100 if entry==0x423b00 else 0)
h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4bdbbc,0x20f000)
for path,z,ownerX,age,removeOwner in product(['normal','fall','nuke','nukePending','fallNuke'],[0,3*Q],[-1,0,1],[0,89],[False,True]):
 if path=='fallNuke' and removeOwner:continue
 h.w(0x4bdc38,0);h.w(0x4bdc3c,0)
 for slot,ptr in enumerate([0x202000,0x204000]):
  species=5 if slot==0 else 0;h.actor(ptr,{'species':species,'diameter':0xcf5c,'position':[-4*Q,0,0] if slot==0 else [0,0,z],'direction':[0,0,Q] if slot and z and path=='normal' else [0,0,0],'speed':10000 if slot and z and path=='normal' else 0});h.w(ptr+8,0x1000);h.w(ptr+0xc,0x20000000);h.w(ptr+0x1c,0x415e20);h.w(ptr+0x20,0x439320);h.w(ptr+0x4c,0x415dc0);h.w(ptr+0x440,0x20b000+slot*0x100);h.w(ptr+0x4f4,0x20c000+slot*0x100);h.w(ptr+0x804,0x20d000+slot*0x100);h.w(ptr+0x808,0x20e000+slot*0x100);h.w(ptr+0xe0,0x44d428);h.w(ptr+0xd8,0x42abe0)
  for i,v in enumerate(stats[species]['stats_raw']):h.w(ptr+0x544+i*4,v)
  h.call(0x4235f0,[ptr,0x4bdc38]);h.call(0x439120,[ptr,0x100]);h.w(0x4e0fe0+slot*4,ptr)
 h.w(0x4e0fe8,0);h.w(0x4e0fec,0);h.w(0x2040c0,0x80)
 if path in ['fall','fallNuke']:h.w(0x20401c,0x4169b0)
 if path=='nuke':
  for ptr in [0x202000,0x204000]:h.call(0x4160d0,[ptr])
 if path=='nukePending':
  for ptr in [0x202000,0x204000]:h.w(ptr+0x1c,0x4160d0)
 h.actor(0x206000,{'species':0x1be,'direction':[0,0,0],'speed':0});h.w(0x206008,0x1000);h.w(0x20601c,0x432eb0);h.w(0x206020,0x439320);h.w(0x206010,age);h.w(0x206168,0);h.w(0x20616c,1);h.call(0x4235f0,[0x206000,0x4bdc38]);h.call(0x439120,[0x206000,0x200]);steps=[]
 for tick in range(4):
  if path=='fallNuke' and tick==2:
   for ptr in [0x202000,0x204000]:h.w(ptr+0x1c,0x4160d0)
  if removeOwner and tick==2:h.call(0x423820,[0x202000,0x4bdc38]);h.w(0x4e0fe0,0)
  h.w(0x20b024,0x400 if ownerX<0 else 0x800 if ownerX>0 else 0);h.w(0x20b038,0);h.w(0x20b124,0);h.w(0x20b138,0);h.w(0x44b5a0,tick);h.call(0x439140);members=[];ptr=h.r(0x4bdc38)
  while ptr:members.append(ptr);ptr=h.r(ptr)
  steps.append({'position':[h.r(0x20480c+i*4) for i in range(3)],**h.state(0x204000),'captureAge':h.r(0x206010),'capturePresent':0x206000 in members,'captureRemoving':bool(h.r(0x20600c)&0x80000000),'captureActive':bool(h.r(0x2040c0)&0x80)})
 cases.append({'path':path,'z':z,'ownerX':ownerX,'age':age,'removeOwner':removeOwner,'steps':steps})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_capture_states.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-capture-states.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'sequences':len(cases),'managerUpdates':sum(len(c['steps']) for c in cases)})
