#!/usr/bin/env python3
"""Actual spit/milk hit callbacks; no hooks or Windows startup."""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(2110);cases=[];Q=65536
for n in range(240):
 kind=['spit','milk'][n%2];angle=rng.randrange(0x1000000);force=rng.randrange(1000,40000);position=[rng.randrange(-Q,Q) for _ in range(3)];target=[0,0,0];pending=[rng.randrange(-10000,10001) for _ in range(3)]
 h.actor(0x202000,{'position':position,'direction':[Q,0,0],'speed':0,'species':0x1bc if kind=='milk' else 0x102,'diameter':0xe666 if kind=='milk' else 0x7333});h.actor(0x204000,{'position':[3*Q,3*Q,0],'direction':[Q,0,0],'speed':0});h.actor(0x206000,{'position':target,'direction':[Q,0,0],'speed':0,'diameter':0xe666,'species':[0,2,5,8][n%4]})
 for slot,ptr in enumerate([0x204000,0x206000,0,0]):h.w(0x4e0fe0+slot*4,ptr)
 h.w(0x202168,0);h.w(0x20216c,-1);h.w(0x202170,angle);h.w(0x204578,force)
 for i,v in enumerate(pending):h.w(0x206190+i*4,v)
 h.call(0x435780 if kind=='milk' else 0x4325a0,[0x202000,0x206000])
 cases.append({'kind':kind,'angle':angle,'force':force,'position':position,'target':target,'pending':pending,'result':{'hit':h.r(0x20216c)==1,'pending':[h.r(0x206190+i*4) for i in range(3)]}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_projectile_hits.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-projectile-hits.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'hitCases':len(cases)})
