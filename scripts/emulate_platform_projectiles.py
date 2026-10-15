#!/usr/bin/env python3
"""Actual platform0x40ccb0 projectile branches, including milk retarget reset."""
from pathlib import Path
import json,hashlib,itertools
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.w(0x4bd9d0+16*4,0);cases=[];Q=65536
for species,position,direction,kind,tick in itertools.product([0x102,0x1be,0x1bc],[[80000,0,0],[-80000,0,0],[0,80000,0],[0,-80000,0],[0,0,0],[80000,80000,0],[-80000,-80000,0],[80000,0,160000]],[[Q,0,0],[-Q,0,0],[0,Q,0],[0,-Q,0]],[0x5001,0x5004],[300,301]):
 h.actor(0x204000,{'species':kind,'direction':[0,0,0],'speed':0,'position':[0,0,0]});h.w(0x204804,0x204a00);h.w(0x204a08,0x24000);h.w(0x20401c,0x40d190)
 actor={'species':species,'diameter':{0x102:0x7333,0x1be:0x9999,0x1bc:0xe666}[species],'position':position,'direction':direction,'speed':22282};h.actor(0x202000,actor);h.w(0x202170,0x123456);h.w(0x20216c,2);h.w(0x44b5a0,tick);h.call(0x40ccb0,[0x204000,0x202000])
 callback=h.r(0x20401c);code=h.u.mem_read(callback,5);callback=callback+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else callback
 cases.append({'actor':actor,'platform':{'x':0,'y':0,'height':0x24000,'kind':kind},'tick':tick,'result':{'position':[h.r(0x20280c+4*i) for i in range(3)],'direction':[h.r(0x20219c+4*i) for i in range(3)],'angle':h.r(0x202170),'target':h.r(0x20216c),'remove':h.r(0x20200c)<0,'lower':callback==0x40d420}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_platform_projectiles.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-platform-projectiles.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'platformProjectileCases':len(cases)})
