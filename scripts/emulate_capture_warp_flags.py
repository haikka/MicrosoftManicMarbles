#!/usr/bin/env python3
"""Original433060 attach,432eb0 expiry,4334a0 destroy: independent sprite bit0x80.

Projection/list-unlink/free helpers are bypassed on destroy; flag code executes.
Two/three overlapping attachments prove that one expiry clears the shared bit
without counting other live attachments.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);victim=0x204000;owner=0x202000
skip={0x423900:4,0x414720:4,0x439320:4}
def hook(u,a,size,data):
 sp=u.reg_read(UC_X86_REG_ESP);u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+skip[a])
for address in skip:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
cases=[]
for base in [0,4,0x44,0x104]:
 h.actor(owner,{'species':5,'direction':[0,0,0],'speed':0});h.actor(victim,{'species':0,'direction':[0,0,0],'speed':0});h.w(victim+0xc0,base);h.w(0x4e0fe0,owner);h.w(0x4e0fe4,victim);steps=[]
 for i in range(3):h.actor(0x206000+i*0x2000,{'species':0x1be,'direction':[0,0,0],'speed':0});h.w(0x206168+i*0x2000,0);h.w(0x20616c+i*0x2000,1)
 for action,index in [('attach',0),('attach',1),('expire',0),('attach',2),('destroy',1),('destroy',0),('destroy',2)]:
  obj=0x206000+index*0x2000
  if action=='expire':h.w(obj+0x10,90)
  h.call({'attach':0x433060,'expire':0x432eb0,'destroy':0x4334a0}[action],[obj]);steps.append({'action':action,'index':index,'spriteFlags':h.r(victim+0xc0)&0xffffffff})
 cases.append({'baseFlags':base,'steps':steps})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for path in ['analysis/native_capture_warp_flags.json','tests/fixtures/native-capture-warp-flags.json']:(root/path).write_text(json.dumps(report,indent=2)+'\n')
print({'sequences':len(cases),'callbacks':sum(len(c['steps']) for c in cases)})
