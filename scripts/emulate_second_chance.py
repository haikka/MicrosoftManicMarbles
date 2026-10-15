#!/usr/bin/env python3
"""Native bumper0x403fa0 and platform-pair0x4041e0 zombie controls. No hooks."""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);rng=random.Random(2320);bumpers=[];platforms=[]
for i in [16,17]:h.w(0x4bd9d0+i*4,0)
for n in range(160):
 origin=[0,[-4,4][n%2]*65536];offset=[rng.randrange(-3*65536,3*65536),rng.randrange(-2*65536,2*65536)];mask=rng.randrange(16)*256;h.actor(0x204000,{'direction':[0,0,0],'speed':0,'position':[origin[0]+offset[0],origin[1]+offset[1],0]});h.w(0x202024,0x20b000);h.w(0x20b024,mask);h.w(0x202028,0x204000)
 for j,v in enumerate(offset):h.w(0x202038+j*4,v)
 for j,v in enumerate(origin):h.w(0x202040+j*4,v)
 h.call(0x403fa0,[0x202000]);bumpers.append({'origin':origin,'offset':offset,'mask':mask,'result':{'offset':[h.r(0x202038+j*4) for j in range(2)],'position':[h.r(0x20480c+j*4) for j in range(2)]}})
for n in range(192):
 counter=n%17;phase=n%2;charge=bool((n//2)%2);kinds=[0x5001+(n//4)%4,0x5001+(n//16)%4];h.w(0x202024,0x20b000);h.w(0x20b024,1 if charge else 0);h.w(0x202038,counter);h.w(0x20203c,phase)
 for i,k in enumerate(kinds):h.w(0x202028+i*4,0x204000+i*0x1000);h.w(0x204014+i*0x1000,k);h.w(0x20401c+i*0x1000,0)
 h.call(0x4041e0,[0x202000]);commands=[]
 for i in range(2):
  ptr=h.r(0x20401c+i*0x1000)
  if ptr:
   code=h.u.mem_read(ptr,5);ptr=ptr+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else ptr
  commands.append({0:None,0x40d1a0:'rising',0x40d420:'lowering'}[ptr])
 platforms.append({'context':{'counter':counter,'phase':phase},'charge':charge,'kinds':kinds,'result':{'counter':h.r(0x202038),'phase':h.r(0x20203c),'commands':commands}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'bumpers':bumpers,'platforms':platforms};(root/'analysis/native_second_chance.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-second-chance.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'bumperCases':len(bumpers),'platformCases':len(platforms)})
