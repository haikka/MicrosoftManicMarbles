#!/usr/bin/env python3
"""Execute unhooked0x41a790 flag100 destination-remap raster at all ghost brightnesses.

Synthetic64x64 patterned nonzero/zero mask and patterned indexed framebuffer;
actual arena293 remaps from the complete native builder. No Windows or clipping.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';palettes=json.loads((root/'analysis/native_shade_palettes.json').read_text());h=NativeHarness(exe);poly=0x200000;texture=0x201000;buffer=0x4606f0;mask=bytes(0 if (x*3+y*5)%7==0 else 1+(x+y)%254 for y in range(64) for x in range(64));background=bytes((i*37+29)%256 for i in range(76800));h.u.mem_write(texture,mask);cases=[]
for c in palettes['cases']:
 h.u.mem_write(0x4c31c0,bytes(c['table']))
 for brightness in range(64,31,-2):
  h.u.mem_write(poly,b'\0'*128);h.w(poly,256);h.w(poly+4,256);h.w(poly+8,texture);h.call(0x419d60,[poly,63*65536,63*65536]);h.w(poly+0x5c,6);h.w(poly+0x64,0x104);h.w(poly+0x68,brightness)
  quad=[[80,103],[143,103],[143,40],[80,40]]
  for i,point in enumerate(quad):
   for j,value in enumerate(point):h.w(poly+0x2c+i*8+j*4,value)
  h.u.mem_write(buffer,background);h.call(0x41a790,[poly]);actual=bytes(h.u.mem_read(buffer,76800));expected=bytearray(background)
  for dy in range(63):
   for dx in range(63):
    if mask[(63-dy)*64+dx]:
     index=(40+dy)*320+80+dx;expected[index]=c['table'][brightness*256+background[index]]
  assert actual==expected,{'arena':c['arena'],'brightness':brightness,'firstDifferences':[(i,a,e) for i,(a,e) in enumerate(zip(actual,expected)) if a!=e][:10]}
  cases.append({'arena':c['arena'],'brightness':brightness,'quad':quad,'changedPixels':sum(a!=b for a,b in zip(actual,background)),'outputSha256':hashlib.sha256(actual).hexdigest()})
report={'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'maskSha256':hashlib.sha256(mask).hexdigest(),'backgroundSha256':hashlib.sha256(background).hexdigest(),'cases':cases};(root/'analysis/native_afterimage_raster.json').write_text(json.dumps(report,indent=2)+'\n');print({'rasters':len(cases),'pixelComparisons':len(cases)*76800})
