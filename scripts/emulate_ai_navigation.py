#!/usr/bin/env python3
"""Sample real root AI ordinary states, supplying only deterministic rand returns."""
from pathlib import Path
import random,json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(1600);samples=[];randoms=[];calls=0

def random_return(uc,entry,size,user):
 global calls
 if entry==0x43bbc0:
  value=randoms[calls];calls+=1;sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,value)
h.u.hook_add(UC_HOOK_CODE,random_return)
points={str(a):[[h.r(h.r(0x44b040+8*a)+n*8),h.r(h.r(0x44b040+8*a)+n*8+4)] for n in range(4)] for a in [1,5,8]}
for n in range(360):
 slot=n%4;arena=[1,5,8][n%3];tick=100;state=[1,0x10,0x200,0x40,0x8000][n%5];deadline=[99,100,101,120][(n//4)%4];index=n%4;target=(slot+1)%4;live=15 if n%7 else 1<<slot
 randoms=[rng.randrange(32768) for _ in range(8)];calls=0;frame=rng.randrange(32768);cool=[0,0,0,[0,1][(n//8)%2]];cool[2]=[0,39,40,41,60][(n//5)%5] if state==0x8000 else 0
 positions=[[rng.randrange(-6*65536,6*65536),rng.randrange(-6*65536,6*65536),0] for _ in range(4)];positions[target][2]=65536 if n%9==0 else 0
 actor={'position':positions[slot],'velocity':[rng.randrange(-15000,15000),rng.randrange(-15000,15000)],'hazard':0x1f0000,'previousHazard':0x1f0000,'hazardPosition':[0,0],'skill':4};actors=[]
 for j in range(4):
  addr=0x202000+j*0x1000;h.actor(addr,{'direction':[65536,0,0],'speed':0,'species':0,'position':positions[j]});h.w(0x4e0fe0+j*4,addr if live&(1<<j) else 0)
  hp=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536)];h.w(addr+0x530,hp[0]);h.w(addr+0x534,hp[1]);actors.append({'position':positions[j],'hazardPosition':hp,'alive':bool(live&(1<<j))})
 addr=0x202000+slot*0x1000;actors[slot]['hazardPosition']=[0,0]
 for off,value in [(0x514,state),(0x510,index),(0x520,target),(0x51c,deadline),(0x524,points[str(arena)][index][0]),(0x528,points[str(arena)][index][1]),(0x538,actor['hazard']),(0x52c,actor['previousHazard']),(0x530,0),(0x534,0),(0x540,4),(0x184,actor['velocity'][0]),(0x188,actor['velocity'][1]),(0x57c,60),(0x580,20)]:h.w(addr+off,value)
 for j,c in enumerate(cool):h.w(addr+0x564+j*16,c)
 for j,pos in enumerate(positions):h.w(0x456658+4*(slot*4+j),h.call(0x40f400,[*positions[slot][:2],*pos[:2]]))
 h.w(0x456650,h.r(0x44b040+8*arena));h.w(0x44b5a0,tick);h.w(0x4e146c,frame);h.w(0x481fe8+slot*60,0)
 before={'state':state,'index':index,'target':target,'deadline':deadline,'goal':points[str(arena)][index]}
 h.call(0x40fa50,[slot]);after={'state':h.r(addr+0x514),'index':h.r(addr+0x510),'target':h.r(addr+0x520),'deadline':h.r(addr+0x51c),'goal':[h.r(addr+0x524),h.r(addr+0x528)],'mask':h.r(0x481fe8+slot*60)}
 samples.append({'slot':slot,'arena':arena,'tick':tick,'frameRandom':frame,'cool':cool,'actor':actor,'actors':actors,'before':before,'randoms':randoms,'calls':calls,'after':after})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'waypoints':points,'cases':samples,'scope':'Actual 0x40fa50 states1/0x10/0x200/0x40/0x8000 and called navigation/action routines. Only rand return supplied. Skill4, no charging threats, no decreasing actor hazard, original animation globals remain zero.'}
(root/'analysis/native_ai_navigation.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-ai-navigation.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'cases':len(samples),'randomCalls':sum(c['calls'] for c in samples)})
