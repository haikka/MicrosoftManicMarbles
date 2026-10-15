#!/usr/bin/env python3
"""Actual0x430b30 birth and0x430990 flight/projection; only allocation supplied.

Executes real sprite-list insertion, source field copy, brightness/age update,
shared transform projection and restoration. Original draw is tested separately.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.u.mem_map(0x300000,0x100000);owner=0x202000;camera=0x20b000;rng=random.Random(5200)
def allocate(u,a,size,data):
 sp=u.reg_read(UC_X86_REG_ESP);u.mem_write(0x300000,b'\0'*h.r(sp+4));u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EAX,0x300000)
h.u.hook_add(UC_HOOK_CODE,allocate,begin=0x43be10,end=0x43be10);h.w(0x4e0b3c,camera)
for i,v in enumerate([0,20*65536,19*65536,0,0,0,0,-47514,45138]):h.w(camera+i*4,v)
h.w(camera+40,0x1e00000);h.call(0x41c9d0,[camera]);h.call(0x420c30);matrix=[h.r(camera+56+i*4) for i in range(16)];cases=[]
for n in range(64):
 for address in [0x4bdc38,0x4bdc3c,0x479f48,0x479f4c]:h.w(address,0)
 position=[rng.randrange(-6*65536,6*65536),rng.randrange(-6*65536,6*65536),rng.randrange(3*65536)];diameter=[0xe666,0x11999,0x15999][n%3];scale=[[256,256],[310,202],[224,288],[288,224]][n%4];flags=4|(64 if n%5 else 0);frame=n%48
 h.actor(owner,{'position':position,'direction':[0,0,0],'speed':0});h.w(owner+0x800,2);h.w(owner+0x804,0x20d000);h.w(owner+0x808,0x20e000);h.u.mem_write(0x20d000,b'\0'*32);h.w(0x20d00c,65536);h.w(0x20d010,diameter);h.w(0x20d01c,65536);h.w(owner+0x5c,scale[0]);h.w(owner+0x60,scale[1]);h.w(owner+0x64,0x123400+frame*100);h.w(owner+0xc0,flags)
 original_quad=[[40+n,100],[96+n,100],[96+n,44],[40+n,44]]
 for j,point in enumerate(original_quad):
  for k,value in enumerate(point):h.w(owner+0x88+j*8+k*4,value)
 ptr=h.call(0x430b30,[owner]);birth={'position':[h.r(ptr+0x28+j*4) for j in range(3)],'quad':[[h.r(ptr+0x88+j*8),h.r(ptr+0x8c+j*8)] for j in range(4)],'scale':[h.r(ptr+0x5c),h.r(ptr+0x60)],'flags':h.r(ptr+0xc0)&0xffffffff,'framePointer':h.r(ptr+0x64),'brightness':h.r(ptr+0xc4),'age':h.r(ptr+0x10),'drawPriority':h.r(ptr+0x58)&0xffffffff};rows=[]
 for tick in range(17):
  h.call(0x430990,[ptr]);rows.append({'brightness':h.r(ptr+0xc4),'age':h.r(ptr+0x10),'removePending':bool(h.r(ptr+0xc)&0x80000000),'quad':[[h.r(ptr+0x88+j*8),h.r(ptr+0x8c+j*8)] for j in range(4)],'projected':[h.r(0x20e000+j*4) for j in range(4)],'restoredPosition':[h.r(owner+0x80c+j*4) for j in range(3)],'restoredVertexCount':h.r(owner+0x800)})
 cases.append({'position':position,'diameter':diameter,'scale':scale,'flags':flags,'frame':frame,'originalQuad':original_quad,'birth':birth,'rows':rows})
depth_cases=[]
for n in range(128):
 for address in [0x479f48,0x479f4c]:h.w(address,0)
 sprite=0x20f000;point=0x20f100;h.u.mem_write(sprite,b'\0'*128);y=rng.randrange(-12*65536,12*65536);z=rng.randrange(-12*65536,12*65536);flags=[60,10,0x8000003c,0x40000064][n%4];h.w(point,0);h.w(point+4,y);h.w(point+8,z);h.call(0x4238e0,[sprite,flags]);value=h.call(0x423b00,[sprite,point])&0xffffffff;depth_cases.append({'y':y,'z':z,'flags':flags,'priority':value})
report={'depthCases':depth_cases,'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cameraMatrix':matrix,'cases':cases}
for name in ['analysis/native_afterimage_objects.json','tests/fixtures/native-afterimage-objects.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'births':len(cases),'updates':sum(len(c['rows']) for c in cases)})
