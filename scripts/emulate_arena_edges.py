#!/usr/bin/env python3
"""Original trap contact, Second Chance and bumper cases in a memory-only x86 harness."""
from pathlib import Path
import json,hashlib,itertools
from native_harness import NativeHarness
from unicorn.x86_const import UC_X86_REG_ESP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig()
for cell in range(324):h.w(0x4db358+44*cell,0x428710);h.w(0x4db37c+44*cell,0x208000)
h.w(0x4deb0c,0);h.w(0x4deb10,0);h.w(0x4db350,-2424)
for sound in [19,21]:h.w(0x4bd9d0+sound*4,0)
cases=[]
positions=[[-124518,0,65536],[124518,0,65536],[0,-124518,65536],[0,124518,65536],[-98304,117964,-16384],[98304,-117964,-16384],[-98304,117964,-65536],[98304,-117964,-65536],[0,0,-131072],[0,0,0]]
for angle,position,direction in itertools.product([0,0x180000,0x380000],positions,[[46340,46340,0],[-46340,-46340,0]]):
 for species in [0,2]:
  floor=-16384 if position[2]==-16384 else -65536 if position[2]==-65536 else 0
  actor={'species':species,'diameter':0x15999 if species==2 else 0xcf5c,'direction':direction,'speed':18000,'position':position,'floor':floor,'temporary':[983,-511,0],'pending':[100,200,300]}
  h.actor(0x202000,actor);h.w(0x20200c,0x20000000)
  for n,v in enumerate(actor['pending']):h.w(0x202190+4*n,v)
  # A valid one-node render list allows the native falling branch to reprioritize.
  h.w(0x202058,100);h.w(0x479f48,0x202050);h.w(0x479f4c,0x202050)
  h.w(0x208148,angle);h.w(0x208010,-1);h.w(0x44b5a0,181)
  h.call(0x421240,[0x202000,9+(position[0]>>16),9+(position[1]>>16)])
  result=h.state(0x202000);result.update(position=[h.r(0x20280c+4*n) for n in range(3)],angle=h.r(0x208148),doorState=h.r(0x208010),falling=h.r(0x20201c)==0x4169b0)
  # Callback is a thunk; record the target by consulting its five-byte JMP.
  callback=h.r(0x20201c)
  if callback:
   op=h.u.mem_read(callback,5)
   if op[0]==0xe9:result['falling']=callback+5+int.from_bytes(op[1:],'little',signed=True)==0x4169b0
  h.call(0x4155b0,[0x202000]);result['integratedPosition']=[h.r(0x20280c+4*n) for n in range(3)];result['integratedVelocity']=[h.r(0x202184+4*n) for n in range(3)]
  cases.append({'actor':actor,'angle':angle,'tilt':0,'tick':181,'doorState':-1,'neighborFloor':0,'result':result})
# Original held door-control callback. Include release gaps and prolonged holds.
controls=[]
for initial in [0,1,90]:
 h.actor(0x202000,{'direction':[0,0,0],'speed':0});h.w(0x202010,initial);h.w(0x202028,0x208000);h.w(0x208148,0)
 frames=[]
 for n in range(200):
  held=n<95 or n>=110;h.w(0x202824,1 if held else 0);h.call(0x404420,[0x202000]);frames.append({'held':held,'counter':h.r(0x202010),'angle':h.r(0x208148)})
 controls.append({'initial':initial,'frames':frames})
tilts=[]
h.actor(0x20a000,{'direction':[0,0,0],'speed':0});h.w(0x4f70b0,0x20a000)
for angle,direction in itertools.product([0,0x9f000,-0x9f000,0xa0000,-0xa0000],[-1,1]):
 h.actor(0x202000,{'direction':[0,0,0],'speed':0});h.w(0x202824,0x400 if direction>0 else 0x800);h.w(0x4deb0c,angle);h.w(0x20a010,0)
 h.call(0x4043e0,[0x202000]);increment=h.r(0x20a010);h.w(0x21f004,0x20a000);h.u.reg_write(UC_X86_REG_ESP,0x21f000);h.u.emu_start(0x420f50,0x420f89,count=200000)
 tilts.append({'angle':angle,'direction':direction,'increment':increment,'result':h.r(0x4deb0c)})
bumpers=[]
for sound in [11,12]:h.w(0x4bd9d0+sound*4,0)
for heading,z in itertools.product([0,0x200000,0x600000,0xe00000],[0,65536+1000,2*65536]):
 for species in [0,2]:
  actor={'species':species,'diameter':0x15999 if species==2 else 0xcf5c,'direction':[65536,0,0],'heading':heading,'speed':18000,'position':[32768,4*65536,z],'floor':0,'pending':[100,200,300]}
  bumper={'species':0x1001,'diameter':2*65536,'direction':[0,0,0],'speed':0,'position':[0,4*65536,0]}
  h.actor(0x202000,actor);h.actor(0x204000,bumper);h.w(0x2024c8,heading);h.w(0x204038,-13107)
  for n,v in enumerate(actor['pending']):h.w(0x202190+4*n,v)
  hit=h.call(0x439d30,[0x204000,0x202000]);state=h.state(0x202000);state.update(position=[h.r(0x20280c+4*n) for n in range(3)],floor=h.r(0x2021ac))
  bumpers.append({'actor':actor,'bumper':{'x':0,'y':4*65536,'diameter':2*65536,'force':-13107},'result':state,'hit':bool(hit),'bumperFlags':h.r(0x204010)})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'surfaces':cases,'doorControls':controls,'tilts':tilts,'bumpers':bumpers,'scope':'Original 0x421240 full surface branches and 0x404420 held controller, with flat native surrounding height callbacks and null sound handles. Also includes original tilt selector/terrain prefix and complete bumper callbacks. No Windows game startup.'}
(root/'analysis/native_arena_edges.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-arena-edges.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print(len(cases),'surface cases;',sum(len(c['frames']) for c in controls),'controller updates;',sum(c['result']['falling'] for c in cases),'forced falls;',len(tilts),'tilt cases;',len(bumpers),'bumper callbacks')
