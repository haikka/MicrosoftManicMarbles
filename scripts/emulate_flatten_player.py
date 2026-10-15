#!/usr/bin/env python3
"""Complete0x415e20 Wiggly control/animation/surface/integration on flat floor.

Only projection/depth list helpers are bypassed. Actual input/ability callbacks,
0x42ab30 animation dispatch, surface, empty contact list, integrator and native
normalization execute. No Windows input, startup or full-engine trace.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);trace=[]
skip={0x423b00:8,0x4239a0:8,0x4239d0:8,0x419220:4}
def hook(uc,entry,size,user):
 if entry in [0x415a60,0x42ab30,0x4181e0,0x427b40,0x421d10,0x4155b0]:trace.append(hex(entry))
 if entry in skip:
  sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+skip[entry]);uc.reg_write(UC_X86_REG_EAX,100 if entry==0x423b00 else 0)
h.u.hook_add(UC_HOOK_CODE,hook)
for i in range(32):h.w(0x4bd9d0+i*4,0)
h.w(0x4bdbbc,0x20f000);stats=json.loads((root/'analysis/character_tables.json').read_text())[0]['stats_raw'];cases=[]
for held in [1,4,14,40,42]:
 h.actor(0x202000,{'species':0,'diameter':0xcf5c,'direction':[0,0,0],'speed':0,'position':[0,0,0]});h.w(0x20200c,0x20000000);h.w(0x202440,0x20b000);h.w(0x2024f4,0x20c000);h.w(0x202804,0x20d000);h.w(0x202808,0x20e000);h.w(0x2020e0,0x44d428);h.w(0x2020d8,0x42abe0);h.w(0x20d010,0xe666)
 for i,v in enumerate(stats):h.w(0x202544+i*4,v)
 rows=[];last=0
 for tick in range(held+14):
  mask=0x20 if tick<held else 0;h.w(0x20b024,mask);h.w(0x20b038,mask^last);last=mask;trace.clear();h.call(0x415e20,[0x202000]);rows.append({'mask':mask,'trace':list(trace),'position':[h.r(0x20280c+i*4) for i in range(3)],**h.state(0x202000),'phase':h.r(0x2020cc),'cooldown':h.r(0x202594),'solid':bool(h.r(0x20200c)&0x20000000),'active':bool(h.r(0x202010)&0x800),'closing':bool(h.r(0x202010)&0x20),'diameter':h.r(0x202028),'meshDiameter':h.r(0x20d010)})
 cases.append({'held':held,'rows':rows})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'stats':stats,'cases':cases};(root/'analysis/native_flatten_player.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-flatten-player.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'sequences':len(cases),'playerCallbacks':sum(len(c['rows']) for c in cases)})
