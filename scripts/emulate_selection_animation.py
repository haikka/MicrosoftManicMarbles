#!/usr/bin/env python3
"""Original selection ambient instructions41fafb..41fb82 plus424b20 dispatch.

Uses19 descriptors constructed by actual41f540 prefix. Supplies only platform
bitmap/allocation boundaries, stack pointer arrays, RNG seed and millisecond
presentation clocks. Does not execute the input graph or establish Windows GUI
pacing. Visibility calls and native RNG/restarts/dispatcher execute unchanged.
"""
from pathlib import Path
import json,runpy,hashlib
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];init=runpy.run_path(str(root/'scripts/emulate_selection_construction.py'));h=init['h'];nodes=init['nodes'];h.u.hook_del(init['hooks'][0x424c60]);h.call(0x424c60,[nodes[-1],100]);h.call(0x424960,[nodes[-1]])
addresses=[*nodes,*[h.r(p+0x24) for p in nodes]];saved={p:bytes(h.u.mem_read(p,0x44 if p in nodes else 0x60)) for p in addresses};cases=[]
for seed in [1996,1776]:
 for period in [16,51]:
  for p,data in saved.items():h.u.mem_write(p,data)
  h.w(0x44fe3c,seed);rows=[];base=0x21e000
  for i,node in enumerate(nodes[:9]):h.w(base+0x168+i*4,node)
  for i,node in enumerate(nodes[9:18]):h.w(base+0x74+i*4,node)
  for frame in range(400):
   elapsed=frame*period;h.reset_fpu();h.u.reg_write(UC_X86_REG_ESP,base);h.u.emu_start(0x41fafb,0x41fb82,count=20000)
   assert h.u.reg_read(UC_X86_REG_EIP)==0x41fb82
   h.w(0x483f90,100000+elapsed);h.call(0x424b20)
   rows.append({'elapsed':elapsed,'rng':h.r(0x44fe3c)&0xffffffff,'nodes':[[h.r(p),h.r(p+0x30),h.r(p+0x34),int(not(h.r(h.r(p+0x24))&0x80000000))] for p in nodes]})
  cases.append({'seed':seed,'period':period,'rows':rows})
report={'scope':__doc__,'executableSha256':hashlib.sha256((root/'original/Mmarbles/App/marbles.mmb').read_bytes()).hexdigest(),'cases':cases};(root/'tests/fixtures/native-selection-animation.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'cases':len(cases),'ambientUpdates':sum(len(c['rows']) for c in cases),'spriteObservations':sum(len(c['rows'])*len(nodes) for c in cases)})
