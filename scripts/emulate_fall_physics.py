#!/usr/bin/env python3
"""Run the actual forced-fall callback with presentation stubs."""
from pathlib import Path
import json,random,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(2001);randomValue=0
# Projected-mesh presentation and sprite animation only. The entry, physics
# integrator, position update and gravity queue execute original instructions.
trace=[]
def hook(uc,entry,size,user):
 trace.append(hex(entry))
 if len(trace)>30:trace.pop(0)
 if entry in [0x43bbc0,0x41d210,0x42ab30,0x423b00,0x4239a0]:
  sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+({0x41d210:4,0x42ab30:8,0x423b00:8,0x4239a0:8}.get(entry,0)));uc.reg_write(UC_X86_REG_EAX,randomValue if entry==0x43bbc0 else 0)
h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4db350,-2424);cases=[]
for n in range(160):
 pos=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536),rng.randrange(-11*65536,3*65536)]
 if n<8:pos[:2]=[[0,0],[0,128],[0,-128],[128,0],[-128,0],[65536,0],[-65536,0],[0,65536]][n]
 actor={'solid':bool(n%3),'position':pos,'direction':[rng.randrange(-65536,65537),rng.randrange(-65536,65537),rng.randrange(-30000,30000)],'speed':rng.randrange(0,30000),'temporary':[rng.randrange(-1000,1001),rng.randrange(-1000,1001),rng.randrange(-3000,1001)]};randomValue=rng.randrange(32768)
 h.actor(0x202000,actor);h.w(0x20200c,0x20000000 if actor['solid'] else 0);h.w(0x202804,0x206000);h.w(0x202808,0x207000)
 h.w(0x4deb2c,0x80000);entry=h.state(0x202000);steps=[]
 for tick in range(3):
  
  try:h.call(0x4169b0,[0x202000])
  except Exception as e:raise RuntimeError(trace) from e
  steps.append({'position':[h.r(0x20280c+i*4) for i in range(3)],**h.state(0x202000),'remove':bool(h.r(0x20200c)&0x80000000)})
 cases.append({'actor':actor,'random':randomValue,'entry':entry,'steps':steps})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases,'scope':'Actual0x4169b0 forced-fall callback including real0x4155b0 integration, temporary gravity and removal mark. Rand supplied; projection/sprite animation/depth-sort helpers bypassed. No gameplay math, positions, gravity writes or normalization bypassed.'}
(root/'analysis/native_fall_physics.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-fall-physics.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'entries':len(cases),'actorSteps':sum(len(c['steps']) for c in cases)})
