#!/usr/bin/env python3
"""Run the original AI hazard search and subsequent steering without Windows startup."""
from pathlib import Path
import hashlib,json,random,sys
from native_harness import NativeHarness
from unicorn import UcError,UC_ERR_EXCEPTION
from unicorn.x86_const import UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(1480)
masks={str(i):h.r(0x44b044+8*i) for i in [1,5,8]};cases=[]
positions=[[0,0],[8*65536,0],[-8*65536,0],[0,8*65536],[0,-8*65536],[8*65536+1,0],[-8*65536-1,0],[0,8*65536+1],[0,-8*65536-1],[7*65536,7*65536]]
for n in range(400):
 pos=positions[n%10] if n<160 else [rng.randrange(-9*65536,9*65536),rng.randrange(-9*65536,9*65536)]
 flags=[0,2,4,6,8,16,30,8][n%8];old=rng.choice([0,65536,3*65536,0x1f0000]);oldPoint=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536)];objects=[]
 if n>=80:
  for j in range(n%5):
   objects.append({'type':[0x1002,0x5001,0x5002,0x5003,0x5004,0x8001,0x9001][(n+j)%7],'position':[rng.randrange(-7*65536,7*65536),rng.randrange(-7*65536,7*65536)],'size':[rng.randrange(1,4)*65536,rng.randrange(1,4)*65536]})
 actor={'direction':[65536,0,0],'speed':0,'position':pos+[0]};h.actor(0x202000,actor);h.w(0x4e0fe0,0x202000);h.w(0x202538,old);h.w(0x202530,oldPoint[0]);h.w(0x202534,oldPoint[1]);h.w(0x456654,flags)
 for j in range(10):h.w(0x4566d0+4*j,0)
 for j,o in enumerate(objects):
  address=0x204000+j*0x1000;h.actor(address,{'direction':[0,0,0],'speed':0,'position':o['position']+[0]});h.w(address+0x14,o['type']);h.w(address+0x28,o['size'][0]);h.w(address+0x2c,o['size'][1]);h.w(0x4566d0+4*j,address)
 h.call(0x40f480,[0]);result={'previousHazard':h.r(0x20252c),'hazard':h.r(0x202538),'hazardPosition':[h.r(0x202530),h.r(0x202534)]}
 velocity=[rng.randrange(-30000,30001),rng.randrange(-30000,30001)];goal=[rng.randrange(-7*65536,7*65536),rng.randrange(-7*65536,7*65536)]
 h.w(0x202184,velocity[0]);h.w(0x202188,velocity[1]);h.w(0x202540,4);h.w(0x481fe8,0);
 try:h.call(0x410420,[0,*goal,0x12]);mask=h.r(0x481fe8);fault=None
 except UcError as e:
  if e.errno!=UC_ERR_EXCEPTION:raise
  mask=None;fault={'kind':'x86 arithmetic exception','eip':hex(h.u.reg_read(UC_X86_REG_EIP))};h=NativeHarness(exe);h.trig()
 cases.append({'position':pos,'flags':flags,'previous':{'hazard':old,'hazardPosition':oldPoint},'objects':objects,'result':result,'velocity':velocity,'goal':goal,'mask':mask,'fault':fault})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'arenaFlags':masks,'cases':cases,'scope':'Original 0x40f480 hazard search, 0x40f9d0 rectangle clamp and combined 0x410420 steering. No hooks or imported functions bypassed; memory-only execution.'}
(root/'analysis/native_ai_hazards.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-ai-hazards.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'cases':len(cases),'arenaFlags':masks,'steeringFaults':sum(c['mask'] is None for c in cases)})
