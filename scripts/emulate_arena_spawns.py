#!/usr/bin/env python3
"""Original player constructor0x414a00 at the three arena spawn descriptors.

Malloc and HUD object boundary supplied; depth-list/debug formatting/writes and sprite
animation dispatch are bypassed. Player geometry, stats, species, input mapping
and original spawn position writes execute. No Windows startup or asset loads.
"""
from pathlib import Path
import json,hashlib,struct
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.u.mem_map(0x300000,0x100000);heap=0x300000;skip={0x43bb40:0,0x4238e0:8,0x4239d0:8,0x4239a0:8,0x41d4f0:4,0x42ab30:8};allocations=[]
def finish(u,sp,pop,value=0):u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
trace=[]
def hook(u,a,size,data):
 trace.append(a)
 if len(trace)>80:trace.pop(0)
 global heap
 if a not in [0x43be10,0x438170,*skip]:return
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x43be10:
  n=h.r(sp+4);ptr=heap;heap+=(n+15)&~15;assert heap<0x400000;u.mem_write(ptr,b'\0'*n);allocations.append(n);finish(u,sp,0,ptr)
 elif a==0x438170:finish(u,sp,12,0x20d000)
 else:finish(u,sp,skip[a])
h.u.hook_add(UC_HOOK_CODE,hook);cases=[]
for arena,descriptor in [(1,0x44fa10),(5,0x44ac70),(8,0x44cc98)]:
 heap=0x300000;h.w(0x4bdc38,0);h.w(0x4bdc3c,0);rows=[];raw=list(struct.unpack('<8i',h.u.mem_read(descriptor,32)))
 for slot,species in enumerate([0,2,5,8]):
  h.w(0x4f70cc+slot*52,species);x,y=raw[slot*2:slot*2+2];
  try:ptr=h.call(0x414a00,[slot,x,y,0x20e000,0x20e800])
  except Exception:
   print('trace',*[hex(a) for a in trace], 'esp',hex(h.u.reg_read(UC_X86_REG_ESP)));raise
  transform=h.r(ptr+0x24);rows.append({'slot':slot,'species':h.r(ptr+0x14),'position':[h.r(transform+12+j*4) for j in range(3)],'diameter':h.r(ptr+0x28),'meshDiameter':h.r(h.r(transform+4)+16),'chargeAngle':h.r(ptr+0x1b0),'heading':h.r(ptr+0x4c8),'inputPointer':h.r(ptr+0x440)})
 cases.append({'arena':arena,'descriptor':hex(descriptor),'descriptorBytes':bytes(h.u.mem_read(descriptor,32)).hex(),'players':rows})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'arenas':cases};(root/'analysis/native_arena_spawns.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-arena-spawns.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print([{'arena':c['arena'],'positions':[p['position'] for p in c['players']]} for c in cases])
