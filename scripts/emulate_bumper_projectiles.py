#!/usr/bin/env python3
"""Execute complete original0x439d30 for its four supported projectile IDs.

No behavior hooks. Actual distance, heading and fixed-point math execute.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();cases=[];rng=random.Random(49)
for species,diameter in [(0x102,0x7333),(0x1bc,0xe666),(0x1be,0x9999),(0x1c0,0x9999)]:
 for n in range(128):
  bumper={'x':0,'y':4*65536,'diameter':2*65536};position=[rng.randint(-110000,110000),bumper['y']+rng.randint(-110000,110000),rng.choice([-65536,0,65536,0x13333,0x13334])];velocity=[1234,-5678,9012]
  actor={'species':species,'diameter':diameter,'position':position,'direction':[65536,0,0],'speed':20000,'velocity':velocity}
  h.actor(0x202000,actor);h.actor(0x204000,{'position':[bumper['x'],bumper['y'],0],'diameter':bumper['diameter'],'direction':[0,0,0],'speed':0})
  for j,v in enumerate(velocity):h.w(0x202184+j*4,v)
  hit=bool(h.call(0x439d30,[0x204000,0x202000]));result={'hit':hit,'position':[h.r(0x20280c+j*4) for j in range(3)],'velocity':[h.r(0x202184+j*4) for j in range(3)],'remove':bool(h.r(0x20200c)&0x80000000)};cases.append({'actor':actor,'bumper':bumper,'result':result})
report={'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for path in ['analysis/native_bumper_projectiles.json','tests/fixtures/native-bumper-projectiles.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'callbacks':len(cases),'hits':sum(c['result']['hit'] for c in cases)})
