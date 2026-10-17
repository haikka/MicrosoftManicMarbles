#!/usr/bin/env python3
"""Actual4160d0 entry/415fc0 forced callback with retained flattened animation.

Projection/depth are bypassed; native animation dispatch42ab30 and42abe0 execute.
Controlled frame offsets distinguish retained phase/base; no renderer claim.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();cases=[]
skip={0x43bbc0:0,0x419220:4,0x419830:4,0x423b00:8,0x4239a0:8}
def hook(u,a,size,data):
 if a not in skip:return
 sp=u.reg_read(UC_X86_REG_ESP);u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+skip[a]);u.reg_write(UC_X86_REG_EAX,1996 if a==0x43bbc0 else 0)
for a in skip:h.u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
h.w(0x4db350,-2424)
for phase in [0,0x7ffff,0xbffff,0x310000,0x318000,0x350000,-0x20000]:
 for solid in [False,True]:
  h.actor(0x202000,{'direction':[0,0,0],'speed':0,'position':[65536,0,0]});h.w(0x20200c,0x20000000 if solid else 0);h.w(0x202804,0x20d000);h.w(0x202808,0x20e000);h.w(0x20d010,0x11999);h.w(0x2020e0,0x20f000);h.w(0x2020e4,0x3000000);h.w(0x202444,12);h.w(0x2020cc,phase);h.w(0x2024b8,0x100)
  for i in range(100):h.w(0x20f000+i*4,i*100)
  def snapshot():return {'phase':h.r(0x2020cc),'meshDiameter':h.r(0x20d010),'shadowFlags':h.r(0x2024b8)&0xffffffff,'solid':bool(h.r(0x20200c)&0x20000000),'frame':(h.r(0x202064)-0x3000000)//100}
  h.call(0x4160d0,[0x202000]);entry=snapshot();rows=[]
  for tick in range(12):h.call(0x415fc0,[0x202000]);rows.append(snapshot())
  cases.append({'phase':phase,'solid':solid,'base':12,'entry':entry,'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases};(root/'tests/fixtures/native-nuke-interruptions.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'entries':len(cases),'updates':sum(len(c['rows']) for c in cases)})
