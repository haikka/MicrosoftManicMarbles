#!/usr/bin/env python3
"""Original framebuffer clear0x41dad0 and textured quad near-depth test0x41a2a0.

No hooks. Uses in-frame XY vertices, varying their depth around one world unit.
The parallax string observation is static evidence, not proof of all file loads.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.u.mem_write(0x4606f0,b'\xaa'*76800);h.call(0x41dad0);pixels=bytes(h.u.mem_read(0x4606f0,76800));assert pixels==b'\0'*76800;cases=[]
for depths in [[65536]*4,[65535,65536,65536,65536],[65536,0,65536,65536],[65536,65536,-1,65536],[65536,65536,65536,65535],[100000]*4]:
 quad=[]
 for i,(x,y) in enumerate([(20,20),(40,20),(40,40),(20,40)]):
  p=[x*65536,y*65536,depths[i],65536];quad.append(p)
  for j,v in enumerate(p):h.w(0x200000+i*16+j*4,v)
 h.w(0x200164,0);h.call(0x41a2a0,[0x200100,0x200000]);cases.append({'quad':quad,'visible':h.r(0x200164)>=0})
palettes=[]
for arena in [1,5,8]:
 p=next(p for p in (root/f'original/Mmarbles/App/levels/level{arena:02}').glob('*.pal') if p.stem.lower()==f'level{arena:02}_293');b=p.read_bytes();palettes.append({'arena':arena,'sha256':hashlib.sha256(b).hexdigest(),'entry0':list(b[:3])})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'framebuffer_sha256':hashlib.sha256(pixels).hexdigest(),'framebuffer_bytes':len(pixels),'palette_entry0':palettes,'parallax_literal_present':b'parallax' in exe.read_bytes().lower(),'cases':cases};(root/'analysis/native_render_clear_depth.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-render-clear-depth.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'clearBytes':len(pixels),'depthCases':len(cases),'parallaxLiteral':report['parallax_literal_present']})
