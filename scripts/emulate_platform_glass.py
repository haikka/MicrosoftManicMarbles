#!/usr/bin/env python3
"""Native platform surface/contact/update and glass impact/phase fixtures."""
from pathlib import Path
import json,hashlib,itertools
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig()
for sound in [3,16,17]:h.w(0x4bd9d0+sound*4,0)
# Skip presentation helpers and cosmetic shard creation, preserving their stdcall return.
skipped={0x4239a0:8,0x41d210:4,0x41a0a0:12,0x43b320:4};shards=0

def external(uc,entry,size,user):
 global shards
 if entry not in skipped:return
 if entry==0x43b320:shards+=1
 sp=uc.reg_read(UC_X86_REG_ESP);ret=h.r(sp);uc.reg_write(UC_X86_REG_ESP,sp+4+skipped[entry]);uc.reg_write(UC_X86_REG_EIP,ret);uc.reg_write(UC_X86_REG_EAX,0)
h.u.hook_add(UC_HOOK_CODE,external)
def target(pointer):
 if not pointer:return 0
 code=h.u.mem_read(pointer,5)
 return pointer+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else pointer

def platform(height,kind):
 h.actor(0x204000,{'species':kind,'direction':[0,0,0],'speed':0,'position':[0,0,0]});h.w(0x204804,0x204a00)
 for n in range(4):h.w(0x204a08+16*n,height)
 h.w(0x204014,kind);h.w(0x20400c,0x20000000);h.w(0x20401c,0x40d190)
 for cell in range(324):h.w(0x4db37c+44*cell,0x204000);h.w(0x4db358+44*cell,0x40cab0)

def state(address):return dict(h.state(address),position=[h.r(address+0x80c+4*n) for n in range(3)],floor=h.r(address+0x1ac))
tops=[]
for kind,xy,z in itertools.product([0x5001,0x5002,0x5003,0x5004],[[-60000,0],[0,0],[60000,0],[0,-60000],[0,60000]],[0,160000]):
 platform(0x24000 if kind!=0x5002 else 0,kind);actor={'species':0,'diameter':0xcf5c,'direction':[65536,0,0],'speed':18000,'position':[xy[0],xy[1],z],'floor':0,'pending':[100,200,300]};h.actor(0x202000,actor)
 for n,v in enumerate(actor['pending']):h.w(0x202190+4*n,v)
 h.w(0x4db350,-2424);h.call(0x40cb00,[0x202000,9,9]);tops.append({'actor':actor,'platform':{'x':0,'y':0,'height':h.r(0x204a08),'kind':kind},'result':state(0x202000),'callback':target(h.r(0x20401c))})
sides=[]
for kind,position,direction,tick in itertools.product([0x5001,0x5003,0x5004],[[80000,0,0],[-80000,0,0],[0,80000,0],[0,-80000,0],[0,0,0],[80000,80000,0],[-80000,-80000,0],[80000,0,160000]],[[65536,0,0],[-65536,0,0],[0,65536,0],[0,-65536,0]],[300,301]):
 platform(0x24000,kind);actor={'species':0,'diameter':0xcf5c,'direction':direction,'speed':18000,'position':position,'floor':0};h.actor(0x202000,actor);h.w(0x44b5a0,tick);h.call(0x40ccb0,[0x204000,0x202000]);sides.append({'actor':actor,'tick':tick,'platform':{'x':0,'y':0,'height':0x24000,'kind':kind},'result':state(0x202000),'callback':target(h.r(0x20401c))})
updates=[]
for mode,entry in [('rising',0x40d1a0),('lowering',0x40d420)]:
 for height in [0,1,0x4000,0x23fff,0x24000]:
  platform(height,0x5004 if mode=='rising' else 0x5003);h.w(0x20401c,entry);h.call(entry,[0x204000]);updates.append({'mode':mode,'height':height,'resultHeight':h.r(0x204a08),'kind':h.r(0x204014),'callback':target(h.r(0x20401c))})
glass=[]
for speed,damage,species,z in itertools.product([5000,19000,29000],[0,0x11000,0x13334],[0,2],[0,70000]):
 actor={'species':species,'diameter':0x15999 if species==2 else 0xcf5c,'direction':[0,65536,0],'speed':speed,'position':[32768,8*65536, z],'floor':0,'heading':0x400000,'pending':[100,200,300]};h.actor(0x202000,actor);h.w(0x2024c8,actor['heading'])
 for n,v in enumerate(actor['pending']):h.w(0x202190+4*n,v)
 h.actor(0x204000,{'direction':[0,0,0],'speed':0,'position':[0,8*65536,0]});h.w(0x2040fc,0x400000);h.w(0x2040f0,damage);h.w(0x4deb2c,8*65536);shards=0;hit=h.call(0x43ac10,[0x204000,0x202000]);glass.append({'actor':actor,'glass':{'x':0,'y':8*65536,'normal':0x400000,'damage':damage},'result':state(0x202000),'resultDamage':h.r(0x2040f0),'amplitude':h.r(0x2040f4),'wobbleStep':h.r(0x2040f8),'shards':shards,'hit':bool(hit)})
phases=[]
for damage,phase in itertools.product([0,0x3334,0xb334,0x13334],[0,0x10000,0x20000,0x3c000]):
 h.actor(0x204000,{'direction':[0,0,0],'speed':0});h.w(0x20400c,0x20000000);h.w(0x2040f0,damage);h.w(0x2040c8,0x4000);h.w(0x2040cc,phase);h.w(0x2040d0,4);h.w(0x2040e0,0x44fc10);h.w(0x2040e4,0)
 result=h.call(0x43a970,[0x204050,0x204000]);phases.append({'damage':damage,'phase':phase,'step':0x4000,'frameCount':4,'resultPhase':h.r(0x2040cc),'active':bool(h.r(0x20400c)&0x20000000),'return':result})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'tops':tops,'sides':sides,'updates':updates,'glass':glass,'phases':phases,'scope':'Actual original gameplay instructions. Render reprioritization/projection helpers and cosmetic shard creation are skipped by return hooks; other code, including height dispatch and force math, executes normally. No Windows startup.'}
(root/'analysis/native_platform_glass.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-platform-glass.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({key:len(report[key]) for key in ['tops','sides','updates','glass','phases']})
