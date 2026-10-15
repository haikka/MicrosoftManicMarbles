#!/usr/bin/env python3
"""Unhooked0x41a790 solid indexed sprite raster samples for scale/anchor evidence.

Synthetic64x64 nontransparent texture and integer player-style rectangles.
This does not validate palette conversion or source atlas extraction.
"""
from pathlib import Path
import json,hashlib,random
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);poly=0x200000;texture=0x201000;buffer=0x4606f0;h.u.mem_write(texture,b'\1'*4096);rng=random.Random(4300);cases=[]
for n in range(64):
 left=rng.randrange(40,180);bottom=rng.randrange(40,130);width=rng.randrange(8,42);height=rng.randrange(8,42);scale=[(256,256),(310,202),(224,288),(288,224),(260,252),(230,282),(310,202),(256,256)][n%8];scaled=n%8!=7;quad=[[left,bottom+height],[left+width,bottom+height],[left+width,bottom],[left,bottom]]
 h.u.mem_write(poly,b'\0'*128);h.w(poly,scale[0]);h.w(poly+4,scale[1]);h.w(poly+8,texture);h.call(0x419d60,[poly,55*65536,55*65536]);h.w(poly+0x5c,6);h.w(poly+0x64,4|(64 if scaled else 0))
 for i,p in enumerate(quad):
  for j,v in enumerate(p):h.w(poly+0x2c+i*8+j*4,v)
 h.u.mem_write(buffer,b'\0'*76800);h.call(0x41a790,[poly]);pixels=bytes(h.u.mem_read(buffer,76800));occupied=[(i%320,239-i//320) for i,v in enumerate(pixels) if v];xs=[p[0] for p in occupied];ys=[p[1] for p in occupied];bounds=[min(xs),min(ys),max(xs)-min(xs)+1,max(ys)-min(ys)+1]
 cases.append({'quad':quad,'scale':scale,'scaled':scaled,'displayBounds':bounds,'pixelCount':len(occupied),'pixelSha256':hashlib.sha256(pixels).hexdigest()})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_sprite_raster_scale.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-sprite-raster-scale.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'rasters':len(cases),'example':cases[1]})
