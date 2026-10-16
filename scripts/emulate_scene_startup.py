#!/usr/bin/env python3
"""Original three arena constructors with supplied asset-load/platform boundaries.

Executes actual player/camera/playfield/hazard constructors, list insertion and
AI initialization and configurable global input/list updates per roster/arena.
Default240-update neutral runs preserve the opening fixture; --input scripted
polls the actual native keyboard branch through a GetAsyncKeyState shim. Real RNG
and sprite/mesh projection execute; no Windows or pixel drawing.
"""
from pathlib import Path
import json,hashlib,argparse
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';cases=[]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ticks',type=int,default=240)
parser.add_argument('--arena',type=int,choices=[1,5,8])
parser.add_argument('--character',type=int,choices=[0,2,5,8])
parser.add_argument('--seed',type=int,default=1996)
parser.add_argument('--input',choices=['neutral','scripted','mixed'],default='neutral')
parser.add_argument('--output',type=Path)
parser.add_argument('--trace-effects',action='store_true')
parser.add_argument('--round-count',type=int,default=0)
parser.add_argument('--stop-at-winner',action='store_true')
parser.add_argument('--trace-tick',type=int)
args=parser.parse_args()
if args.ticks<1 or args.round_count<0:parser.error('ticks must be positive and round count nonnegative')
if (args.ticks!=240 or args.arena or args.character is not None or args.seed!=1996 or args.input!='neutral' or args.round_count or args.stop_at_winner or args.trace_effects or args.trace_tick is not None) and not args.output:parser.error('custom runs require --output to preserve baseline fixtures')
def input_mask(tick):
 if args.input=='neutral' or tick<=56:return 0
 t=tick-57
 if args.input=='mixed':
  direction=[0,0x800,0xa00,0x200,0x600,0x400,0x500,0x100,0x900][(t//17)%9]
  return direction|(1 if t%83<9 else 0)|(2 if t%67<11 else 0)|(4 if t%31<17 else 0)|(32 if 47<=t%97<75 else 0)
 direction=[0x800,0x200,0x400,0x100][(t//40)%4]
 return direction|(4 if t%90<35 else 0)|(1 if 40<=t%110<50 else 0)|(2 if 55<=t%100<62 else 0)|(32 if 70<=t%130<85 else 0)

for arena,entry in [(1,0x439820),(5,0x40c5a0),(8,0x420df0)]:
 if args.arena and arena!=args.arena:continue
 for character in [0,2,5,8]:
  if args.character is not None and character!=args.character:continue
  h=NativeHarness(exe);h.trig();h.u.mem_map(0x2000000,0x4000000);heap=0x2000000;assets=0x3000000;trace=[];boundaries=[];draws=[];human_mask=0;stage_trace=[]
  virtual_keys=[0x26,0x28,0x25,0x27,0x4a,0x20,0x4b,0x4c];key_bits=[0x100,0x200,0x400,0x800,1,2,4,32]
  skip={0x423900:4,0x4058a0:4,0x43bb40:0,0x41d4f0:4,0x4238e0:8,0x4239a0:8,0x4239d0:8,0x41a2a0:8,0x405770:12,0x42d560:4,0x423b00:8,0x42d6b0:4,0x42d6f0:0,0x43be90:0,0x42d530:4,0x42d590:4}
  def finish(u,sp,pop,value=0):u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
  trace_stages={0x415e20,0x415a60,0x416a70,0x415290,0x427b40,0x421d10,0x4155b0,0x419220,0x419830,0x432eb0,0x417310,0x417270,0x416f60,0x4353b0,0x4330c0}
  def hook(u,a,size,data):
   global heap
   if args.trace_tick is not None and a in trace_stages and h.r(0x44b5a0)==args.trace_tick:
    ptr=h.r(u.reg_read(UC_X86_REG_ESP)+4);transform=h.r(ptr+0x24);stage_trace.append({'entry':hex(a),'species':h.r(ptr+0x14),'actor':ptr,'position':[h.r(transform+12+j*4) for j in range(3)],'floor':h.r(ptr+0x1ac),'flags':h.r(ptr+0x10),**h.state(ptr)})
   trace.append(a)
   if len(trace)>40:trace.pop(0)
   if a==0x43bbe9:draws.append({'caller':hex(h.r(u.reg_read(UC_X86_REG_ESP))),'seed':h.r(0x44fe3c)&0xffffffff,'value':u.reg_read(UC_X86_REG_EAX)})
   if a not in [0x43be10,0x438170,0x41eca0,0x43bbf0,0x42ab30,0x100100,*skip]:return
   sp=u.reg_read(UC_X86_REG_ESP)
   if a==0x100100:
    key=h.r(sp+4);down=key in virtual_keys and bool(human_mask&key_bits[virtual_keys.index(key)]);finish(u,sp,4,0x8000 if down else 0);return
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
  for address in [0x43bbe9,0x43be10,0x438170,0x41eca0,0x43bbf0,0x42ab30,0x100100,*skip]:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
  if args.trace_tick is not None:
   for address in trace_stages:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
  h.u.mem_write(0x100100,b'\xc2\x04\x00');h.w(0x4f962c,0x100100);h.w(0x4db34c,0x20d000)
  for i,key in enumerate(virtual_keys):h.w(0x20d000+i*4,key)
  h.call(0x414760);h.call(0x4123c0,[arena]);h.w(0x44b190,args.round_count);h.w(0x44fe3c,args.seed);h.w(0x4e146c,h.call(0x43bbc0));draws.clear()
  for slot,species in enumerate([character]+[c for c in [0,2,5,8] if c!=character]):h.w(0x4f70cc+slot*52,species);h.w(0x4f70d0+slot*52,(5 if args.input!='neutral' else 1) if slot==0 else 7)
  try:h.call(entry)
  except Exception:
   print('arena',arena,'last boundaries',*[hex(a) for a in trace]);raise
  objects=[];ptr=h.r(0x4bdc38)
  while ptr:
   objects.append({'address':ptr,'priority':h.r(ptr+8),'type':h.r(ptr+0x14),'callback':hex(h.r(ptr+0x1c)&0xffffffff),'position':[h.r(h.r(ptr+0x24)+12+j*4) for j in range(3)] if h.r(ptr+0x24) else None});ptr=h.r(ptr)
   assert len(objects)<100
  rows=[];initial_draws=list(draws)
  for tick in range(1,args.ticks+1):
   draws.clear();h.w(0x44b5a0,tick);frame=h.call(0x43bbc0);h.w(0x4e146c,frame);human_mask=input_mask(tick);h.w(0x4f70d0,5 if args.input!='neutral' else 0)
   try:h.call(0x425420);h.w(0x4f70d0,5 if args.input!='neutral' else 1);h.call(0x439140)
   except Exception:
    print('update fault arena',arena,'tick',tick,'trace',*[hex(a) for a in trace]);raise
   actors=[]
   for slot in range(4):
    ptr=h.r(0x4e0fe0+slot*4)
    actors.append(None if not ptr else {'position':[h.r(h.r(ptr+0x24)+12+j*4) for j in range(3)],**h.state(ptr),'spriteFlags':h.r(ptr+0xc0)&0xffffffff,'inputMask':h.r(h.r(ptr+0x440)+0x24),'floor':h.r(ptr+0x1ac),'cool':[h.r(ptr+0x564+j*16) for j in range(4)],'heading':h.r(ptr+0x4c8),'projected':[h.r(h.r(h.r(ptr+0x24)+8)+j*4) for j in range(4)],'callback':hex(h.r(ptr+0x1c)&0xffffffff),'active':h.r(ptr+0x10)&0x3fffffff,'navigation':{'state':h.r(ptr+0x514),'index':h.r(ptr+0x510),'target':h.r(ptr+0x520),'goal':[h.r(ptr+0x524),h.r(ptr+0x528)],'deadline':h.r(ptr+0x51c)}})
   camera=h.r(0x4e0b3c);rows.append({'tick':tick,'humanMask':human_mask,'frameRandom':frame,'seed':h.r(0x44fe3c)&0xffffffff,'randomCalls':list(draws),'actors':actors,'camera':{'eye':[h.r(camera+j*4) for j in range(3)],'target':[h.r(camera+12+j*4) for j in range(3)],'matrix':[h.r(camera+56+j*4) for j in range(16)]}})
   if args.trace_effects:
    extra=[];ptr=h.r(0x4bdc38)
    while ptr:
     if h.r(ptr+8)>=0x200:
      transform=h.r(ptr+0x24);extra.append({'address':ptr,'priority':h.r(ptr+8),'type':h.r(ptr+0x14),'age':h.r(ptr+0x10),'callback':hex(h.r(ptr+0x1c)&0xffffffff),'position':[h.r(transform+12+j*4) for j in range(3)] if transform else None,'floor':h.r(ptr+0x1ac),'target':h.r(ptr+0x16c),'angle':h.r(ptr+0x170),'direction':[h.r(ptr+0x19c+j*4) for j in range(3)],'flags':h.r(ptr+0xc)&0xffffffff,'inputMask':h.r(h.r(ptr+0x24)+0x24) if 0x4000<=h.r(ptr+0x14)<0x4009 else None});
     ptr=h.r(ptr)
    rows[-1]['effects']=extra
   if args.stop_at_winner and sum(a is not None for a in actors)<=1:break
  print('completed',arena,character,len(rows),flush=True)
  cases.append({'character':character,'initialSeed':args.seed,'roundCount':args.round_count,'stageTrace':stage_trace,'arena':arena,'objects':objects,'randomCalls':initial_draws,'seed':initial_draws[-1]['seed'],'boundaries':boundaries,'rows':rows})
report={'scope':__doc__,'configuration':{'ticks':args.ticks,'seed':args.seed,'input':args.input,'roundCount':args.round_count,'stopAtWinner':args.stop_at_winner},'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'arenas':cases};targets=[args.output] if args.output else [root/'analysis/native_scene_startup.json',root/'tests/fixtures/native-scene-startup.json']
for target in targets:target.write_text(json.dumps(report,separators=(',',':'))+'\n')
print([{'arena':c['arena'],'objects':len(c['objects']),'draws':len(c['randomCalls'])} for c in cases])
