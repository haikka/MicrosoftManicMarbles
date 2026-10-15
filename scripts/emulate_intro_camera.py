#!/usr/bin/env python3
"""Original intro controller constructor, camera callbacks and input gate.

Actual0x42eec0/0x42e7e0/0x42e690/0x42d960 run with real matrix helpers.
Only allocation and character-voice platform boundaries are supplied. Actor
transforms are stationary supplied data; no player/AI/arena update is claimed.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.u.mem_map(0x300000,0x10000);heap=0x300000;camera=0x20b000;voices=[];tick=0

def hook(u,a,size,data):
 global heap
 if a not in [0x43be10,0x42d6b0,0x42d6f0]:return
 sp=u.reg_read(UC_X86_REG_ESP);value=0;pop=0
 if a==0x43be10:value=heap;heap+=(h.r(sp+4)+15)&~15;assert heap<0x310000
 else:
  pop=4 if a==0x42d6b0 else 0;voices.append({'tick':tick,'action':'start' if pop else 'stop','species':h.r(sp+4) if pop else None})
 u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
h.u.hook_add(UC_HOOK_CODE,hook)
def resolve(p):
 for _ in range(8):
  if h.u.mem_read(p,1)!=b'\xe9':return p
  p=(p+5+h.r(p+1))&0xffffffff
 raise RuntimeError('thunk loop')
def pose():return {'eye':[h.r(camera+j*4) for j in range(3)],'target':[h.r(camera+12+j*4) for j in range(3)],'up':[h.r(camera+24+j*4) for j in range(3)],'matrix':[h.r(camera+56+j*4) for j in range(16)]}
spawns=json.loads((root/'analysis/native_arena_spawns.json').read_text())['arenas'];cases=[]
for arena in spawns:
 for humans,round_count in [(1,0),(2,0),(5,0),(15,0),(0,0),(1,1),(1,3)]:
  heap=0x300000;voices.clear();tick=0;h.call(0x414760);camera=h.r(0x4e0b3c);h.w(0x4bdc38,0);h.w(0x4bdc3c,0);h.w(0x44b190,round_count)
  for slot in range(4):h.w(0x4f70d0+slot*52,1 if humans&(1<<slot) else 7);h.w(0x4f70cc+slot*52,[0,2,5,8][slot])
  
  if round_count>0:
   for j,v in enumerate([0,-47514,45138]):h.w(camera+24+j*4,v)
  h.call(0x42eec0,[0,0x4010e1]);controller=h.r(0x4bdbbc)
  for slot,p in enumerate(arena['players']):
   ptr=0x202000+slot*0x1000;h.actor(ptr,{'position':p['position'],'direction':[0,0,0],'speed':0});h.w(0x4e0fe0+slot*4,ptr)
  initial=pose();initial_state={'mode':h.r(controller+0x10),'current':h.r(controller+0x84),'next':h.r(controller+0x88),'callback':hex(resolve(h.r(controller+0x1c)))};rows=[]
  for tick in range(600):
   callback=resolve(h.r(controller+0x1c))
   if callback==0x42e1e0:break
   h.call(callback,[controller]);rows.append({'tick':tick,'callback':hex(callback),'nextCallback':hex(resolve(h.r(controller+0x1c))),'mode':h.r(controller+0x10),'current':h.r(controller+0x84),'next':h.r(controller+0x88),'controlsEnabled':bool(h.call(0x42d960)),'camera':pose()})
  else:raise RuntimeError('intro did not finish')
  cases.append({'arena':arena['arena'],'humans':humans,'roundCount':round_count,'positions':[p['position'] for p in arena['players']],'initial':initial,'initialState':initial_state,'rows':rows,'voices':list(voices)})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases}
for path in ['analysis/native_intro_camera.json','tests/fixtures/native-intro-camera.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print([{'arena':c['arena'],'humans':c['humans'],'round':c['roundCount'],'updates':len(c['rows']),'voices':c['voices']} for c in cases])
