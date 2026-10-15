#!/usr/bin/env python3
"""Original allocation/insertion/reprioritization and manager traversal.

Allocator supplied; synthetic recording callbacks execute RET4. No gameplay
callback is substituted in a gameplay run: this isolates list ordering itself.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.u.mem_map(0x300000,0x100000);h.u.mem_write(0x100100,bytes.fromhex('c20400'));heap=0x300000;order=[];rng=random.Random(3300);cases=[]
def hook(uc,entry,size,user):
 global heap
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry==0x100100:order.append(h.r(h.r(sp+4)+0x14))
 if entry!=0x43be10:return
 value=heap;heap+=(h.r(sp+4)+15)&~15;uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,value)
h.u.hook_add(UC_HOOK_CODE,hook)
for n in range(80):
 heap=0x300000;h.w(0x4bdc38,0);h.w(0x4bdc3c,0);objects=[]
 for i in range(1+n%12):
  kind=rng.choice(['spit','milk','bubble','capture','controller']);ptr=h.call(0x4392b0,[0x50,0x100100]);h.w(ptr+0x14,i)
  if kind!='spit':h.call(0x439120,[ptr,0x200])
  objects.append({'kind':kind,'objectId':i})
 order.clear();h.call(0x439140);cases.append({'objects':objects,'result':list(order)})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_effect_order.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-effect-order.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'listTraversals':len(cases)})
