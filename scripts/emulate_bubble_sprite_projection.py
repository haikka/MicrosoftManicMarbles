#!/usr/bin/env python3
"""Original bubble two-vertex43b740 mesh ->41d210 projection ->419e90 rectangle.

Only malloc is supplied. Mesh construction, original camera projection and
rectangle writes execute unhooked. Does not emulate whole bubble flight/order.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);fixture=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());actor=0x202000;camera=0x200000;heap=0x20c000;cases=[];rng=random.Random(5501)
def alloc(u,a,size,data):
 global heap
 sp=u.reg_read(UC_X86_REG_ESP);n=h.r(sp+4);ptr=heap;heap+=(n+15)&~15;u.mem_write(ptr,b'\0'*n);u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EAX,ptr)
h.u.hook_add(UC_HOOK_CODE,alloc,begin=0x43be10,end=0x43be10);h.w(0x4e0b3c,camera);h.w(camera+40,fixture['focal']);h.call(0x420c30)
for n in range(160):
 matrix=fixture['cases'][n%len(fixture['cases'])]['matrix']
 for i,v in enumerate(matrix):h.w(camera+56+i*4,v)
 position=[rng.randrange(-8*65536,8*65536),rng.randrange(-8*65536,8*65536),rng.randrange(-3*65536,4*65536)];h.actor(actor,{'species':0x1be,'direction':[0,0,0],'speed':0,'position':position});heap=0x20c000;h.call(0x43b740,[actor,0x9999,0,0,2]);h.call(0x41d210,[actor+0x800]);h.call(0x419e90,[actor+0xfc,h.r(actor+0x808)]);quad=[[h.r(actor+0x128+i*8),h.r(actor+0x12c+i*8)] for i in range(4)];cases.append({'position':position,'diameter':0x9999,'matrix':matrix,'quad':quad})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases};(root/'analysis/native_bubble_sprite_projection.json').write_text(json.dumps(report,separators=(',',':'))+'\n');(root/'tests/fixtures/native-bubble-sprite-projection.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'rectangles':len(cases)})
