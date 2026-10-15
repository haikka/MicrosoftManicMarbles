#!/usr/bin/env python3
"""Original fall/nuke callbacks including projection, primary sizing and deformation.

Skips depth-list writes and sprite animation dispatch; native0x419220/0x419830
and movement run. Nuke entry's random sample is fixed to0. No Windows calls.
"""
from pathlib import Path
from itertools import product
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.w(0x4db350,-2424);camera=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());h.w(0x4e0b3c,0x20b000);h.w(0x20b028,camera['focal'])
for i,v in enumerate(camera['cases'][1]['matrix']):h.w(0x20b038+i*4,v)
h.call(0x420c30);characters=json.loads((root/'analysis/character_tables.json').read_text());skip={0x43bbc0:0,0x42ab30:8,0x423b00:8,0x4239a0:8,0x41a2a0:8}
def hook(u,a,size,data):
 if a not in skip:return
 sp=u.reg_read(UC_X86_REG_ESP);u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+skip[a]);u.reg_write(UC_X86_REG_EAX,0)
h.u.hook_add(UC_HOOK_CODE,hook);cases=[]
for species,(path,zdir),jump,active,offense in product([0,2,5,8],[('fall',-65536),('fall',0),('fall',65536),('nuke',0)],[False,True],[False,True],[False,True]):
 actor=0x202000;stats=characters[species]['stats_raw'];h.actor(actor,{'species':species,'flags':stats[0],'active':(0x100 if jump else 0)|(0x800 if active else 0),'diameter':0xcf5c,'position':[65536,0,2*65536],'direction':[65536,0,zdir],'speed':6000});h.w(actor+0xc,0x20000000);h.w(actor+0xe0,0x44d428);h.w(actor+0x800,10);h.w(actor+0x804,0x209000);h.w(actor+0x808,0x20a000);h.u.mem_write(0x209000,b'\0'*160)
 for j in range(10):h.w(0x20900c+j*16,65536)
 h.w(0x209010,0xe666)
 for j,v in enumerate(stats):h.w(actor+0x544+j*4,v)
 h.w(actor+0x584,stats[14]-2 if offense else 0);h.w(actor+0x594,stats[18]-2 if active else 0)
 if path=='nuke':h.call(0x4160d0,[actor])
 steps=[]
 for tick in range(3):
  h.call(0x4169b0 if path=='fall' else 0x415fc0,[actor]);steps.append({'visual':{'scale':[h.r(actor+0x5c),h.r(actor+0x60)],'scaled':bool(h.r(actor+0xc0)&0x40),'quad':[[h.r(actor+0x88+j*8),h.r(actor+0x8c+j*8)] for j in range(4)]},'meshDiameter':h.r(0x209010)})
 cases.append({'species':species,'path':path,'zdir':zdir,'jump':jump,'active':active,'offense':offense,'steps':steps})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_forced_sprite_deformation.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-forced-sprite-deformation.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'sequences':len(cases),'callbacks':sum(len(c['steps']) for c in cases)})
