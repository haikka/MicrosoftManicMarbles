#!/usr/bin/env python3
"""Execute actual milk flight with empty collision list and arena predicate.

Projection/sprite/depth sorting only are bypassed. Original lookup, integration,
normalization, target lookup, bounds and target pending-force writes execute.
Initial ages include0/74/75/76/1000; stored angles include signed wrap cases.
"""
from pathlib import Path
import hashlib,json,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb'
h=NativeHarness(exe);h.trig();rng=random.Random(2100);Q=65536
def hook(uc,entry,size,user):
 bypass={0x4239a0:8,0x41d210:4,0x41a2a0:8}
 if entry in bypass:
  sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+bypass[entry]);uc.reg_write(UC_X86_REG_EAX,0)
h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4db350,-2424)
for address,value in [(0x4deb20,-8*Q),(0x4deb24,-8*Q),(0x4deb28,8*Q),(0x4deb2c,8*Q)]:h.w(address,value)
cases=[]
for n in range(240):
 arena=[1,5,8][n%3];tick=n%8;age=[0,74,75,76,1000][n%5];angle=rng.randrange(0x1000000)
 if n%11==1:angle=[-65536,-670221,-983040][(n//11)%3]
 position=[rng.randrange(-8*Q,8*Q),rng.randrange(-8*Q,8*Q),rng.randrange(-Q,4*Q)]
 direction=[h.call(0x40b020,[angle]),h.call(0x40b000,[angle]),0]
 target=[rng.randrange(-8*Q,8*Q),rng.randrange(-8*Q,8*Q),position[2]+[-Q,0,Q][n%3]]
 pending=[rng.randrange(-1000,1001) for _ in range(3)];targetPending=[123,456,rng.randrange(-1000,1001)]
 actor={'position':position,'direction':direction,'speed':0x570a,'pending':pending}
 h.actor(0x202000,actor);h.actor(0x204000,{'position':[0,0,0],'direction':[Q,0,0],'speed':0});h.actor(0x206000,{'position':target,'direction':[Q,0,0],'speed':0})
 # The raw first vertex is from actual milk mesh0x44e2b8, not a rotated point.
 h.w(0x202804,0x209000);h.u.mem_write(0x209000,h.pe.get_data(0x4e2b8,64))
 for frame in range(72):h.w(0x20a000+frame*4,frame*65536)
 h.w(0x2040e0,0x20a000);h.w(0x204010,0x400 if n%5 else 0)
 for slot,ptr in enumerate([0x204000,0x206000,0,0]):h.w(0x4e0fe0+slot*4,ptr)
 h.w(0x202010,age);h.w(0x202168,0);h.w(0x20216c,1 if n%7 else -1);h.w(0x202170,angle);h.w(0x202028,0xe666);h.w(0x20200c,0x20000000)
 h.w(0x44b5a0,tick);h.w(0x4deb04,{1:0x439520,5:0x40c700,8:0x427ab0}[arena])
 for i,v in enumerate(pending):h.w(0x202190+4*i,v)
 for i,v in enumerate(targetPending):h.w(0x206190+4*i,v)
 h.call(0x4353b0,[0x202000])
 cases.append({'arena':arena,'tick':tick,'age':age,'held':bool(n%5),'targetSlot':1 if n%7 else -1,'angle':angle,'actor':actor,'target':target,'targetPending':targetPending,'result':{'position':[h.r(0x20280c+4*i) for i in range(3)],**h.state(0x202000),'angle':h.r(0x202170),'frame':h.r(0x202104)//65536,'remove':h.r(0x20200c)<0,'targetPending':[h.r(0x206190+4*i) for i in range(3)]}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases}
(root/'analysis/native_milk_flight.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-milk-flight.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'milkFlightCases':len(cases)})
