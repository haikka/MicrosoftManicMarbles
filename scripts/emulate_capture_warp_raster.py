#!/usr/bin/env python3
"""Unhooked original0x41a790 flag0x80 wavy sprite rasters, with actual trig LUTs.

Patterned64x64 indexed texture and patterned320x240 destination. Includes native
scale/clipping/flip behavior. No gameplay or Windows startup is substituted.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();poly=0x200000;texture=0x201000;buffer=0x4606f0
source=bytes(0 if (x*3+y*5)%7==0 else 1+(x+y)%254 for y in range(64) for x in range(64));background=bytes((i*37+29)%256 for i in range(76800));h.u.mem_write(texture,source);cases=[]
for tick in [0,1,7,53,239,1024]:
 for left,bottom,width,height in [(80,40,63,63),(-12,40,63,63),(290,40,63,63),(80,-12,63,63),(80,220,63,63),(340,40,20,28),(80,250,20,28),(0,0,20,28)]:
  for scale,flip in [([256,256],False),([310,202],True)]:
   flags=0x84|(0x40 if scale!=[256,256] else 0)|(2 if flip else 0);h.u.mem_write(poly,b'\0'*128);h.w(poly,scale[0]);h.w(poly+4,scale[1]);h.w(poly+8,texture);h.call(0x419d60,[poly,63*65536,63*65536]);h.w(poly+0x5c,6);h.w(poly+0x64,flags);h.w(0x44b5a0,tick);quad=[[left,bottom+height],[left+width,bottom+height],[left+width,bottom],[left,bottom]]
   for i,point in enumerate(quad):
    for j,value in enumerate(point):h.w(poly+0x2c+i*8+j*4,value)
   h.u.mem_write(buffer,background);h.call(0x41a790,[poly]);actual=bytes(h.u.mem_read(buffer,76800));cases.append({'tick':tick,'geometry':{'quad':quad,'scale':scale,'scaled':bool(flags&64),'flags':flags,'uvMax':63*65536,'offset':0,'stride':64},'changedPixels':sum(a!=b for a,b in zip(actual,background)),'outputSha256':hashlib.sha256(actual).hexdigest()})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'sourceSha256':hashlib.sha256(source).hexdigest(),'backgroundSha256':hashlib.sha256(background).hexdigest(),'cases':cases}
for name in ['analysis/native_capture_warp_raster.json','tests/fixtures/native-capture-warp-raster.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'rasters':len(cases),'framebufferBytes':len(cases)*76800})
