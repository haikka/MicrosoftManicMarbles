#!/usr/bin/env python3
"""Unhooked0x41a790 flag100 rasters: native palettes, mask, scale, clipping and flips.

Synthetic64x64 patterned nonzero/zero mask and patterned indexed framebuffer.
Baseline51 rasters also match independent integer masked-remap expectations;
additional96 native outputs supply clipping/scaling regression hashes.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';palettes=json.loads((root/'analysis/native_shade_palettes.json').read_text());h=NativeHarness(exe);poly=0x200000;texture=0x201000;buffer=0x4606f0;mask=bytes(0 if (x*3+y*5)%7==0 else 1+(x+y)%254 for y in range(64) for x in range(64));background=bytes((i*37+29)%256 for i in range(76800));h.u.mem_write(texture,mask);cases=[];primary_cases=[]
configs=[{'brightness':b,'left':80,'bottom':40,'width':63,'height':63,'scale':[256,256],'flags':0x104,'baseline':True} for b in range(64,31,-2)]
for n in range(32):configs.append({'brightness':62-2*(n%16),'left':[80,-12,290,340][n%4],'bottom':[40,-12,220,250][n//4%4],'width':[63,20,70,8][n//8%4],'height':[63,28,16,45][n%4],'scale':[[256,256],[310,202],[224,288],[288,224]][n%4],'flags':0x144|(2 if n>=16 else 0),'baseline':False})
for c in palettes['cases']:
 h.u.mem_write(0x4c31c0,bytes(c['table']))
 for config in configs:
  brightness=config['brightness'];left=config['left'];bottom=config['bottom'];width=config['width'];height=config['height'];scale=config['scale'];flags=config['flags']
  h.u.mem_write(poly,b'\0'*128);h.w(poly,scale[0]);h.w(poly+4,scale[1]);h.w(poly+8,texture);h.call(0x419d60,[poly,63*65536,63*65536]);h.w(poly+0x5c,6);h.w(poly+0x64,flags);h.w(poly+0x68,brightness)
  quad=[[left,bottom+height],[left+width,bottom+height],[left+width,bottom],[left,bottom]]
  for i,point in enumerate(quad):
   for j,value in enumerate(point):h.w(poly+0x2c+i*8+j*4,value)
  h.u.mem_write(buffer,background);h.call(0x41a790,[poly]);actual=bytes(h.u.mem_read(buffer,76800))
  if config['baseline']:
   expected=bytearray(background)
   for dy in range(63):
    for dx in range(63):
     if mask[(63-dy)*64+dx]:
      index=(40+dy)*320+80+dx;expected[index]=c['table'][brightness*256+background[index]]
   assert actual==expected
  h.w(poly+0x64,flags&~0x100);h.u.mem_write(buffer,background);h.call(0x41a790,[poly]);primary=bytes(h.u.mem_read(buffer,76800));primary_cases.append({'arena':c['arena'],'geometry':{'quad':quad,'scale':scale,'scaled':bool(flags&64),'flags':flags&~0x100,'uvMax':63*65536,'offset':0,'stride':64},'outputSha256':hashlib.sha256(primary).hexdigest()})
  cases.append({'arena':c['arena'],'brightness':brightness,'geometry':{'quad':quad,'scale':scale,'scaled':bool(flags&64),'flags':flags,'uvMax':63*65536,'offset':0,'stride':64},'changedPixels':sum(a!=b for a,b in zip(actual,background)),'outputSha256':hashlib.sha256(actual).hexdigest()})
report={'primaryCases':primary_cases,'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'maskSha256':hashlib.sha256(mask).hexdigest(),'backgroundSha256':hashlib.sha256(background).hexdigest(),'cases':cases}
for name in ['analysis/native_afterimage_raster.json','tests/fixtures/native-afterimage-raster.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'rasters':len(cases),'pixelComparisons':len(cases)*76800})
