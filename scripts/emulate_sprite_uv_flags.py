#!/usr/bin/env python3
"""Original41a790 UV traversal for both Y directions, X flip, scaling and three modes."""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();poly=0x200000;texture=0x201000;buffer=0x4606f0;source=bytes(0 if (x*3+y*5)%7==0 else 1+(x+y)%254 for y in range(64) for x in range(64));background=bytes((i*37+29)%256 for i in range(76800));shade=json.loads((root/'analysis/native_shade_palettes.json').read_text())['cases'][0];h.u.mem_write(0x4c31c0,bytes(shade['table']));h.u.mem_write(texture,source);cases=[]
for flip in [0,2,4,6]:
 for scale in [[256,256],[310,202],[224,288]]:
  for mode in ['copy','mask','warp']:
   for tick in [0,7]:
    flags=flip|({'copy':0,'mask':0x100,'warp':0x80}[mode])|(0x40 if scale!=[256,256] else 0);quad=[[80,103],[143,103],[143,40],[80,40]];h.u.mem_write(poly,b'\0'*128);h.w(poly,scale[0]);h.w(poly+4,scale[1]);h.w(poly+8,texture);h.call(0x419d60,[poly,63*65536,63*65536]);h.w(poly+0x5c,6);h.w(poly+0x64,flags);h.w(poly+0x68,56);h.w(0x44b5a0,tick)
    for j,point in enumerate(quad):
     for k,v in enumerate(point):h.w(poly+0x2c+j*8+k*4,v)
    h.u.mem_write(buffer,background);h.call(0x41a790,[poly]);actual=bytes(h.u.mem_read(buffer,76800));cases.append({'mode':mode,'tick':tick,'brightness':56,'geometry':{'quad':quad,'scale':scale,'scaled':bool(flags&64),'flags':flags,'uvMax':63*65536,'offset':0,'stride':64},'outputSha256':hashlib.sha256(actual).hexdigest()})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'arena':shade['arena'],'cases':cases}
for name in ['analysis/native_sprite_uv_flags.json','tests/fixtures/native-sprite-uv-flags.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'rasters':len(cases),'framebufferBytes':len(cases)*76800})
