#!/usr/bin/env python3
"""Original gameplay/GUI/widget sound-handle allocation and gameplay admission.

42d460,42d370,42b770,42d560,42d530 and138d0/13730 execute original instructions.
The PCM/DirectSound loader boundary records requested resource/copy count and
supplies a single fake COM buffer; status and Play are supplied COM boundaries.
No sound output, resampling, volume or buffer-loss recovery is emulated.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.u.mem_map(0x300000,0x100000);heap=0x300000;handles={};allocations=[];calls=[];status=0
vtable=0x20e000;h.w(vtable+0x24,0x210100);h.w(vtable+0x30,0x210200)
def ret(pop,value=0):
 sp=h.u.reg_read(UC_X86_REG_ESP);h.u.reg_write(UC_X86_REG_EAX,value);h.u.reg_write(UC_X86_REG_EIP,h.r(sp));h.u.reg_write(UC_X86_REG_ESP,sp+4+pop)
def hook(uc,a,size,user):
 global heap
 sp=uc.reg_read(UC_X86_REG_ESP);args=[h.r(sp+4+i*4)&0xffffffff for i in range(4)]
 if a==0x4131b0:
  name=bytes(uc.mem_read(args[1],50)).split(b'\0')[0].decode();desc=heap;buffer=heap+0x40;heap+=0x100;h.w(desc+8,args[2]);h.w(desc+0x10,buffer);h.w(buffer,vtable);handles[desc]=name;handles[buffer]=name;allocations.append({'name':name,'copies':args[2],'handle':desc});ret(12,desc)
 elif a==0x210100:h.w(args[1],status);calls.append({'op':'status','name':handles[args[0]],'status':status});ret(8)
 else:calls.append({'op':'play','name':handles[args[0]],'flags':args[3]});ret(16)
for a in [0x4131b0,0x210100,0x210200]:h.u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
h.call(0x42d460);gameplay=allocations.copy();allocations=[];h.call(0x42d370);gui=allocations.copy();allocations=[]
for widget in [0x202000,0x203000,0x204000]:h.call(0x42b770,[widget,0x14])
widgets=allocations.copy();rows=[]
for i,resource in enumerate(gameplay):
 for status in [0,1]:
  calls=[];h.call(0x42d560,[i]);rows.append({'index':i,'name':resource['name'],'status':status,'loop':False,'calls':calls})
for status in [0,1]:
 calls=[];h.call(0x42d530,[0]);rows.append({'index':0,'name':'TICK','status':status,'loop':True,'calls':calls})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'gameplay':gameplay,'gui':gui,'widgets':widgets,'rows':rows};(root/'tests/fixtures/native-audio-handles.json').write_text(json.dumps(report,indent=2)+'\n');print({'gameplayHandles':len(gameplay),'guiHandles':len(gui),'independentWidgetHandles':len(widgets),'admissionCases':len(rows),'allCopiesOne':all(r['copies']==1 for r in [*gameplay,*gui,*widgets])})
