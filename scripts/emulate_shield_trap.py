#!/usr/bin/env python3
"""Execute original contact dispatcher/list, reflection and trap-floor routines."""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);trig=h.trig();sine=trig['sine']
contacts=[]
for shield in [0,1,2,3]:
 for angle in [0,0x200000,0x400000,0x600000,0x800000,0xc00000]:
  for z in [0,10000,-10000]:
   actors=[]
   for n,address in enumerate([0x202000,0x204000]):
    active=bool(shield&(1<<n));actor={'species':5 if active else 0,'flags':0x35 if active else 0x2000d,'active':0x800 if active else 0,'direction':[50000,-30000,z],'speed':16000+n*3000,'heading':0xe00000,'velocity':[12000,-7000,1234],'pending':[100,-200,300]};actors.append(actor);h.actor(address,actor)
    h.w(address+0x4c8,actor['heading'])
    for i,v in enumerate(actor['velocity']):h.w(address+0x184+4*i,v)
    for i,v in enumerate(actor['pending']):h.w(address+0x190+4*i,v)
   result=h.call(0x4227d0,[0x202000,0x204000,angle]);contacts.append({'actors':actors,'angle':angle,'return':result,'results':[h.state(0x202000),h.state(0x204000)]})
# Run actual list insertion/reprioritization and then each actual pair walker.
h.u.mem_write(0x210000,b'\0'*32);nodes=[0x202000+n*0x1000 for n in range(4)]
for address in nodes:
 h.u.mem_write(address,b'\0'*0x100);h.w(address+8,0x1000);h.call(0x4235f0,[address,0x210000]);h.call(0x423690,[address,0x100,0x210000]);h.w(address+12,0x20000000);h.w(address+0x4c,0x100100)
h.u.mem_write(0x100100,b'\xc2\x08\x00');pairs=[]
def trace(uc,address,size,user):
 if address==0x100100:
  sp=uc.reg_read(UC_X86_REG_ESP);pairs.append([nodes.index(h.r(sp+4)),nodes.index(h.r(sp+8))])
hook=h.u.hook_add(UC_HOOK_CODE,trace)
order=[];address=h.r(0x210000)
while address:
 order.append(nodes.index(address));h.call(0x421d10,[address]);address=h.r(address)
h.u.hook_del(hook)
# Real planar floor callback for surrounding cells; real door callback in middle.
for cell in range(18*18):h.w(0x4db358+cell*44,0x428710);h.w(0x4db37c+cell*44,0x208000)
h.w(0x4e146c,1);floors=[]
for tilt in [-0x80000,0,0x80000]:
 sn=sine[(tilt&0xffc000)>>14];cs=sine[((tilt>>14)+256)&1023];tangent=int(sn*65536/cs);h.w(0x4deb0c,tilt);h.w(0x4deb10,tangent)
 for angle in [0,0x80000,0x1c0000,0x30000+0x380000]:
  h.w(0x208148,angle)
  for x in [-131072,-98304,-65536,-1,0,65536,98304,131071]:floors.append({'tilt':tilt,'angle':angle,'x':x,'height':h.call(0x421060,[x,0])})
surfaces=[]
for tick in [179,181]:
 for angle in [0,0x80000,0x180000]:
  for x in [-98304,-32768,32768,98304]:
   for species in [0,2]:
    actor={'species':species,'diameter':0x15999 if species==2 else 0xcf5c,'direction':[65536,0,0],'speed':10000,'position':[x,0,0],'floor':0,'temporary':[983,0,0]}
    h.actor(0x202000,actor);h.w(0x208148,angle);h.w(0x208010,1);h.w(0x4deb0c,0);h.w(0x4deb10,0);h.w(0x44b5a0,tick);h.w(0x4db350,-2424)
    h.call(0x421240,[0x202000,9+(x>>16),9]);surfaces.append({'actor':actor,'tick':tick,'angle':angle,'newAngle':h.r(0x208148),'result':h.state(0x202000)})
pairsFull=[]
h.w(0x4bd9d0+15*4,0)
for shield in [0,1,2,3]:
 for heading in [0,0x200000,0x600000,0xa00000]:
  actors=[]
  for n,address in enumerate([0x202000,0x204000]):
   active=bool(shield&(1<<n));actor={'species':5 if active else 2,'flags':0x35 if active else 0xa05,'active':0x800 if active else 0,'direction':[sine[((heading>>14)+256)&1023],sine[(heading>>14)&1023],0],'speed':16000+n*3000,'heading':heading,'velocity':[0,0,0],'pending':[100,-200,300],'position':[32768 if n==0 else 0,5*65536,0]};actors.append(actor);h.actor(address,actor);h.w(address+0x4c8,heading)
   for i,v in enumerate(actor['pending']):h.w(address+0x190+4*i,v)
  h.call(0x415dc0,[0x202000,0x204000]);pairsFull.append({'actors':actors,'results':[dict(h.state(address),position=[h.r(address+0x800+0xc+4*i) for i in range(3)]) for address in [0x202000,0x204000]]})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'contacts':contacts,'list':{'order':order,'callbackPairs':pairs},'floors':floors,'surfaces':surfaces,'fullPairs':pairsFull,'scope':'Actual isolated native contact/reflection, list ordering and trap height routines. No Windows startup. No patched gameplay instructions.'}
(root/'analysis/native_shield_trap.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-shield-trap.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print(len(contacts),'contacts;',len(floors),'trap heights;',len(surfaces),'surface callbacks;',order,pairs)
