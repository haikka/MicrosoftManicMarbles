#!/usr/bin/env python3
"""Original complete player-pair callbacks with forced-fall actor callback/floor fields."""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_MEM_INVALID
from unicorn.x86_const import UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.w(0x4bd9d0+15*4,0);cases=[]
def fault(uc,access,address,size,value,user):print('fault',hex(uc.reg_read(UC_X86_REG_EIP)),hex(address),mask,angle,dz);return False
h.u.hook_add(UC_HOOK_MEM_INVALID,fault)
for mask in [1,2,3]:
 for angle in [0,0x200000,0x600000,0xa00000]:
  for dz in [0,10000,-10000]:
   for height in [-10000,0,10000]:
    actors=[]
    for n,addr in enumerate([0x202000,0x204000]):
     falling=bool(mask&(1<<n));actor={'species':2,'flags':0xa05,'active':0,'floor':-99*65536 if falling else 0,'direction':[h.r(0x4f20a0+4*(((angle>>14)+256)&1023)),h.r(0x4f20a0+4*((angle>>14)&1023)),dz],'speed':16000+n*3000,'heading':angle,'velocity':[0,0,0],'pending':[100,-200,300],'position':[h.call(0x40b020,[angle])*32768//65536 if n==0 else 0,5*65536+(h.call(0x40b000,[angle])*32768//65536 if n==0 else 0),height if n==0 else 0],'falling':falling};actors.append(actor);h.actor(addr,actor);h.w(addr+0x4f4,addr+0x900);h.u.mem_write(addr+0x900,b'\0'*0x100);h.w(addr+0x1c,0x401140 if falling else 0x401abc);h.w(addr+0x4c8,angle)
     for i,v in enumerate(actor['pending']):h.w(addr+0x190+4*i,v)
    h.call(0x415dc0,[0x202000,0x204000]);cases.append({'actors':actors,'results':[dict(h.state(a),position=[h.r(a+0x80c+4*i) for i in range(3)]) for a in [0x202000,0x204000]]})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases,'scope':'Actual full0x415dc0/0x421e40 player pair callbacks with forced-fall callback and -99 floor context. No hooks. Physics actor fields are isolated; no Windows startup.'}
(root/'analysis/native_fall_contacts.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-fall-contacts.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'pairs':len(cases)})
