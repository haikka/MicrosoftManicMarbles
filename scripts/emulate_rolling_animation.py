#!/usr/bin/env python3
"""Actual heading/rolling selector0x415290 and primary step0x42abe0.

No hooks. Supplies direction, scalar, input-history drift, phase and jump-start bit.
"""
from pathlib import Path
import json,hashlib,random,struct
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();rng=random.Random(3200);cases=[]
for n in range(640):
 angle=rng.randrange(0x1000000);direction=[h.call(0x40b020,[angle]),h.call(0x40b000,[angle]),0];speed=rng.randrange(0x7334);mask=(n%16)<<8;lastMask=mask if n%3 else 0;drift=[rng.randrange(-50000,50001),rng.randrange(-50000,50001)];phase=rng.randrange(12*65536);jumpStarted=bool(n%2)
 if n<16:direction=[0,0,0];speed=0
 inputScale=0x28f if n%3==0 else 0x20;h.call(0x4151a0,[inputScale,65536]);actor=0x202000;h.actor(actor,{'direction':direction,'speed':speed,'active':0x100 if jumpStarted else 0});h.w(actor+0x440,0x20c000);h.w(0x20c024,mask);h.w(actor+0x4e0,lastMask);h.w(actor+0x4d8,drift[0]);h.w(actor+0x4dc,drift[1]);h.w(actor+0xcc,phase);h.w(actor+0xe0,0x44d428)
 base=h.call(0x415290,[actor,actor+0x50]);h.w(actor+0x444,base);h.call(0x42abe0,[actor+0x50,actor])
 cases.append({'direction':direction,'speed':speed,'inputScale':inputScale,'mask':mask,'lastMask':lastMask,'drift':drift,'phase':phase,'jumpStarted':jumpStarted,'result':{'base':base,'step':h.r(actor+0xc8),'phase':h.r(actor+0xcc),'drift':[h.r(actor+0x4d8),h.r(actor+0x4dc)],'lastMask':h.r(actor+0x4e0),'heading':h.r(actor+0x4c8)}})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'inputX':list(struct.unpack('<12i',h.u.mem_read(0x460250,48))),'inputY':list(struct.unpack('<12i',h.u.mem_read(0x460280,48))),'cases':cases};(root/'analysis/native_rolling_animation.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-rolling-animation.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({k:report[k] for k in ['inputX','inputY']})
