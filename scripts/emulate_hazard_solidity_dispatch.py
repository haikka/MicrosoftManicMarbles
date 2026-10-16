#!/usr/bin/env python3
"""Execute unhooked421d10 with real bumper, glass and platform-side callbacks.

Current actor and hazard solidity bits vary independently. Only presentation
and cosmetic shard allocation helpers are bypassed; dispatcher/contact code runs.
"""
from pathlib import Path
import json,hashlib,itertools
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();player=0x202000;hazard=0x204000;cases=[];calls=[]
skip={0x4239a0:8,0x41d210:4,0x41a0a0:12,0x43b320:4};callbacks={'bumper':0x439d30,'glass':0x43ac10,'platformSide':0x40ccb0}
def hook(u,a,size,data):
 if a in callbacks.values():calls.append(hex(a));return
 sp=u.reg_read(UC_X86_REG_ESP);u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+skip[a]);u.reg_write(UC_X86_REG_EAX,0)
for address in [*skip,*callbacks.values()]:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
for n in range(40):h.w(0x4bd9d0+n*4,0)
for kind,solid,hazardSolid,z in itertools.product(callbacks,[False,True],[False,True],[0,100000]):
 position={'bumper':[32768,4*65536,z],'glass':[32768,8*65536,z],'platformSide':[80000,0,z]}[kind];h.actor(player,{'species':0,'direction':[0,65536,0],'speed':19000,'position':position});h.w(player,hazard);h.w(player+0xc,0x20000000 if solid else 0);h.w(player+0x4c8,0x400000)
 h.actor(hazard,{'species':0x1001 if kind=='bumper' else 0x5004 if kind=='platformSide' else 0x1002,'diameter':2*65536,'direction':[0,0,0],'speed':0,'position':[0,4*65536 if kind=='bumper' else 8*65536 if kind=='glass' else 0,0]});h.w(hazard,0);h.w(hazard+0xc,0x20000000 if hazardSolid else 0);h.w(hazard+0x4c,callbacks[kind]);h.w(hazard+0x38,-13107)
 if kind=='glass':h.w(hazard+0xfc,0x400000);h.w(0x4deb2c,8*65536)
 if kind=='platformSide':
  h.w(hazard+0x804,0x204a00)
  for n in range(4):h.w(0x204a08+n*16,0x24000)
 calls.clear();before=h.state(player);result=h.call(0x421d10,[player]);assert bool(calls)==(solid and hazardSolid);after=h.state(player)
 if not solid:assert after==before and [h.r(player+0x80c+n*4) for n in range(3)]==position
 cases.append({'kind':kind,'actorSolid':solid,'hazardSolid':hazardSolid,'z':z,'dispatchResult':result,'callbacks':list(calls),'position':[h.r(player+0x80c+n*4) for n in range(3)],'state':after})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases};(root/'analysis/native_hazard_solidity_dispatch.json').write_text(json.dumps(report,indent=2)+'\n');print({'dispatcherCalls':len(cases),'actualContactCallbacks':sum(len(c['callbacks']) for c in cases)})
