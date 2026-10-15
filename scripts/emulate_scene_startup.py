#!/usr/bin/env python3
"""Original three arena constructors with supplied asset-load/platform boundaries.

Executes actual player/camera/playfield/hazard constructors, list insertion and
AI initialization and240 global input/list updates per roster/arena. Real RNG
and sprite/mesh projection execute; no Windows or pixel drawing.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';cases=[]
for arena,entry in [(1,0x439820),(5,0x40c5a0),(8,0x420df0)]:
 for character in [0,2,5,8]:
  h=NativeHarness(exe);h.trig();h.u.mem_map(0x2000000,0x4000000);heap=0x2000000;assets=0x3000000;trace=[];boundaries=[];draws=[]
  skip={0x423900:4,0x4058a0:4,0x43bb40:0,0x41d4f0:4,0x4238e0:8,0x4239a0:8,0x4239d0:8,0x41a2a0:8,0x405770:12,0x42d560:4,0x423b00:8,0x42d6b0:4,0x42d6f0:0,0x43be90:0,0x42d530:4,0x42d590:4}
  def finish(u,sp,pop,value=0):u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
  def hook(u,a,size,data):
   global heap
   trace.append(a)
   if len(trace)>40:trace.pop(0)
   if a==0x43bbe9:draws.append({'caller':hex(h.r(u.reg_read(UC_X86_REG_ESP))),'seed':h.r(0x44fe3c)&0xffffffff,'value':u.reg_read(UC_X86_REG_EAX)})
   if a not in [0x43be10,0x438170,0x41eca0,0x43bbf0,0x42ab30,*skip]:return
   sp=u.reg_read(UC_X86_REG_ESP)
   if a==0x43be10:
    n=h.r(sp+4);p=heap;heap+=(n+15)&~15;assert heap<0x2f00000;u.mem_write(p,b'\0'*n);finish(u,sp,0,p)
   elif a==0x438170:finish(u,sp,12,0x2f00000+h.r(sp+4)*0x100)
   elif a==0x41eca0:
    out=h.r(sp+8)
    for i in range(9):h.w(out+i*4,assets+i*0x40000)
    boundaries.append('supplied nine bitmap allocations');finish(u,sp,8,1)
   elif a==0x43bbf0:u.mem_write(h.r(sp+4),b'\0');finish(u,sp,0,h.r(sp+4))
   elif a==0x42ab30:
    if h.r(h.r(sp+4)+0x88):return
    finish(u,sp,8)
   else:finish(u,sp,skip[a],100 if a==0x423b00 else 0)
  for address in [0x43bbe9,0x43be10,0x438170,0x41eca0,0x43bbf0,0x42ab30,*skip]:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
  h.call(0x414760);h.call(0x4123c0,[arena]);h.w(0x44b190,0);h.w(0x44fe3c,1996);h.w(0x4e146c,h.call(0x43bbc0));draws.clear()
  for slot,species in enumerate([character]+[c for c in [0,2,5,8] if c!=character]):h.w(0x4f70cc+slot*52,species);h.w(0x4f70d0+slot*52,1 if slot==0 else 7)
  try:h.call(entry)
  except Exception:
   print('arena',arena,'last boundaries',*[hex(a) for a in trace]);raise
  objects=[];ptr=h.r(0x4bdc38)
  while ptr:
   objects.append({'address':ptr,'priority':h.r(ptr+8),'type':h.r(ptr+0x14),'callback':hex(h.r(ptr+0x1c)&0xffffffff),'position':[h.r(h.r(ptr+0x24)+12+j*4) for j in range(3)] if h.r(ptr+0x24) else None});ptr=h.r(ptr)
   assert len(objects)<100
  rows=[];initial_draws=list(draws)
  for tick in range(1,241):
   draws.clear();h.w(0x44b5a0,tick);frame=h.call(0x43bbc0);h.w(0x4e146c,frame);h.w(0x4f70d0,0)
   try:h.call(0x425420);h.w(0x4f70d0,1);h.call(0x439140)
   except Exception:
    print('update fault arena',arena,'tick',tick,'trace',*[hex(a) for a in trace]);raise
   actors=[]
   for slot in range(4):
    ptr=h.r(0x4e0fe0+slot*4)
    actors.append(None if not ptr else {'position':[h.r(h.r(ptr+0x24)+12+j*4) for j in range(3)],**h.state(ptr),'cool':[h.r(ptr+0x564+j*16) for j in range(4)],'heading':h.r(ptr+0x4c8),'projected':[h.r(h.r(h.r(ptr+0x24)+8)+j*4) for j in range(4)],'callback':hex(h.r(ptr+0x1c)&0xffffffff),'active':h.r(ptr+0x10)&0x3fffffff,'navigation':{'state':h.r(ptr+0x514),'index':h.r(ptr+0x510),'target':h.r(ptr+0x520),'goal':[h.r(ptr+0x524),h.r(ptr+0x528)],'deadline':h.r(ptr+0x51c)}})
   camera=h.r(0x4e0b3c);rows.append({'tick':tick,'frameRandom':frame,'seed':h.r(0x44fe3c)&0xffffffff,'randomCalls':list(draws),'actors':actors,'camera':{'eye':[h.r(camera+j*4) for j in range(3)],'target':[h.r(camera+12+j*4) for j in range(3)],'matrix':[h.r(camera+56+j*4) for j in range(16)]}})
  print('completed',arena,character,flush=True)
  cases.append({'character':character,'initialSeed':1996,'arena':arena,'objects':objects,'randomCalls':initial_draws,'seed':initial_draws[-1]['seed'],'boundaries':boundaries,'rows':rows})
report={'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'arenas':cases};(root/'analysis/native_scene_startup.json').write_text(json.dumps(report,separators=(',',':'))+'\n');(root/'tests/fixtures/native-scene-startup.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print([{'arena':c['arena'],'objects':len(c['objects']),'draws':len(c['randomCalls'])} for c in cases])
