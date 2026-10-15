#!/usr/bin/env python3
"""Original scream-wave and milk-attachment lifecycle callbacks.

Only projection/depth and emitted milk-particle construction are bypassed;
the callback lifetime, target lookup and deletion flags execute unmodified.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);particles=[];cases=[]
skip={0x41d210:4,0x4239a0:8,0x434ff0:8}
def hook(uc,entry,size,user):
 if entry not in skip:return
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry==0x434ff0:particles.append(True)
 uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+skip[entry]);uc.reg_write(UC_X86_REG_EAX,0)
h.u.hook_add(UC_HOOK_CODE,hook)
for kind,values in [('screamWave',[0x51e,0x7000,0x7fff,0x8000]),('milkAttachment',[0,6,7,8])]:
 for initial in values:
  for present in [False,True]:
   h.actor(0x202000,{'position':[0,0,0],'direction':[0,0,0],'speed':0});h.w(0x202804,0x206000);h.w(0x202808,0x207000);h.w(0x202010,initial);h.w(0x20216c,1);h.w(0x4e0fe4,0x204000 if present else 0);steps=[]
   for _ in range(16):
    particles.clear();h.call(0x433d00 if kind=='screamWave' else 0x435360,[0x202000]);steps.append({'value':h.r(0x202010),'removePending':bool(h.r(0x20200c)&0x80000000),'particle':bool(particles)})
    if steps[-1]['removePending']:break
   cases.append({'kind':kind,'initial':initial,'targetPresent':present,'steps':steps})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_passive_effects.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-passive-effects.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'passiveSequences':len(cases),'callbacks':sum(len(c['steps']) for c in cases)})
