#!/usr/bin/env python3
"""Complete player updates with a tracked charge and distinct stored heading.

Original0x415e20 and all control/physics/primary animation execute. Presentation
and auxiliary sprites are bypassed. Target is present but not linked for body
contact; terrain is flat. No AI or Windows startup executes.
"""
from pathlib import Path
from itertools import product
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);h.call(0x4151a0,[32,65536]);h.u.mem_map(0x300000,0x100000);heap=0x300000;stats=json.loads((root/'analysis/character_tables.json').read_text())[0]['stats_raw'];cases=[]
skip={0x423b00:8,0x4239a0:8,0x4239d0:8,0x4238e0:8,0x419220:4,0x41d210:4,0x41a2a0:8}
def hook(uc,entry,size,user):
 global heap
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry==0x43be10:
  size=h.r(sp+4);ptr=heap;heap+=(size+15)&~15;uc.mem_write(ptr,b'\0'*size);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,ptr)
 elif entry in skip or (entry==0x42ab30 and h.r(sp+4)!=0x202050):
  uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+(8 if entry==0x42ab30 else skip[entry]));uc.reg_write(UC_X86_REG_EAX,100 if entry==0x423b00 else 0)
h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4bdbbc,0x20f000);h.w(0x44b5a0,1)
for previous,targetHeading,motionHeading,remaining in product([0,0x200000,0x600000,0xe00000],[0,0x200000,0x400000,0xc00000],[0,0x600000,0xa00000],[30,20,16,15]):
 heap=0x300000;h.w(0x4bdc38,0);h.w(0x4bdc3c,0);direction=[h.call(0x40b020,[motionHeading]),h.call(0x40b000,[motionHeading]),0];target=[h.call(0x40b020,[targetHeading])*12,h.call(0x40b000,[targetHeading])*12,0]
 h.actor(0x202000,{'species':0,'diameter':0xcf5c,'position':[0,0,0],'direction':direction,'speed':5000,'active':1|0x20000});h.actor(0x204000,{'species':2,'position':target,'direction':[0,0,0],'speed':0});h.w(0x20200c,0x20000000);h.w(0x202440,0x20b000);h.w(0x20b024,0);h.w(0x20b038,0);h.w(0x2024f4,0x20c000);h.w(0x202804,0x20d000);h.w(0x202808,0x20e000);h.w(0x2020e0,0x44d428);h.w(0x2020d8,0x42abe0);h.w(0x2024c8,previous)
 for i,v in enumerate(stats):h.w(0x202544+i*4,v)
 h.w(0x202564,remaining)
 for i,ptr in enumerate([0x202000,0x204000,0,0]):h.w(0x4e0fe0+i*4,ptr)
 h.call(0x415e20,[0x202000]);cases.append({'previous':previous,'target':target,'direction':direction,'speed':5000,'remaining':remaining,'result':{'position':[h.r(0x20280c+i*4) for i in range(3)],**h.state(0x202000),'remaining':h.r(0x202564),'charging':bool(h.r(0x202010)&0x80),'heading':h.r(0x2024c8)}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_charge_player.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-charge-player.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'completeChargeUpdates':len(cases)})
