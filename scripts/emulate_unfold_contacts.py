#!/usr/bin/env python3
"""Execute original0x421e40 early unfold/contact branches without hooks.

Actor/HUD memory supplied; sound slot15 absent. Pending XYZ and untouched motion
are observed for either/both actors unfolding, including negative-angle division.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.w(0x4bd9d0+15*4,0);cases=[]
for mode in ['a','b','both']:
 for n in range(64):
  angle=n*0x40000+12345;actors=[]
  for i,ptr in enumerate([0x202000,0x204000]):
   closing=mode=='both' or mode==['a','b'][i];actor={'species':0 if closing else 2,'flags':0x2000d if closing else 0xa05,'active':0x20 if closing else 0,'position':[32768*i,0,0],'direction':[65536,0,-1234],'speed':10000,'pending':[11+i,22+i,33+i]};h.actor(ptr,actor);h.w(ptr+0x4f4,ptr+0x900)
   for j,v in enumerate(actor['pending']):h.w(ptr+0x190+j*4,v)
   actors.append(actor)
  h.call(0x421e40,[0x202000,0x204000,32768,angle]);cases.append({'mode':mode,'angle':angle,'actors':actors,'pending':[[h.r(ptr+0x190+j*4) for j in range(3)] for ptr in [0x202000,0x204000]]})
report={'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for name in ['analysis/native_unfold_contacts.json','tests/fixtures/native-unfold-contacts.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'callbacks':len(cases)})
