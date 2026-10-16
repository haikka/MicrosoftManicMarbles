#!/usr/bin/env python3
"""Complete native player updates: movement, charge, jump and four defenses.

Actual0x415e20, input/abilities, primary animation, flat surface, empty player
contact list, integration and normalization. Allocator supplied for shield;
primary projection/bounds execute; depth sorting and auxiliary-only sprite dispatch
are bypassed. No Windows.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.call(0x427e40);h.call(0x4151a0,[0x20,65536]);h.u.mem_map(0x300000,0x100000);heap=0x300000;sounds=[];rng=random.Random(2810)
skip={0x423b00:8,0x4239a0:8,0x4239d0:8,0x4238e0:8,0x41a2a0:8,0x419e90:8}
def hook(uc,entry,size,user):
 global heap
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry==0x42d560:sounds.append(h.r(sp+4))
 if entry==0x43be10:
  size=h.r(sp+4);value=heap;heap+=(size+15)&~15;uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,value)
 elif entry in skip or (entry==0x42ab30 and h.r(sp+4)!=0x202050):
  uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+(8 if entry==0x42ab30 else skip[entry]));uc.reg_write(UC_X86_REG_EAX,100 if entry==0x423b00 else 0)
h.u.hook_add(UC_HOOK_CODE,hook)
for i in range(32):h.w(0x4bd9d0+i*4,0)
camera=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());h.w(0x4e0b3c,0x20a000);h.w(0x20a028,camera['focal'])
for i,v in enumerate(camera['cases'][1]['matrix']):h.w(0x20a038+i*4,v)
h.call(0x420c30)
h.w(0x4bdbbc,0x20f000);sound_names={s['id']:s['name'] for s in json.loads((root/'analysis/sound_ids.json').read_text())};characters=json.loads((root/'analysis/character_tables.json').read_text());cases=[]
for species in [0,2,5,8]:
 for mode in range(9):
  for z in [0,2*65536]:
   saved_rng=rng.getstate() if mode==8 else None
   heap=0x300000;h.w(0x4bdc38,0);h.w(0x4bdc3c,0);h.actor(0x202000,{'species':species,'diameter':0xcf5c,'direction':[0,0,0],'speed':0,'position':[0,0,z]});h.w(0x20200c,0x20000000);h.w(0x202440,0x20b000);h.w(0x2024f4,0x20c000);h.w(0x202800,10);h.u.mem_write(0x20d000,b'\0'*160);
   for vertex in range(10):h.w(0x20d00c+vertex*16,65536)
   h.w(0x202804,0x20d000);h.w(0x202808,0x20e000);h.w(0x2020e0,0x44d428);h.w(0x2020d8,0x42abe0);h.w(0x20d010,0xe666)
   for i,v in enumerate(characters[species]['stats_raw']):h.w(0x202544+i*4,v)
   for i in range(4):h.w(0x4e0fe0+i*4,0x202000 if i==0 else 0)
   initialCharge=5 if mode==3 else 2 if mode in [4,5] else 0;h.w(0x202564,initialCharge)
   rows=[];last=0
   for tick in range(90 if mode==7 else 24):
    sounds.clear();x,y=rng.choice([-1,0,1]),rng.choice([-1,0,1]);charge=(tick<11 if mode==3 else tick==0 if mode in [4,5] else mode>0 and 2<=tick<6);jump=mode>0 and 7<=tick<11;defense=mode>1 and 12<=tick<20
    if mode==7:x,y,charge,jump,defense=(1 if tick%16<8 else -1),0,False,False,tick<85
    if mode==8:x,y,charge,jump,defense=0,0,False,8<=tick<12,tick<8
    if charge:x,y=(0,1) if mode==5 else (1,0)
    if charge and mode==6:x,y=[(1,1),(-1,0),(0,-1),(-1,-1)][tick-2]
    offense=mode==5 and tick==0
    mask=(0x400 if x<0 else 0x800 if x>0 else 0)|(0x100 if y<0 else 0x200 if y>0 else 0)|(1 if charge else 0)|(2 if jump else 0)|(32 if defense else 0)|(4 if offense else 0);h.w(0x20b024,mask);h.w(0x20b038,mask^last);last=mask;h.call(0x415e20,[0x202000]);rows.append({'displayFrame':next((j for j in range(57) if h.r(0x44d428+j*4)==h.r(0x202064)),None),'soundIds':list(sounds),'soundNames':[sound_names[i] for i in sounds],'input':{'x':x,'y':y,'charge':charge,'jump':jump,'defense':defense,'offense':offense},'position':[h.r(0x20280c+i*4) for i in range(3)],**h.state(0x202000),'cool':[h.r(0x202564+i*16) for i in range(4)],'chargeAngle':h.r(0x2021b0),'actionFlags':{'charging':bool(h.r(0x202010)&0x80),'windup':bool(h.r(0x202010)&0x40),'jumpStart':bool(h.r(0x202010)&0x100)},'solid':bool(h.r(0x20200c)&0x20000000),'activeDefense':bool(h.r(0x202010)&0x800),'diameter':h.r(0x202028),'visual':{'scale':[h.r(0x20205c),h.r(0x202060)],'scaled':bool(h.r(0x2020c0)&0x40),'quad':[[h.r(0x202088+j*8),h.r(0x20208c+j*8)] for j in range(4)],'meshDiameter':h.r(0x20d010)},'rolling':{'base':h.r(0x202444),'step':h.r(0x2020c8),'phase':h.r(0x2020cc),'drift':[h.r(0x2024d8),h.r(0x2024dc)],'lastMask':h.r(0x2024e0),'heading':h.r(0x2024c8)}})
    if max(abs(h.r(0x20280c)),abs(h.r(0x202810)))>6*65536:break
   cases.append({'species':species,'mode':mode,'initialZ':z,'initialCharge':initialCharge,'rows':rows})
   if saved_rng is not None:rng.setstate(saved_rng)
cases.sort(key=lambda c:(c['mode']==8,c['species'],c['mode'],c['initialZ']))
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_player_controls.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-player-controls.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'sequences':len(cases),'playerCallbacks':sum(len(c['rows']) for c in cases)})
