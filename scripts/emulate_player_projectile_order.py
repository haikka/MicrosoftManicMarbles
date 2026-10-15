#!/usr/bin/env python3
"""One actual manager update with two actual players and a projectile.

Runs0x439140/415e20/421d10 and real projectile callbacks. Projection/depth,
auxiliary animation and the destructor's cleanup are omitted. Uses initialized
flat terrain, no arena objects, no Windows startup. Tests a pre-existing shot.
"""
from pathlib import Path
import json,hashlib
from itertools import product
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);h.call(0x4151a0,[32,65536]);stats=json.loads((root/'analysis/character_tables.json').read_text());trace=[];cases=[];Q=65536
skip={0x423b00:8,0x4239a0:8,0x4239d0:8,0x419220:4,0x41d210:4,0x41a2a0:8,0x419e90:8,0x434ff0:8}
def hook(uc,entry,size,user):
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry in [0x415e20,0x421d10,0x4325a0,0x435780,0x4333f0,0x4322d0,0x4353b0,0x4330c0,0x433060]:trace.append({'entry':hex(entry),'object':h.r(sp+4),'other':h.r(sp+8) if entry in [0x4325a0,0x435780,0x4333f0] else None})
 if entry in skip or (entry==0x42ab30 and h.r(sp+4) not in [0x202050,0x204050]):
  uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+(8 if entry==0x42ab30 else skip[entry]));uc.reg_write(UC_X86_REG_EAX,100 if entry==0x423b00 else 0)
h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4bdbbc,0x20f000)
for kind in ['spit','milk','bubble']:
 for targetMoving,marked in product([False,True],repeat=2):
  for offset in [-Q,-0xc000,-0x9000,-0x6000,0,0x6000,0x9000,0xc000,Q]:
   h.w(0x4bdc38,0);h.w(0x4bdc3c,0);h.w(0x44b5a0,2);h.w(0x4e146c,0)
   for slot,ptr in enumerate([0x202000,0x204000]):
    species={'spit':0,'milk':8,'bubble':5}[kind] if slot==0 else 2
    h.actor(ptr,{'species':species,'diameter':0xcf5c,'position':[-4*Q,0,0] if slot==0 else [0,0,0],'direction':[Q,0,0],'speed':3000 if slot and targetMoving else 0});h.w(ptr+0xc,0x20000000);h.w(ptr+8,0x1000);h.w(ptr+0x1c,0x415e20);h.w(ptr+0x20,0x4392a0);h.w(ptr+0x4c,0x415dc0);h.w(ptr+0x440,0x20b000+slot*0x100);h.w(0x20b024+slot*0x100,0);h.w(0x20b038+slot*0x100,0);h.w(ptr+0x4f4,0x20c000+slot*0x100);h.w(ptr+0x804,0x20d000+slot*0x100);h.w(ptr+0x808,0x20e000+slot*0x100);h.w(ptr+0xe0,0x44d428);h.w(ptr+0xd8,0x42abe0)
    for i,v in enumerate(stats[species]['stats_raw']):h.w(ptr+0x544+i*4,v)
    h.call(0x4235f0,[ptr,0x4bdc38]);h.call(0x439120,[ptr,0x100]);h.w(0x4e0fe0+slot*4,ptr)
   h.w(0x4e0fe8,0);h.w(0x4e0fec,0)
   h.actor(0x206000,{'species':{'spit':0x102,'milk':0x1bc,'bubble':0x1be}[kind],'diameter':{'spit':0x7333,'milk':0xe666,'bubble':0x9999}[kind],'position':[offset,0,0],'direction':[Q,0,0],'speed':0x5000});h.w(0x206008,0x1000);h.w(0x20600c,0xa0000000 if marked else 0x20000000);h.w(0x20601c,{'spit':0x4322d0,'milk':0x4353b0,'bubble':0x4330c0}[kind]);h.w(0x206020,0x4392a0);h.w(0x20604c,{'spit':0x4325a0,'milk':0x435780,'bubble':0x4333f0}[kind]);h.w(0x206168,0);h.w(0x20616c,-1);h.w(0x206170,0);h.call(0x4235f0,[0x206000,0x4bdc38]);
   if kind!='spit':h.call(0x439120,[0x206000,0x200])
   trace.clear()
   try:h.call(0x439140)
   except Exception:
    print(kind,targetMoving,offset,hex(h.u.reg_read(UC_X86_REG_EIP)),trace);raise
   cases.append({'kind':kind,'targetMoving':targetMoving,'marked':marked,'offset':offset,'result':{'targetPosition':[h.r(0x20480c+i*4) for i in range(3)],'targetPending':[h.r(0x204190+i*4) for i in range(3)],'projectilePosition':[h.r(0x20680c+i*4) for i in range(3)],'projectileTarget':h.r(0x20616c),'captured':bool(h.r(0x2040c0)&0x80),'trace':list(trace)}})
   if kind=='bubble' and not marked:
    h.w(0x44b5a0,3);h.call(0x439140);cases[-1]['second']={'targetPosition':[h.r(0x20480c+i*4) for i in range(3)],'targetPending':[h.r(0x204190+i*4) for i in range(3)],'age':h.r(0x206010)}
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_player_projectile_order.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-player-projectile-order.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'managerUpdates':len(cases)})
