#!/usr/bin/env python3
"""Actual0x416c90 directional acquisition, no hooks, including invalid masks."""
from pathlib import Path
import json,hashlib,random,struct
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(2200);cases=[];Q=65536
for n in range(640):
 slot=n%4;mask=(n%16)<<8;adjacent=(n//16)%2;positions=[[rng.randrange(-8*Q,8*Q),rng.randrange(-8*Q,8*Q),0] for _ in range(4)];present=[bool(rng.randrange(4)) for _ in range(4)];present[slot]=True;flags=0xa500|slot
 if n<128:
  # Deliberate sector endpoints and sub-table quantization, near and distant.
  positions[slot]=[0,0,0];a=([0,0x100000,0xf00000,0x300000,0x500000,0x700000,0x900000,0xb00000][n%8]+[-1,0,1][n%3])&0xffffff;positions[(slot+1)%4]=[h.call(0x40b020,[a])*4,h.call(0x40b000,[a])*4,0];present[(slot+1)%4]=True
 for i,position in enumerate(positions):
  ptr=0x202000+i*0x2000;h.actor(ptr,{'position':position,'direction':[Q,0,0],'speed':0});h.w(0x4e0fe0+i*4,ptr if present[i] else 0)
 actor=0x202000+slot*0x2000;h.w(actor+0x440,0x20c000);h.w(0x20c024,mask);h.w(actor+0x10,flags);h.w(0x20d000,0x12345678)
 found=h.call(0x416c90,[actor,adjacent,0x20d000]);cases.append({'slot':slot,'mask':mask,'adjacent':adjacent,'positions':positions,'present':present,'flags':flags,'result':{'found':bool(found),'angle':h.r(0x20d000),'flags':h.r(actor+0x10)}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'sectors':list(struct.unpack('<16i',h.u.mem_read(0x44c418,64))),'cases':cases};(root/'analysis/native_target_acquisition.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-target-acquisition.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'acquisitionCases':len(cases)})
