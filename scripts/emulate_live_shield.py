#!/usr/bin/env python3
"""Real shield constructor/update + original linked contact walk.

Allocator supplied; no gameplay constructor/contact instruction is bypassed.
Construct two player nodes at native priority0x100, then shield and projectile.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.u.mem_map(0x300000,0x100000);heap=0x300000;sounds=[]
def hook(uc,entry,size,user):
 global heap
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry==0x42d560:sounds.append(h.r(sp+4))
 if entry!=0x43be10:return
 size=h.r(sp+4);ptr=heap;heap+=(size+15)&~15;uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,ptr)
h.u.hook_add(UC_HOOK_CODE,hook);cases=[]
for kind in ['spit','milk']:
 for active in [False,True]:
  for distance in [0,0x2000,0x6000,0xa000,0xc000,0x10000,0x12000,0x14000]:
   heap=0x300000;sounds.clear();h.w(0x4bdc38,0);h.w(0x4bdc3c,0)
   for ptr,species,position in [(0x202000,0 if kind=='spit' else 8,[-4*65536,0,0]),(0x204000,5,[0,0,0])]:
    h.actor(ptr,{'species':species,'diameter':0xcf5c,'position':position,'direction':[0,0,0],'speed':0,'active':0x800 if ptr==0x204000 and active else 0});h.w(ptr+8,0x1000);h.w(ptr+0xc,0x20000000);h.w(ptr+0x4c,0x415dc0);h.call(0x4235f0,[ptr,0x4bdc38]);h.call(0x439120,[ptr,0x100])
   for slot,ptr in enumerate([0x202000,0x204000,0,0]):h.w(0x4e0fe0+slot*4,ptr)
   shield=0
   if active:shield=h.call(0x433a40,[0x204000]);h.call(0x433830,[shield])
   shot={'species':0x102 if kind=='spit' else 0x1bc,'diameter':0x7333 if kind=='spit' else 0xe666,'position':[distance,0,0],'direction':[-65536,0,0],'speed':0x5000};h.actor(0x206000,shot);h.w(0x206008,0x1000);h.w(0x20600c,0x20000000);h.w(0x20604c,0x4325a0 if kind=='spit' else 0x435780);h.w(0x206168,0);h.w(0x20616c,-1);h.w(0x206170,0x800000);h.w(0x202578,23592);h.call(0x4235f0,[0x206000,0x4bdc38])
   for ptr in [0x202000,0x204000,0x206000]:h.call(0x421d10,[ptr])
   cases.append({'kind':kind,'active':active,'distance':distance,'result':{'shieldFlags':h.r(shield+0xc) if shield else None,'projectileDirection':[h.r(0x20619c+i*4) for i in range(3)],'hit':h.r(0x20616c)==1,'pending':[h.r(0x204190+i*4) for i in range(3)],'soundIds':list(sounds)}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_live_shield.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-live-shield.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'liveShieldContactCases':len(cases),'shieldFlags':sorted({c['result']['shieldFlags'] for c in cases if c['active']}),'reflections':sum(c['result']['projectileDirection'][0]>0 for c in cases),'hitsActive':sum(c['active'] and c['result']['hit'] for c in cases)})
