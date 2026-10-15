#!/usr/bin/env python3
"""Actual fall/nuke callbacks retain original enlargement updates.

Runs real0x4169b0/0x415fc0 and0x419830. Projection/depth/sprite presentation
is bypassed; rand returns0. No Windows startup or substituted sizing writes.
"""
from pathlib import Path
from itertools import product
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();cases=[]
skip={0x43bbc0:0,0x41d210:4,0x42ab30:8,0x423b00:8,0x4239a0:8}
def hook(uc,entry,size,user):
 if entry not in skip:return
 sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+skip[entry]);uc.reg_write(UC_X86_REG_EAX,0)
h.u.hook_add(UC_HOOK_CODE,hook)
for path,diameter,counter,active in product(['fall','nuke'],[0xcf5c,0x10000,0x15999],[29,30,31,70],[False,True]):
 actor=0x202000;h.actor(actor,{'species':2,'flags':0x800,'active':0x800 if active else 0,'diameter':diameter,'position':[65536,0,2*65536],'direction':[0,0,0],'speed':0});h.w(actor+0xc,0x20000000);h.w(actor+0x804,0x209000);h.w(actor+0x808,0x20a000);h.w(0x209010,diameter);h.w(actor+0x58c,70);h.w(actor+0x590,40);h.w(actor+0x594,counter)
 if path=='nuke':h.call(0x4160d0,[actor])
 steps=[]
 for tick in range(3):
  h.call(0x4169b0 if path=='fall' else 0x415fc0,[actor]);steps.append({'diameter':h.r(actor+0x28),'active':bool(h.r(actor+0x10)&0x800),'counter':h.r(actor+0x594)})
 cases.append({'path':path,'diameter':diameter,'counter':counter,'active':active,'steps':steps})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_forced_enlarge.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-forced-enlarge.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'sequences':len(cases),'callbacks':sum(len(c['steps']) for c in cases)})
