#!/usr/bin/env python3
"""Actual spit/milk/bubble hit callbacks; passive sound observation, no Windows startup."""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(2110);cases=[];Q=65536
sounds=[]
def observe(uc,entry,size,user):
 if entry==0x42d560:sounds.append(h.r(uc.reg_read(UC_X86_REG_ESP)+4))
h.u.hook_add(UC_HOOK_CODE,observe)
for n in range(360):
 sounds.clear()
 kind=['spit','milk','bubble'][n%3];angle=rng.randrange(0x1000000);force=rng.randrange(1000,40000);position=[rng.randrange(-Q,Q) for _ in range(3)];target=[0,0,0];pending=[rng.randrange(-10000,10001) for _ in range(3)]
 h.actor(0x202000,{'position':position,'direction':[Q,0,0],'speed':0,'species':{'milk':0x1bc,'spit':0x102,'bubble':0x1be}[kind],'diameter':{'milk':0xe666,'spit':0x7333,'bubble':0x9999}[kind]});h.actor(0x204000,{'position':[3*Q,3*Q,0],'direction':[Q,0,0],'speed':0});h.actor(0x206000,{'position':target,'direction':[Q,0,0],'speed':0,'diameter':0xe666,'species':[0,2,5,8][n%4]})
 for slot,ptr in enumerate([0x204000,0x206000,0,0]):h.w(0x4e0fe0+slot*4,ptr)
 creatorPresent=kind=='milk' or n%7!=0
 h.w(0x4e0fe0,0x204000 if creatorPresent else 0)
 h.w(0x20200c,0x20000000);h.w(0x202168,0);h.w(0x20216c,-1);h.w(0x202170,angle);h.w(0x204578,force)
 for i,v in enumerate(pending):h.w(0x206190+i*4,v)
 h.call({'milk':0x435780,'spit':0x4325a0,'bubble':0x4333f0}[kind],[0x202000,0x206000])
 cases.append({'kind':kind,'creatorPresent':creatorPresent,'angle':angle,'force':force,'position':position,'target':target,'pending':pending,'result':{'soundIds':list(sounds),'solid':bool(h.r(0x20200c)&0x20000000),'remove':bool(h.r(0x20200c)&0x80000000),'hit':h.r(0x20216c)==1,'pending':[h.r(0x206190+i*4) for i in range(3)]}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_projectile_hits.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-projectile-hits.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'hitCases':len(cases)})
