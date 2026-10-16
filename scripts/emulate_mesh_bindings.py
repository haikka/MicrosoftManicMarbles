#!/usr/bin/env python3
"""Original quad binding helpers: viewport/near-plane gates, retained flags and billboard rounding."""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);poly=0x200000;projected=0x201000;indices=0x202000;cases=[];base=[[10<<16,10<<16,2<<16,65536],[70<<16,14<<16,2<<16,65536],[74<<16,80<<16,2<<16,65536],[8<<16,86<<16,2<<16,65536]]
variants=[('ordinary',base),('fractional',[[p[0]+19999,p[1]-11111,p[2],p[3]] for p in base])]
for value in [-1,0,320*65536,320*65536+1]:variants.append((f'all-x-{value}',[[value,p[1],p[2],p[3]] for p in base]))
for value in [-1,0,240*65536,240*65536+1]:variants.append((f'all-y-{value}',[[p[0],value,p[2],p[3]] for p in base]))
for value in [65535,65536,65537]:variants.append((f'one-depth-{value}',[[*p[:2],value if i==2 else p[2],p[3]] for i,p in enumerate(base)]))
variants.append(('cross-screen',[[-20<<16,-20<<16,2<<16,65536],[350<<16,-10<<16,2<<16,65536],[330<<16,280<<16,2<<16,65536],[-30<<16,260<<16,2<<16,65536]]))
for kind,entry in [('gridQuad',0x419f20),('indexedQuad',0x41a0a0),('directQuad',0x41a2a0),('billboard',0x419e90)]:
 for label,vertices in variants:
  for flags in [1,0x80000004]:
   old=[[101,102],[103,104],[105,106],[107,108]];order=[2,3,0,1] if kind=='indexedQuad' else [0,1,2,3];h.u.mem_write(poly,b'\0'*128);h.w(poly+100,flags)
   for i,p in enumerate(old):
    for j,v in enumerate(p):h.w(poly+0x2c+i*8+j*4,v)
   for i,p in enumerate(vertices):
    for j,v in enumerate(p):h.w(projected+i*16+j*4,v)
   for i,v in enumerate(order):h.w(indices+i*4,v)
   args=[poly,projected,indices] if kind=='indexedQuad' else [poly]+[projected+i*16 for i in range(4)] if kind=='gridQuad' else [poly,projected];h.call(entry,args);cases.append({'kind':kind,'label':label,'projected':vertices,'indices':order,'before':{'flags':flags,'quad':old},'expected':{'flags':h.r(poly+100)&0xffffffff,'quad':[[h.r(poly+0x2c+i*8+j*4) for j in range(2)] for i in range(4)]}})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for path in ['analysis/native_mesh_bindings.json','tests/fixtures/native-mesh-bindings.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'cases':len(cases)})
