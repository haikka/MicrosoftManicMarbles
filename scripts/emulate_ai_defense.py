#!/usr/bin/env python3
"""Sample real root AI defensive/exceptional states and preemption with deterministic rand returns."""
from pathlib import Path
import random,json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(1700);samples=[];randoms=[];calls=0

def random_return(uc,entry,size,user):
 global calls
 if entry==0x43bbc0:
  value=randoms[calls];calls+=1;sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,value)
h.u.hook_add(UC_HOOK_CODE,random_return)
points={str(a):[[h.r(h.r(0x44b040+8*a)+n*8),h.r(h.r(0x44b040+8*a)+n*8+4)] for n in range(4)] for a in [1,5,8]}
for n in range(800):
 slot=n%4;arena=[1,5,8][n%3];tick=[96,100,101,104][(n//16)%4];state=[2,4,0x800,0x1000,0x2000,0x10000,0x40000,0x200000][n%8];deadline=[99,100,101,120][(n//4)%4];index=n%4;target=(slot+1)%4;live=15 if n%7 else 1<<slot
 if n>=640:state=[1,0x10,0x200,0x40,0x8000][n%5];live=15
 randoms=[rng.randrange(32768) for _ in range(8)];calls=0;frame=rng.randrange(32768);cool=[0,0,0,[0,39,40,41,60][(n//8)%5]];cool[2]=[0,39,40,41,60][(n//5)%5] if state==0x8000 else 0
 positions=[[rng.randrange(-6*65536,6*65536),rng.randrange(-6*65536,6*65536),0] for _ in range(4)];positions[target][2]=65536 if n%9==0 else 0
 species=[0,2,5,8][(n//32)%4];speed=[0,327,328,10000][(n//64)%4];positions[slot][2]=[0,0x4000,0x4001,65536][(n//4)%4]
 hazard=[65536,0x20000,0x20001,0x1f0000][(n//8)%4]
 if state==0x2000:positions[target]=[positions[slot][0]+[0x6000,0x8000,0x8001][(n//8)%3],positions[slot][1],0]
 if n>=640 and n%2:hazard=0x6000
 actor={'id':species,'speed':speed,'floor':0,'defenseReset':60,'defenseWindow':20,'position':positions[slot],'velocity':[rng.randrange(-15000,15000),rng.randrange(-15000,15000)],'hazard':hazard,'previousHazard':hazard,'hazardPosition':[0,0],'skill':4};actors=[]
 for j in range(4):
  addr=0x202000+j*0x1000;h.actor(addr,{'direction':[65536,0,0],'speed':0,'species':0,'position':positions[j]});h.w(0x4e0fe0+j*4,addr if live&(1<<j) else 0)
  hp=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536)];h.w(addr+0x530,hp[0]);h.w(addr+0x534,hp[1]);actors.append({'position':positions[j],'hazardPosition':hp,'alive':bool(live&(1<<j))})
 addr=0x202000+slot*0x1000;actors[slot]['hazardPosition']=[0,0]
 if n>=640:
  if n%2:actor['previousHazard']=actor['hazard']+0x100
  else:
   positions[target][:2]=[positions[slot][0]+2*65536,positions[slot][1]];h.w(0x202000+target*0x1000+0x800+0xc,positions[target][0]);h.w(0x202000+target*0x1000+0x800+0x10,positions[target][1]);h.w(0x202000+target*0x1000+0x10,0x80|slot);actors[target]['charging']=True;actors[target]['chargeTarget']=slot
 for off,value in [(0x514,state),(0x510,index),(0x520,target),(0x51c,deadline),(0x524,points[str(arena)][index][0]),(0x528,points[str(arena)][index][1]),(0x538,actor['hazard']),(0x52c,actor['previousHazard']),(0x530,0),(0x534,0),(0x540,4),(0x14,species),(0x1a8,speed),(0x58c,60),(0x590,20),(0x184,actor['velocity'][0]),(0x188,actor['velocity'][1]),(0x57c,60),(0x580,20)]:h.w(addr+off,value)
 for j,c in enumerate(cool):h.w(addr+0x564+j*16,c)
 for j,pos in enumerate(positions):h.w(0x456658+4*(slot*4+j),h.call(0x40f400,[*positions[slot][:2],*pos[:2]]))
 h.w(0x456650,h.r(0x44b040+8*arena));h.w(0x44b5a0,tick);h.w(0x4e146c,frame);h.w(0x481fe8+slot*60,0)
 before={'state':state,'index':index,'target':target,'deadline':deadline,'goal':points[str(arena)][index]}
 h.call(0x40fa50,[slot]);after={'state':h.r(addr+0x514),'index':h.r(addr+0x510),'target':h.r(addr+0x520),'deadline':h.r(addr+0x51c),'goal':[h.r(addr+0x524),h.r(addr+0x528)],'mask':h.r(0x481fe8+slot*60)}
 samples.append({'slot':slot,'arena':arena,'tick':tick,'frameRandom':frame,'cool':cool,'actor':actor,'actors':actors,'before':before,'randoms':randoms,'calls':calls,'after':after})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'waypoints':points,'cases':samples,'scope':'Actual 0x40fa50 jump/defensive/escape/timed-goal states and their called routines. Only rand return supplied. Skill4; 640 isolated state samples and 160 charged-threat/decreasing-hazard preemption samples, original animation globals remain zero.'}
(root/'analysis/native_ai_defense.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-ai-defense.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'cases':len(samples),'randomCalls':sum(c['calls'] for c in samples)})
