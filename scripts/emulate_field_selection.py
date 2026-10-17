#!/usr/bin/env python3
"""Original42ad90 human field-selection construction/navigation/arrow loop.

Actual widgets, circular neighbors, bitmap positions/visibility, animator
registration/restart/stop and424b20 execute. Allocation, resources/text, input,
audio-widget attachment and DirectDraw presentation are supplied boundaries.
Does not execute Windows, CPU roulette or calibrate presentation cadence.
"""
from pathlib import Path
import hashlib,json,struct
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb'
actions={1:8,4:4,5:4,6:8,9:8,12:8,13:8,20:4,21:4,22:1,23:2,40:4,41:8,70:8}
def run(initial,period):
 h=NativeHarness(exe);h.u.mem_map(0x300000,0x100000);heap=0x300000;art={};animators=[];texts=[];rows=[];background=[]
 def alloc(n):
  nonlocal heap
  p=heap;heap+=(n+15)&~15;h.u.mem_write(p,bytes(n));return p
 def string(p):return bytes(h.u.mem_read(p,100)).split(b'\0')[0].decode()
 def ret(pop,value=0):
  sp=h.u.reg_read(UC_X86_REG_ESP);h.u.reg_write(UC_X86_REG_EAX,value&0xffffffff);h.u.reg_write(UC_X86_REG_EIP,h.r(sp));h.u.reg_write(UC_X86_REG_ESP,sp+4+pop)
 trampoline=0x210100;h.u.mem_write(trampoline,b'\xe8'+struct.pack('<i',0x424b20-trampoline-5)+b'\xc2\x04\x00')
 pops={0x42a190:4,0x42a1d0:4,0x403670:24,0x403730:4,0x4037a0:4,0x403b40:32,0x403ba0:4,0x403c10:4,0x403ca0:4,0x4294e0:4,0x42b770:8,0x429730:4,0x4297d0:4,0x43bb40:0}
 def boundary(uc,a,size,user):
  sp=uc.reg_read(UC_X86_REG_ESP);args=[h.r(sp+4+i*4)&0xffffffff for i in range(8)];v=0
  if a==0x424c60:animators.append(args[0]);return
  if a==trampoline+5:
   rows.append({'elapsed':len(rows)*period,'input':actions.get(len(rows),0),'selected':h.r(0x48400c),'arena':h.r(0x44b188),'label':texts[-1]['text'],'arrows':[[h.r(p),h.r(p+0x30),h.r(p+0x34),int(bool(h.r(h.r(p+0x24))&8))] for p in animators],'thumbnails':[[h.r(p+8),h.r(p+12),h.r(p+16),h.r(p+20),int(not(h.r(p)&0x80000000))] for p,d in art.items() if d['name'].startswith('LEVEL')]})
   if len(rows)==96:uc.emu_stop()
   return
  if a==0x42a190:v=alloc(args[0])
  elif a==0x403670:
   v=alloc(0x60);art[v]={'name':string(args[0]),'size':args[3:5]}
   for off,x in {8:args[1],12:args[2],16:args[3],20:args[4],0x2c:args[3],0x30:args[4]}.items():h.w(v+off,x)
  elif a==0x403730:v=args[0];h.w(v,h.r(v)|8)
  elif a==0x4037a0:v=args[0];h.w(v,h.r(v)&~8)
  elif a==0x403b40:v=alloc(0x60);texts.append({'text':string(args[0]),'position':args[1:3],'foreground':args[6]})
  elif a==0x4294e0:background.append(string(args[0]))
  elif a==0x42b770:v=args[0]
  elif a==0x429730:v=actions.get(len(rows),0)
  elif a==0x4297d0:h.w(0x483f90,100000+len(rows)*period);uc.reg_write(UC_X86_REG_EIP,trampoline);return
  elif a==0x43bb40:
   fmt=string(args[1]);count=fmt.count('%');s=(fmt%tuple(args[2:2+count])).encode();h.u.mem_write(args[0],s+b'\0');v=len(s)
  ret(pops[a],v)
 for a in [*pops,0x424c60,trampoline+5]:h.u.hook_add(UC_HOOK_CODE,boundary,begin=a,end=a)
 for address,value in [(0x44fe3c,1996),(0x44b17c,0),(0x4f70d0,5),(0x483ff8,0),(0x48400c,initial),(0x44b188,[1,5,8][initial]),(0x44b190,3),(0x484010,3)]:h.w(address,value)
 h.reset_fpu();h.w(0x21f000,0x100010);h.u.reg_write(UC_X86_REG_ESP,0x21f000);
 try:h.u.emu_start(0x42ad90,0x100010,count=5000000)
 except Exception as error:raise RuntimeError(f'rows={len(rows)} EIP={h.u.reg_read(UC_X86_REG_EIP):x} ESP={h.u.reg_read(UC_X86_REG_ESP):x}') from error
 assert len(rows)==96
 descriptors=[]
 for p in animators:
  a=h.r(p+0x24);descriptors.append({'name':art[a]['name'],'count':h.r(p+0x38),'period':h.r(p+0x3c),'columns':h.r(p+0x40),'size':[h.r(a+16),h.r(a+20)],'position':[h.r(a+8),h.r(a+12)]})
 return {'initial':initial,'period':period,'round':4,'background':background,'animators':descriptors,'labelPosition':texts[0]['position'],'labelColor':texts[0]['foreground'],'rows':rows}
cases=[run(initial,period) for initial in range(3) for period in [10,16]]
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases};(root/'tests/fixtures/native-field-selection.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'cases':len(cases),'updates':sum(len(c['rows']) for c in cases),'arrows':cases[0]['animators'],'first':cases[0]['rows'][0]})
