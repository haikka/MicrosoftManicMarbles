#!/usr/bin/env python3
"""Complete original0x425420 input poll with actual CPU wrapper/root and CRT rand.

Slot0 is a supplied input device0 (no Windows keyboard calls); slots1..3 use
CPU device7. Observational hooks log rand returns/owners without modifying code
or state. Actor/hazard/context data are supplied; no player integration runs.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE,UcError
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EAX,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(4500);characters=json.loads((root/'analysis/character_tables.json').read_text());hazards=json.loads((root/'tests/fixtures/native-hazard-construction.json').read_text())['arenas'];samples=[];random_calls=[];poll_slot=-1

def observe(u,a,size,data):
 global poll_slot
 if a==0x40efa0:poll_slot=h.r(u.reg_read(UC_X86_REG_ESP)+4)
 elif a==0x43bbe9:random_calls.append({'slot':poll_slot,'caller':hex(h.r(u.reg_read(UC_X86_REG_ESP))),'value':u.reg_read(UC_X86_REG_EAX),'seed':h.r(0x44fe3c)&0xffffffff})
h.u.hook_add(UC_HOOK_CODE,observe,begin=0x40efa0,end=0x40efa0);h.u.hook_add(UC_HOOK_CODE,observe,begin=0x43bbe9,end=0x43bbe9)
states=[1,2,4,0x10,0x40,0x200,0x800,0x1000,0x2000,0x8000,0x10000,0x40000,0x200000]
for n in range(1040):
 arena=[1,5,8][n%3];tick=rng.randrange(40,3500);live=[15,14,7,3,6,9,10,12][n%8];seed=rng.randrange(0x100000000);frame=rng.randrange(32768);duel={'deadline':0 if n%4 else tick+300,'marked':bool(n%6==0)};h.w(0x44b5a0,tick);h.w(0x4e146c,frame);h.w(0x44b118,-1);h.w(0x4566b0,duel['deadline']);h.w(0x45663c,1 if duel['marked'] else -1);h.w(0x456650,h.r(0x44b040+8*arena));h.w(0x456654,h.r(0x44b044+8*arena));h.w(0x44fe3c,seed)
 construction=next(a for a in hazards if a['arena']==arena);selected=[next(o for o in construction['objectsBeforeFirstUpdate'] if o['address']==addr) for addr in construction['aiHazardAddresses'] if addr]
 for i in range(10):h.w(0x4566d0+i*4,0)
 objects=[]
 for i,o in enumerate(selected):
  ptr=0x208000+i*0x1000;h.actor(ptr,{'position':o['position'],'direction':[0,0,0],'speed':0,'species':o['species']});h.w(ptr+0x28,o['extents'][0]);h.w(ptr+0x2c,o['extents'][1]);h.w(0x4566d0+i*4,ptr);objects.append({'type':o['species'],'position':o['position'][:2],'size':o['extents']})
 actors=[]
 for slot,species in enumerate(([0,2,5,8][n%4:]+[0,2,5,8][:n%4])):
  ptr=0x202000+slot*0x1000;stats=characters[species]['stats_raw'];position=[rng.randrange(-7*65536,7*65536),rng.randrange(-7*65536,7*65536),0 if n%3 else 2*65536];velocity=[rng.randrange(-20000,20001),rng.randrange(-20000,20001)];speed=rng.randrange(0x7334);cool=[rng.choice([0,0,stats[6]]),rng.choice([0,0,stats[10]]),rng.choice([0,0,stats[14],max(0,stats[14]-stats[15]-1)]),rng.choice([0,0,stats[18],max(0,stats[18]-stats[19]-1)])];target=rng.choice([j for j in range(4) if j!=slot and live&(1<<j)]);charging=bool(n%5==0 and slot==n%4);old_hazard={'hazard':rng.choice([0,0x4000,0x10000,0x1f0000]),'previousHazard':0x1f0000,'hazardPosition':[rng.randrange(-6*65536,6*65536),rng.randrange(-6*65536,6*65536)]};context={'state':states[(n+slot)%len(states)],'index':rng.randrange(4),'target':target,'goal':[rng.randrange(-6*65536,6*65536),rng.randrange(-6*65536,6*65536)],'deadline':tick+rng.choice([-1,0,1,40]),'mask':0};skill=1 if n%7==0 else 4;dead={'mask':rng.choice([0,1,0x500,0x200,0x802]),'deadline':tick+rng.choice([-1,1])};mask=rng.choice([0,1,2,4,0x20,0x800,0x501]) if slot else 0
  h.actor(ptr,{'species':species,'flags':stats[0],'active':(target&3)|(0x80 if charging else 0),'direction':[65536,0,0],'speed':speed,'position':position,'floor':0});h.w(0x4e0fe0+slot*4,ptr if live&(1<<slot) else 0);h.w(ptr+0x440,0x481fc4+slot*60)
  for j,v in enumerate(stats):h.w(ptr+0x544+j*4,v)
  for j,v in enumerate(cool):h.w(ptr+0x564+j*16,v)
  for off,v in [(0x184,velocity[0]),(0x188,velocity[1]),(0x514,context['state']),(0x510,context['index']),(0x520,target),(0x524,context['goal'][0]),(0x528,context['goal'][1]),(0x51c,context['deadline']),(0x540,skill),(0x538,old_hazard['hazard']),(0x52c,old_hazard['previousHazard']),(0x530,old_hazard['hazardPosition'][0]),(0x534,old_hazard['hazardPosition'][1])]:h.w(ptr+off,v)
  h.w(0x4f70d0+slot*52,0 if slot==0 else 7);h.w(0x481fe8+slot*60,mask);h.w(0x456698+slot*4,dead['mask']);h.w(0x4566b8+slot*4,dead['deadline']);actors.append({'species':species,'alive':bool(live&(1<<slot)),'position':position,'velocity':velocity,'speed':speed,'cool':cool,'target':target,'charging':charging,'hazard':old_hazard,'navigation':context,'skill':skill,'deadCPU':dead,'inputMask':mask})
 random_calls.clear();poll_slot=-1;fault=None
 try:h.call(0x425420)
 except UcError as e:fault={'code':e.errno,'eip':hex(h.u.reg_read(UC_X86_REG_EIP))}
 after=[]
 for slot in range(4):
  ptr=0x202000+slot*0x1000;after.append({'mask':h.r(0x481fe8+slot*60),'changed':h.r(0x481ffc+slot*60),'navigation':{'state':h.r(ptr+0x514),'index':h.r(ptr+0x510),'target':h.r(ptr+0x520),'goal':[h.r(ptr+0x524),h.r(ptr+0x528)],'deadline':h.r(ptr+0x51c)},'skill':h.r(ptr+0x540),'hazard':{'hazard':h.r(ptr+0x538),'previousHazard':h.r(ptr+0x52c),'hazardPosition':[h.r(ptr+0x530),h.r(ptr+0x534)]},'deadCPU':{'mask':h.r(0x456698+slot*4),'deadline':h.r(0x4566b8+slot*4)}})
 samples.append({'arena':arena,'tick':tick,'live':live,'seed':seed,'frameRandom':frame,'duel':duel,'objects':objects,'actors':actors,'after':after,'afterDuel':{'deadline':h.r(0x4566b0),'marked':h.r(0x45663c)==1},'randomCalls':list(random_calls),'afterSeed':h.r(0x44fe3c)&0xffffffff,'fault':fault})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':samples};(root/'analysis/native_ai_input_poll.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-ai-input-poll.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'polls':len(samples),'randCalls':sum(len(s['randomCalls']) for s in samples),'faults':sum(s['fault'] is not None for s in samples)})
