#!/usr/bin/env python3
"""Execute original41f540 prefix to recover all19 GUI animator descriptors.

Original424830 construction,424960 registration and424c00/424c60 setters execute.
Only allocation, bitmap loading/registering and background boundaries are supplied.
Stops before input/navigation graph construction; does not validate its ambient
RNG loop, biographies, mouse/keyboard controls or Windows rendering.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.u.mem_map(0x300000,0x100000);heap=0x300000;art={};nodes=[]
def allocate(size):
 global heap
 p=heap;heap+=(size+15)&~15;h.u.mem_write(p,bytes(size));return p
def hook(uc,a,size,user):
 sp=uc.reg_read(UC_X86_REG_ESP);args=[h.r(sp+4+i*4)&0xffffffff for i in range(6)];v=0
 if a==0x424c60:
  nodes.append(args[0])
  if args[1]==100:uc.emu_stop()
  return
 if a==0x42a190:v=allocate(args[0]);pop=4
 elif a==0x403670:
  v=allocate(0x60);art[v]=bytes(uc.mem_read(args[0],50)).split(b'\0')[0].decode().upper();pop=24
  for off,value in {8:args[1],12:args[2],16:args[3],20:args[4],0x2c:args[3],0x30:args[4]}.items():h.w(v+off,value)
 elif a==0x403730:v=args[0];h.w(v,h.r(v)|8);pop=4
 else:pop=4
 uc.reg_write(UC_X86_REG_EAX,v);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+pop)
hooks={}
for a in [0x42a190,0x403670,0x403730,0x4294e0,0x424c60]:hooks[a]=h.u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
h.reset_fpu();h.w(0x21f000,0x100010);h.u.reg_write(UC_X86_REG_ESP,0x21f000);h.u.emu_start(0x41f540,0x100010,count=2000000)
assert len(nodes)==19
# The final interval setter is the stop boundary; record its actual argument.
rows=[]
for i,node in enumerate(nodes):
 a=h.r(node+0x24);rows.append({'name':art[a],'count':h.r(node+0x38),'period':100 if i==18 else h.r(node+0x3c),'flags':h.r(node),'columns':h.r(node+0x40),'size':[h.r(a+16),h.r(a+20)],'position':[h.r(a+8),h.r(a+12)]})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'animators':rows}
(root/'tests/fixtures/native-selection-construction.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':print(json.dumps(rows,indent=2))
