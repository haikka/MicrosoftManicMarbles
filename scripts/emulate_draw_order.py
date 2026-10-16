#!/usr/bin/env python3
"""Actual4235f0 insertion and423690 unsigned priority changes, including retained ties."""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);head=0x200000;cases=[];rng=random.Random(1996)
for case in range(16):
 h.w(head,0);h.w(head+4,0);initial=[];addresses=[0x201000+i*16 for i in range(20)];keys=[0,4,4,8,16,0x40001e0,0x5000248,0x80000000,0xffffffff]
 for i,address in enumerate(addresses):
  value=keys[rng.randrange(len(keys))];h.u.mem_write(address,b'\0'*16);h.w(address+8,value);h.call(0x4235f0,[address,head]);initial.append({'id':i,'priority':value})
 def snapshot():
  order=[];p=h.r(head)
  while p:order.append(addresses.index(p));p=h.r(p);assert len(order)<=20
  return order
 start=snapshot();updates=[]
 for step in range(64):
  i=rng.randrange(20);value=keys[rng.randrange(len(keys))];h.call(0x423690,[addresses[i],value,head]);updates.append({'id':i,'priority':value,'order':snapshot()})
 cases.append({'initialNodes':initial,'initialOrder':start,'updates':updates})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for name in ['analysis/native_draw_order.json','tests/fixtures/native-draw-order.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'insertions':320,'changes':1024})
