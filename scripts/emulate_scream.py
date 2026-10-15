#!/usr/bin/env python3
"""Actual scream pulse0x416f60 with native targeting/distance/force.

Only visual wave construction0x433fd0 is observed/bypassed. All target,
shield, pending-force and metadata branches run; no Windows startup.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(3100);waves=[];cases=[];Q=65536
stats=json.loads((root/'analysis/character_tables.json').read_text())
def hook(uc,entry,size,user):
 if entry!=0x433fd0:return
 sp=uc.reg_read(UC_X86_REG_ESP);waves.append(h.r(sp+8));uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+12)
h.u.hook_add(UC_HOOK_CODE,hook)
for n in range(640):
 slot=n%4;mask=(n%16)<<8;tick=n%8;flags=0x600|slot;actors=[]
 for i in range(4):
  species=2 if i==slot else [0,2,5,8][i];position=[rng.randrange(-24*Q,24*Q),rng.randrange(-24*Q,24*Q),rng.randrange(-12*Q,12*Q)];pending=[rng.randrange(-2000,2001) for _ in range(3)];present=i==slot or bool(rng.randrange(4));active=bool(rng.randrange(2));ptr=0x202000+i*0x2000
  if n<128:position=[(i-slot)*2*Q,0,(i-slot)*4*Q]
  h.actor(ptr,{'position':position,'direction':[0,0,0],'speed':0,'species':species,'flags':stats[species]['stats_raw'][0],'active':0x800 if active else 0});h.w(ptr+0x4f4,ptr+0x1000);h.w(0x4e0fe0+i*4,ptr if present else 0)
  for j,v in enumerate(pending):h.w(ptr+0x190+j*4,v)
  actors.append({'position':position,'pending':pending,'present':present,'blocksScream':bool(stats[species]['stats_raw'][0]&0x10),'activeDefense':active})
 actor=0x202000+slot*0x2000;h.w(actor+0x440,0x20c000);h.w(0x20c024,mask);h.w(actor+0x10,flags);h.w(0x44b5a0,tick);waves.clear();h.call(0x416f60,[actor])
 cases.append({'slot':slot,'mask':mask,'tick':tick,'flags':flags,'actors':actors,'result':{'flags':h.r(actor+0x10),'pending':[[h.r(0x202190+i*0x2000+j*4) for j in range(3)] for i in range(4)],'waves':list(waves)}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_scream.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-scream.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'screamPulses':len(cases)})
