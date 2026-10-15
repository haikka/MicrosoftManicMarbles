#!/usr/bin/env python3
"""Actual four-device0x425420 poll and missing-actor0x40efa0 branch.

Only CRT rand returns supplied. No Windows input paths selected: all four
configured devices are CPUs, with player-table entries absent.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);rng=random.Random(2310);values=[];calls=0

def hook(uc,entry,size,user):
 global calls
 if entry!=0x43bbc0:return
 sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,values[calls]);calls+=1
h.u.hook_add(UC_HOOK_CODE,hook);cases=[]
for n in range(160):
 tick=[0,29,30,31,100,200][n%6];frame=rng.randrange(32768);values=[rng.randrange(32768) for _ in range(4)];contexts=[{'mask':rng.randrange(16)*256+7,'deadline':[tick-1,tick,tick+1,30][i]} for i in range(4)];calls=0
 h.w(0x44b5a0,tick);h.w(0x4e146c,frame)
 for i,c in enumerate(contexts):h.w(0x4e0fe0+i*4,0);h.w(0x4f70d0+i*52,7);h.w(0x456698+i*4,c['mask']);h.w(0x4566b8+i*4,c['deadline']);h.w(0x481fe8+i*60,0)
 h.call(0x425420)
 cases.append({'tick':tick,'frameRandom':frame,'random':values,'contexts':contexts,'result':[{'context':{'mask':h.r(0x456698+i*4),'deadline':h.r(0x4566b8+i*4)},'mask':h.r(0x481fe8+i*60)} for i in range(4)],'randomCalls':calls})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_dead_cpu_input.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-dead-cpu-input.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'fullInputPolls':len(cases),'deadCpuCases':len(cases)*4})
