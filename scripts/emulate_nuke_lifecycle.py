#!/usr/bin/env python3
"""Execute original bomb flight and end-controller list scheduling; presentation stubs only."""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig()
skip={0x41d210:4,0x41a0a0:12,0x419e90:8,0x430c10:4}
def presentation(uc,entry,size,user):
 if entry in skip:
  sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+skip[entry]);uc.reg_write(UC_X86_REG_EAX,0)
h.u.hook_add(UC_HOOK_CODE,presentation)
for cell in range(18*18):h.w(0x4db358+cell*44,0x428710)
h.w(0x4deb0c,0);flights=[]
for start in [3900,3916,3920,3964]:
 h.actor(0x202000,{'direction':[0,0,0],'speed':0,'position':[0,0,10*65536]});h.w(0x202804,0x206000);h.w(0x202808,0x207000);h.w(0x2021c4,0x208000);h.w(0x20203c,0x11a9)
 for tick in range(start,start+32):
  before={'x':h.r(0x20280c),'y':h.r(0x202810),'z':h.r(0x202814),'amplitude':h.r(0x20203c)};h.w(0x44b5a0,tick);h.call(0x436290,[0x202000]);after={'x':h.r(0x20280c),'y':h.r(0x202810),'z':h.r(0x202814),'amplitude':h.r(0x20203c)};flights.append({'tick':tick,'before':before,'after':after,'velocity':[h.r(0x202184),h.r(0x20218c)]})
# Real list walker invokes the real phase and final scene-stop callbacks.
h.u.mem_write(0x202000,b'\0'*0x100);h.w(0x20201c,0x436030);h.w(0x4bdc38,0x202000);h.w(0x4f70b0,0x210000);h.w(0x210034,0);h.w(0x4bdbd4,0);end=[]
for tick in range(1,110):
 h.call(0x439140);end.append({'tick':tick,'phase':h.r(0x202010),'delay':h.r(0x20200c)&0xffff,'closing':h.r(0x20201c)==0x401e60,'finished':h.r(0x4bdbd4)==1,'callback':hex(h.r(0x20201c)&0xffffffff)})
 if h.r(0x4bdbd4)==1:break
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'flights':flights,'end':end,'scope':'Real0x436290 flight,0x436030 phase control,0x439140 list walker and0x436010 stop callback. Only projection/shading helpers bypassed; physical transforms, floor callback, phase state, delay and scene completion execute native code.'}
(root/'analysis/native_nuke_lifecycle.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-nuke-lifecycle.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'flights':len(flights),'endTicks':len(end),'last':end[-1]})
