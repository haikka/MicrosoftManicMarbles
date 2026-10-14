#!/usr/bin/env python3
"""Run the real AI wrapper across CPU-only duel transitions; hook only rand."""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';scenarios=[]
for sequence in [[15,15,15],[7,7,7],[6,6,6],[6,7,7],[2,2,2],[3,3,3],[14,6,6,6],[15,7,6,6]]:
 h=NativeHarness(exe);h.trig()
 def rand(uc,entry,size,user):
  if entry==0x43bbc0:
   sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,255)
 h.u.hook_add(UC_HOOK_CODE,rand);h.w(0x4566b0,0);h.w(0x45663c,-1);h.w(0x44b118,-1);h.w(0x456654,0);h.w(0x4566d0,0);h.w(0x456650,h.r(0x44b040+8))
 for n in range(4):
  addr=0x202000+n*0x1000;h.actor(addr,{'species':0,'direction':[65536,0,0],'speed':0,'position':[(-3 if n%2 else 3)*65536,(n-2)*65536,0]});h.w(addr+0x540,4);h.w(addr+0x514,1);h.w(addr+0x51c,1000);h.w(addr+0x524,6*65536);h.w(addr+0x528,5*65536);h.w(0x4f70d0+n*52,7 if n else 0)
 rows=[]
 for step,live in enumerate(sequence):
  tick=100+step;h.w(0x44b5a0,tick);h.w(0x4e146c,1)
  for n in range(4):h.w(0x4e0fe0+n*4,0x202000+n*0x1000 if live&(1<<n) else 0)
  slot=next(n for n in range(1,4) if live&(1<<n));h.call(0x40efa0,[slot])
  rows.append({'tick':tick,'live':live,'liveCount':h.r(0x4566c8),'cpuCount':h.r(0x4566a8),'deadline':h.r(0x4566b0),'marked':h.r(0x45663c)==1,'skills':[h.r(0x202540+n*0x1000) for n in range(4)]})
 scenarios.append({'sequence':sequence,'rows':rows})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scenarios':scenarios,'scope':'Actual0x40efa0 wrapper, device query, hazard search, root dispatch and skill change; only rand return supplied. No Windows startup.'}
(root/'analysis/native_ai_duel_wrapper.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-ai-duel-wrapper.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'scenarios':len(scenarios),'ticks':sum(len(s['rows']) for s in scenarios)})
