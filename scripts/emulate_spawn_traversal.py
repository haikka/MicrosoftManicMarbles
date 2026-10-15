#!/usr/bin/env python3
"""Original allocation/list manager with a synthetic one-shot spawning callback.

A tiny x86 callback calls the real0x4392b0 and0x439120, then restores its
record-only callback. Only malloc is supplied. This isolates cached-next
traversal; it is not an original gameplay/scene execution.
"""
from pathlib import Path
from itertools import product
import json,hashlib,struct
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.u.mem_map(0x300000,0x100000);heap=0x300000;events=[];cases=[]
h.u.mem_write(0x100100,bytes.fromhex('c20400'))
def hook(uc,entry,size,user):
 global heap
 sp=uc.reg_read(UC_X86_REG_ESP)
 if entry in [0x100100,0x100200]:events.append(h.r(h.r(sp+4)+0x14))
 if entry!=0x43be10:return
 value=heap;heap+=(h.r(sp+4)+15)&~15;uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4);uc.reg_write(UC_X86_REG_EAX,value)
h.u.hook_add(UC_HOOK_CODE,hook)
def add(identifier,priority):
 ptr=h.call(0x4392b0,[0x50,0x100100]);h.w(ptr+0x14,identifier)
 if priority!=0x1000:h.call(0x439120,[ptr,priority])
 return ptr
for spawner,existing200,existing1000,priority in product(range(4),range(3),range(3),[0x200,0x1000]):
 heap=0x300000;h.w(0x4bdc38,0);h.w(0x4bdc3c,0)
 players=[add(i,0x100) for i in range(4)]
 for i in range(existing200):add(10+i,0x200)
 for i in range(existing1000):add(20+i,0x1000)
 code=bytearray.fromhex('538b5c2408')
 def call(address):
  code.append(0xe8);code.extend(struct.pack('<i',address-(0x100200+len(code)+4)))
 code.extend(b'\x68'+struct.pack('<I',0x100100)+b'\x6a\x50');call(0x4392b0);code.extend(bytes.fromhex('c74014')+struct.pack('<I',100))
 if priority!=0x1000:
  code.extend(b'\x68'+struct.pack('<I',priority)+b'\x50');call(0x439120)
 code.extend(bytes.fromhex('c7431c')+struct.pack('<I',0x100100)+bytes.fromhex('5bc20400'));h.u.mem_write(0x100200,bytes(code));h.w(players[spawner]+0x1c,0x100200)
 events.clear();h.call(0x439140);first=list(events);events.clear();h.call(0x439140);second=list(events)
 cases.append({'spawner':spawner,'existing200':existing200,'existing1000':existing1000,'priority':priority,'result':{'first':first,'second':second}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_spawn_traversal.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-spawn-traversal.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'spawnCases':len(cases),'deferred':sum(100 not in c['result']['first'] for c in cases)})
