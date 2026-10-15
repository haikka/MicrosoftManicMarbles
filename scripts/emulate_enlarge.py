#!/usr/bin/env python3
"""Actual0x419830 enlargement branch: no hooks, complete collision diameter."""
from pathlib import Path
import json,hashlib,itertools
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);cases=[]
for diameter,counter,active in itertools.product([0xcf5c,0xe666,0xe667,0x10000,0x15998,0x15999],[0,59,60,61,90],[False,True]):
 h.actor(0x202000,{'species':2,'flags':0x800,'active':0x800 if active else 0,'diameter':diameter,'direction':[65536,0,0],'speed':0});h.w(0x202804,0x209000);h.w(0x209010,diameter);h.w(0x20258c,90);h.w(0x202590,30);h.w(0x202594,counter);h.call(0x419830,[0x202000]);cases.append({'diameter':diameter,'counter':counter,'reset':90,'window':30,'active':active,'result':{'diameter':h.r(0x202028),'active':bool(h.r(0x202010)&0x800),'meshDiameter':h.r(0x209010)}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_enlarge.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-enlarge.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'enlargeCases':len(cases)})
