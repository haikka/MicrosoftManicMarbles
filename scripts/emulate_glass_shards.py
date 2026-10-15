#!/usr/bin/env python3
"""Original glass-fragment constructor0x43b320 and flight0x43b1f0.

Real CRT RNG, mesh copy, XYZ motion/rotation and projection execute. Allocation
is supplied; depth-list insertion/reprioritization is bypassed. No pixel draw.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.u.mem_map(0x300000,0x100000);heap=0x300000;rng=random.Random(4800);camera=0x20b000;parent=0x202000

def hook(u,a,size,data):
 global heap
 if a not in [0x43be10,0x4238e0,0x4239a0]:return
 sp=u.reg_read(UC_X86_REG_ESP);value=0;pop=8
 if a==0x43be10:n=h.r(sp+4);value=heap;heap+=(n+15)&~15;assert heap<0x400000;u.mem_write(value,b'\0'*n);pop=0
 u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4e0b3c,camera)
for j,v in enumerate([0,20*65536,19*65536,0,0,0,0,-47514,45138]):h.w(camera+j*4,v)
h.w(camera+56+15*4,65536);h.w(camera+40,0x1e00000);h.call(0x41c9d0,[camera]);h.call(0x420c30);h.w(0x4db350,-2424)
def state(ptr):
 t=h.r(ptr+0x24);return {'position':[h.r(t+12+j*4) for j in range(3)],'velocity':[h.r(ptr+0x28+j*4) for j in range(3)],'rotation':[h.r(t+24+j*4) for j in range(3)],'spin':h.r(ptr+0x10),'removePending':bool(h.r(ptr+0xc)&0x80000000)}
cases=[]
for n in range(64):
 heap=0x300000;h.w(0x4bdc38,0);h.w(0x4bdc3c,0);position=[rng.randrange(-4*65536,4*65536),8*65536,0];normal=[0,0x400000,0x800000,0xc00000][n%4];frame=rng.randrange(32768);seed=rng.randrange(0x100000000);h.actor(parent,{'position':position,'direction':[0,0,0],'speed':0});h.w(parent+0xfc,normal);h.w(parent+0xe0,0x44fc10);h.w(parent+0xe4,0x20d000);h.w(0x4e146c,frame);h.w(0x44fe3c,seed);ptr=h.call(0x43b320,[parent]);t=h.r(ptr+0x24);birth=state(ptr);mesh=[[h.r(h.r(t+4)+i*16+j*4) for j in range(4)] for i in range(4)];rows=[]
 for tick in range(40):
  h.call(0x43b1f0,[ptr]);rows.append({'state':state(ptr),'projected':[[h.r(h.r(t+8)+i*16+j*4) for j in range(4)] for i in range(4)]})
  if rows[-1]['state']['removePending']:break
 cases.append({'parent':position,'normal':normal,'frameRandom':frame,'seed':seed,'afterSeed':h.r(0x44fe3c)&0xffffffff,'birth':birth,'mesh':mesh,'rows':rows})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases}
for path in ['analysis/native_glass_shards.json','tests/fixtures/native-glass-shards.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'births':len(cases),'updates':sum(len(c['rows']) for c in cases)})
