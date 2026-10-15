#!/usr/bin/env python3
"""Actual forced fall/nuke entry/flight preserve source action flags/counters.

Only projection/depth/sprite presentation is bypassed; rand returns0.
"""
from pathlib import Path
from itertools import product
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();cases=[]
skip={0x43bbc0:0,0x41d210:4,0x42ab30:8,0x423b00:8,0x4239a0:8,0x41a2a0:8}
def hook(uc,entry,size,user):
 if entry not in skip:return
 sp=uc.reg_read(UC_X86_REG_ESP);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+skip[entry]);uc.reg_write(UC_X86_REG_EAX,0)
h.u.hook_add(UC_HOOK_CODE,hook)
for path,flags in product(['fall','nuke'],[3,0x43,0x83,0xc3,0x200c3,0x201c3,0x220c3,0x403,0x204c3]):
 h.actor(0x202000,{'species':0,'position':[65536,0,65536],'direction':[0,0,0],'speed':0,'active':flags});h.w(0x20200c,0x20000000);h.w(0x202804,0x206000);h.w(0x202808,0x207000);h.w(0x202564,12);h.w(0x202574,23);h.w(0x202584,34);h.w(0x202594,45);steps=[]
 for entry in ([0x4160d0,0x415fc0,0x415fc0] if path=='nuke' else [0x4169b0]*3):
  h.call(entry,[0x202000]);steps.append({'entry':hex(entry),'flags':h.r(0x202010),'cool':[h.r(0x202564+i*16) for i in range(4)]})
 cases.append({'path':path,'flags':flags,'steps':steps})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_forced_action_flags.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-forced-action-flags.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'sequences':len(cases),'callbacks':sum(len(c['steps']) for c in cases)})
