#!/usr/bin/env python3
"""Original424b20 GUI sprite advancement and424ca0 restart semantics.

A preallocated sprite/widget is supplied; actual frame/timestamp/flag and source
rectangle updates execute original instructions. No Windows renderer or input
loop is run. Clock units are the original GUI's GetTickCount milliseconds.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);node=0x202000;art=0x204000;cases=[]
times=[0,1,30,50,51,80,100,101,102,151,152,200,250,500,501,502,900,1000,1020,1500,2000,5000,5100,5151,5202,5304,5355,5406]
for count in [5,12,22]:
 for period in [0,30,50,100]:
  for flags in [6,8,10]:
   h.u.mem_write(node,bytes(0x44));h.u.mem_write(art,bytes(0x50));columns=6 if count==12 else 5;width=56 if columns==6 else 96;height=56 if columns==6 else 58
   for off,v in {0:flags,0x18:0x424f30,0x24:art,0x38:count,0x3c:period,0x40:columns}.items():h.w(node+off,v)
   for off,v in {0x10:width,0x14:height,0x24:0,0x28:0,0x2c:width,0x30:height}.items():h.w(art+off,v)
   h.w(0x479f68,node);rows=[]
   for i,time in enumerate(times):
    restart=i in [5,17]
    if restart:h.call(0x424ca0,[node])
    now=100000+time;h.w(0x483f90,now);h.call(0x424b20);rows.append({'time':now,'restart':restart,'flags':h.r(node)&0xffffffff,'last':h.r(node+0x30)&0xffffffff,'frame':h.r(node+0x34),'rect':[h.r(art+0x24+j*4) for j in range(4)]})
   cases.append({'count':count,'period':period,'initialFlags':flags,'columns':columns,'width':width,'height':height,'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases};(root/'tests/fixtures/native-gui-animation.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'cases':len(cases),'updates':sum(len(c['rows']) for c in cases),'restarts':sum(sum(r['restart'] for r in c['rows']) for c in cases)})
