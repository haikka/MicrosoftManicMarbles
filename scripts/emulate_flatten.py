#!/usr/bin/env python3
"""Actual Wiggly sprite callback0x4181e0, no hooks or renderer API."""
from pathlib import Path
import hashlib,json,itertools
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);cases=[];Q=65536
for phase,closing,active in itertools.product([0,48*Q,49*Q,49*Q+32768,50*Q,53*Q,54*Q],[False,True],[False,True]):
 actor={'species':0,'diameter':0xcf5c,'direction':[12345,-23456,0],'speed':1234};h.actor(0x202000,actor);h.w(0x202804,0x20a000);h.w(0x20a010,0xe666);h.w(0x20200c,0x20000000);h.w(0x202010,(0x800 if active else 0)|(0x20 if closing else 0));h.w(0x2020e0,0x44d428);h.w(0x2020cc,phase);h.w(0x2020d8,0x40112a);h.call(0x4181e0,[0x202050,0x202000])
 cases.append({'phase':phase,'closing':closing,'active':active,'actor':actor,'result':{'phase':h.r(0x2020cc),'solid':bool(h.r(0x20200c)&0x20000000),'active':bool(h.r(0x202010)&0x800),'closing':bool(h.r(0x202010)&0x20),'direction':[h.r(0x20219c+i*4) for i in range(3)],'speed':h.r(0x2021a8),'meshDiameter':h.r(0x20a010),'diameter':h.r(0x202028),'spriteOffset':h.r(0x202064),'hiddenAuxiliary':bool(h.r(0x2024b8)&0x80000000)}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_flatten.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-flatten.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'flattenCallbackCases':len(cases)})
