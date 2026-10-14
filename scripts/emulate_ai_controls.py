#!/usr/bin/env python3
"""Original AI steering, target selector and charge/offense control decisions."""
from pathlib import Path
import random,json,hashlib,itertools
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(1996);steering=[]
for n in range(240):
 actor={'species':0,'direction':[65536,0,0],'speed':10000,'position':[rng.randrange(-4*65536,4*65536),rng.randrange(-4*65536,4*65536),0],'velocity':[rng.randrange(-30000,30001),rng.randrange(-30000,30001)],'hazard':rng.choice([0,128,65536,4*65536]),'previousHazard':rng.choice([65536,2*65536,5*65536]),'skill':rng.choice([1,3,4])};actor['hazardPosition']=[actor['position'][0]-rng.randrange(-18000,18001),actor['position'][1]-rng.randrange(-18000,18001)]
 goal=[rng.randrange(-5*65536,5*65536),rng.randrange(-5*65536,5*65536)];flags=[0,1,2,0x12,9][n%5];tick=n%2
 h.actor(0x202000,actor);h.w(0x4e0fe0,0x202000);h.w(0x44b5a0,tick);h.w(0x481fe8,0)
 for offset,value in [(0x184,actor['velocity'][0]),(0x188,actor['velocity'][1]),(0x538,actor['hazard']),(0x52c,actor['previousHazard']),(0x540,actor['skill']),(0x530,actor['hazardPosition'][0]),(0x534,actor['hazardPosition'][1])]:h.w(0x202000+offset,value)
 h.call(0x410420,[0,*goal,flags]);steering.append({'actor':actor,'goal':goal,'flags':flags,'tick':tick,'mask':h.r(0x481fe8)})
randomValue=0

def supplied_random(uc,entry,size,user):
 if entry==0x43bbc0:
  sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,randomValue)
h.u.hook_add(UC_HOOK_CODE,supplied_random)
targets=[];positions=[[0,0],[65536,65536],[-2*65536,0],[0,3*65536]]
for slot,mode,live,current,randomValue in itertools.product(range(4),[1,2,3],[15,7,5],[-1,1],[0,1,2,3]):
 for n,pos in enumerate(positions):
  address=0x202000+0x1000*n;h.actor(address,{'species':0,'direction':[0,0,0],'speed':0,'position':pos+[0]});h.w(0x4e0fe0+4*n,address if live&(1<<n) else 0);h.w(address+0x520,current)
 distances=[h.call(0x40f400,[*positions[slot],*pos]) for pos in positions]
 for n,d in enumerate(distances):h.w(0x456658+4*(slot*4+n),d)
 result=h.call(0x40e7d0,[slot,mode]);targets.append({'slot':slot,'mode':mode,'live':live,'current':current,'random':randomValue,'distances':distances,'result':result})
controls=[]
for kind,tick,deadline,height,remaining in itertools.product(['charge','offense'],[100,110,111],[110],[0,0xb334],[0,40,41,60]):
 actor={'species':0,'direction':[65536,0,0],'speed':0,'position':[0,0,0],'velocity':[0,0],'hazard':4*65536,'previousHazard':4*65536,'skill':4,'hazardPosition':[0,0]};h.actor(0x202000,actor);h.actor(0x204000,{'species':2,'direction':[0,0,0],'speed':0,'position':[65536,65536,height]});h.w(0x4e0fe0,0x202000);h.w(0x4e0fe4,0x204000);h.w(0x202520,1);h.w(0x20251c,deadline);h.w(0x20257c,60);h.w(0x202580,20);h.w(0x202584,remaining);h.w(0x481fe8,0);h.w(0x44b5a0,tick)
 result=h.call(0x411030 if kind=='charge' else 0x411110,[0]);controls.append({'kind':kind,'actor':actor,'target':[65536,65536,height],'tick':tick,'deadline':deadline,'remaining':remaining,'reset':60,'window':20,'mask':h.r(0x481fe8),'result':result})
for kind in ['charge','offense']:
 h.w(0x4e0fe0,0x202000);h.w(0x4e0fe4,0);h.w(0x481fe8,0);h.w(0x44b5a0,111);result=h.call(0x411030 if kind=='charge' else 0x411110,[0]);controls.append({'kind':kind,'actor':actor,'target':None,'tick':111,'deadline':110,'remaining':60,'reset':60,'window':20,'mask':h.r(0x481fe8),'result':result})
waypoints={str(arena):[[h.r(h.r(0x44b040+arena*8)+n*8),h.r(h.r(0x44b040+arena*8)+n*8+4)] for n in range(4)] for arena in [1,5,8]}
distances=[]
for n in range(128):
 a=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536)];b=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536)];distances.append({'a':a,'b':b,'result':h.call(0x40f400,[*a,*b])})
starts=[]
for sample,busy in itertools.product(range(32),[-1,0,1,2,3]):
 actor={'direction':[0,0,0],'speed':0};h.actor(0x202000,actor);h.w(0x4e0fe0,0x202000);h.w(0x202514,1);h.w(0x20251c,77);h.w(0x44b5a0,100);h.w(0x4e146c,sample)
 counters=[int(n==busy) for n in range(4)]
 for n,counter in enumerate(counters):h.w(0x202564+n*16,counter)
 h.call(0x40ea70,[0]);starts.append({'random':sample,'cool':counters,'tick':100,'state':h.r(0x202514),'deadline':h.r(0x20251c)})
offStarts=[]
for busy,mask in itertools.product([-1,0,1,2,3],[0,0x800,0x200,0x900]):
 h.actor(0x202000,{'direction':[0,0,0],'speed':0});h.w(0x4e0fe0,0x202000);h.w(0x202514,1);h.w(0x481fe8,mask);counters=[int(n==busy) for n in range(4)]
 for n,counter in enumerate(counters):h.w(0x202564+n*16,counter)
 h.call(0x40eb30,[0]);offStarts.append({'cool':counters,'mask':mask,'resultMask':h.r(0x481fe8),'state':h.r(0x202514)})
report={'offStarts':offStarts,'starts':starts,'distances':distances,'waypoints':waypoints,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'steering':steering,'targets':targets,'controls':controls,'scope':'Original 0x410420, 0x40e7d0, 0x40f400, 0x411030, 0x411110, 0x40ea70 and 0x40eb30. Only rand is supplied for selector tests; no navigation/gameplay routines are skipped. No Windows startup.'}
(root/'analysis/native_ai_controls.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-ai-controls.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({key:len(report[key]) for key in ['steering','targets','controls','distances','starts','offStarts']})
