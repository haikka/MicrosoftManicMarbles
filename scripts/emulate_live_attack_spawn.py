#!/usr/bin/env python3
"""Real four-player callbacks, offense constructors and manager spawn traversal.

Malloc supplies fresh zeroed scratch memory. Only projection/depth/drawing and
auxiliary-only sprite dispatch are bypassed. Input masks and a flat scene with
one inert priority1000 node are supplied. No Windows startup or AI executes.
"""
from pathlib import Path
from itertools import product
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);h.call(0x4151a0,[32,65536]);h.u.mem_map(0x300000,0x100000);heap=0x300000;stats=json.loads((root/'analysis/character_tables.json').read_text());cases=[]
players=[0x202000+i*0x2000 for i in range(4)];skip={0x423b00:8,0x4239a0:8,0x4239d0:8,0x4238e0:8,0x419220:4,0x41d210:4,0x41a2a0:8,0x419e90:8}
def hook(uc,entry,size,user):
 global heap
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry==0x43be10:
  size=h.r(sp+4);value=heap;heap+=(size+15)&~15
  if heap>0x400000:raise RuntimeError('scratch allocation exhausted')
  uc.mem_write(value,b'\0'*size);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,value)
 elif entry in skip or (entry==0x42ab30 and h.r(sp+4) not in [p+0x50 for p in players]):
  uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+(8 if entry==0x42ab30 else skip[entry]));uc.reg_write(UC_X86_REG_EAX,100 if entry==0x423b00 else 0)
h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4bdbbc,0x20f000)
for i in range(32):h.w(0x4bd9d0+i*4,0)
for kind,attacker,existing200 in product(['spit','milk','bubble'],range(4),range(3)):
 heap=0x300000;h.w(0x4bdc38,0);h.w(0x4bdc3c,0);h.w(0x44b5a0,1);h.w(0x4e146c,0);sourceSpecies={'spit':0,'milk':8,'bubble':5}[kind];remaining=[s for s in [0,2,5,8] if s!=sourceSpecies];species=[]
 for slot,ptr in enumerate(players):
  species.append(sourceSpecies if slot==attacker else remaining.pop(0));position=[[-3,-3],[3,3],[3,-3],[-3,3]][slot];h.actor(ptr,{'species':species[-1],'diameter':0xcf5c,'position':[position[0]*65536,position[1]*65536,0],'direction':[0,0,0],'speed':0});h.w(ptr+8,0x1000);h.w(ptr+0xc,0x20000000);h.w(ptr+0x1c,0x415e20);h.w(ptr+0x20,0x4392a0);h.w(ptr+0x4c,0x415dc0);h.w(ptr+0x440,0x20b000+slot*0x100);h.w(0x20b024+slot*0x100,0x804 if slot==attacker else 0);h.w(0x20b038+slot*0x100,0x804 if slot==attacker else 0);h.w(ptr+0x4f4,0x20c000+slot*0x100);h.w(ptr+0x804,0x20d000+slot*0x100);h.w(ptr+0x808,0x20e000+slot*0x100);h.w(ptr+0xe0,0x44d428);h.w(ptr+0xd8,0x42abe0)
  for i,v in enumerate(stats[species[-1]]['stats_raw']):h.w(ptr+0x544+i*4,v)
  h.call(0x4235f0,[ptr,0x4bdc38]);h.call(0x439120,[ptr,0x100]);h.w(0x4e0fe0+slot*4,ptr)
 for _ in range(existing200):
  node=h.call(0x4392b0,[0x50,0x4392a0]);h.call(0x439120,[node,0x200])
 h.call(0x4392b0,[0x50,0x4392a0]);h.call(0x439140);node=h.r(0x4bdc38);shot=0
 while node:
  if h.r(node+0x14)=={'spit':0x102,'milk':0x1bc,'bubble':0x1be}[kind]:shot=node;break
  node=h.r(node)
 if not shot:raise RuntimeError('native offense did not create projectile')
 transform=h.r(shot+0x24)
 cases.append({'kind':kind,'attacker':attacker,'existing200':existing200,'species':species,'result':{'age':h.r(shot+0x10),'position':[h.r(transform+0xc+i*4) for i in range(3)],'direction':[h.r(shot+0x19c+i*4) for i in range(3)],'speed':h.r(shot+0x1a8),'pending':[h.r(shot+0x190+i*4) for i in range(3)]}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_live_attack_spawn.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-live-attack-spawn.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'liveAttackSpawns':len(cases),'deferred':sum(c['result']['age']==0 for c in cases)})
