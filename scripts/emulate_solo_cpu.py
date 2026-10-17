#!/usr/bin/env python3
"""Actual 0x40efa0 surviving-CPU branch, including root waypoint selection and RNG.

One live slot and empty hazard list. Only rand's return is supplied; input clear,
wrapper counts, state/goal/deadline writes and input result execute natively.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];h=NativeHarness(root/'original/Mmarbles/App/marbles.mmb');h.trig();calls=0;value=0;cases=[]
def rand(u,a,size,data):
 global calls
 calls+=1;sp=u.reg_read(UC_X86_REG_ESP);u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EAX,value)
h.u.hook_add(UC_HOOK_CODE,rand,begin=0x43bbc0,end=0x43bbc0)
for n in range(96):
 slot=n%4;arena=[1,5,8][n%3];tick=100+n;frame=(n*193)&32767;value=(n*507+19)&32767;calls=0;ptr=0x202000
 h.actor(ptr,{'species':0,'direction':[65536,0,0],'speed':0,'position':[65536,-65536,0]});before={'state':[1,0x10,0x40][n%3],'index':n%4,'target':(slot+1)%4,'deadline':77,'goal':[123,456]}
 for key,off in [('state',0x514),('index',0x510),('target',0x520),('deadline',0x51c)]:h.w(ptr+off,before[key])
 h.w(ptr+0x524,123);h.w(ptr+0x528,456);h.w(ptr+0x540,4)
 for j in range(4):h.w(0x4e0fe0+j*4,ptr if j==slot else 0);h.w(0x4f70d0+j*52,7)
 for a,v in [(0x4566b0,0),(0x45663c,-1),(0x44b118,-1),(0x456654,0),(0x4566d0,0),(0x456650,h.r(0x44b040+8*arena)),(0x44b5a0,tick),(0x4e146c,frame)]:h.w(a,v)
 h.call(0x40efa0,[slot]);after={key:h.r(ptr+off) for key,off in [('state',0x514),('index',0x510),('target',0x520),('deadline',0x51c)]};after['goal']=[h.r(ptr+0x524),h.r(ptr+0x528)];cases.append({'slot':slot,'arena':arena,'tick':tick,'frameRandom':frame,'random':value,'calls':calls,'before':before,'after':after,'mask':h.r(0x481fe8+slot*60)})
report={'scope':__doc__,'executableSha256':hashlib.sha256((root/'original/Mmarbles/App/marbles.mmb').read_bytes()).hexdigest(),'cases':cases}
for name in ['analysis/native_solo_cpu.json','tests/fixtures/native-solo-cpu.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'cases':len(cases),'calls':sum(c['calls'] for c in cases)})
