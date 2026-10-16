#!/usr/bin/env python3
"""Original416640 winner rise followed by unhooked41a790 on real character indices.

Fixed native camera pose. Only render-list helpers, auxiliary sprites and new
celebration particles are bypassed. Actual winner control, primary projection,
rolling source selection and raster execute. First eight rise updates only.
"""
from pathlib import Path
import json,hashlib,zlib,base64
from PIL import Image
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.u.mem_map(0x9000000,0x40000);actor=0x202000;camera=0x20b000;raw=0x209000;projected=0x20a000;bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text());stats=json.loads((root/'analysis/character_tables.json').read_text());projection=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());shades=json.loads((root/'analysis/native_shade_palettes.json').read_text());cases=[]
skip={0x423b00:8,0x4239a0:8,0x430b30:4,0x41a2a0:8}
def hook(u,a,size,data):
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x42ab30:
  if h.r(sp+4)==actor+0x50:return
  pop=8
 else:pop=skip[a]
 u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,0)
for entry in [*skip,0x42ab30]:h.u.hook_add(UC_HOOK_CODE,hook,begin=entry,end=entry)
h.w(0x4e0b3c,camera);h.w(camera+40,projection['focal']);h.call(0x420c30)
for arena in [1,5,8]:
 palette=next(c['palette'] for c in shades['cases'] if c['arena']==arena)
 for species,name in [(0,'wiggly.bmp'),(2,'shreck.bmp'),(5,'burp.bmp'),(8,'bessie.bmp')]:
  key=f'{arena}/{name}';entry=bank['bitmaps'][key];pixels=zlib.decompress(base64.b64decode(entry['indicesZlibBase64']));h.u.mem_write(0x9000000,pixels)
  for initial_flags in [4,0xc4]:
   for j,v in enumerate(projection['cases'][1]['matrix']):h.w(camera+56+j*4,v)
   h.actor(actor,{'species':species,'flags':stats[species]['stats_raw'][0],'direction':[0,0,0],'speed':0,'position':[2*65536,-3*65536,0]});h.w(actor+0xe0,0x44d428);h.w(actor+0xe4,0x9000000);h.w(actor+0xc0,initial_flags);h.w(actor+0xb8,9);h.w(actor+0x800,10);h.w(actor+0x804,raw);h.w(actor+0x808,projected);h.u.mem_write(raw,b'\0'*160)
   for j in range(10):h.w(raw+j*16+12,65536)
   h.w(raw+16,0xe666 if initial_flags==4 else 0x11999);h.call(0x419d60,[actor+0x5c,55*65536,55*65536])
   for j,v in enumerate(stats[species]['stats_raw']):h.w(actor+0x544+j*4,v)
   for tick in range(8):
    h.w(0x44b5a0,tick);h.call(0x416640,[actor]);offset=h.r(actor+0x64)-0x9000000;frame=next(k for k in range(12) if h.r(0x44d428+k*4)==offset)
    if tick not in [0,1,7]:continue
    h.u.mem_write(0x4606f0,b'\0'*76800);h.call(0x41a790,[actor+0x5c]);screen=bytes(h.u.mem_read(0x4606f0,76800));image=Image.frombytes('P',(320,240),screen);image.putpalette([v for color in palette for v in color]);rgba=image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGBA').tobytes();cases.append({'arena':arena,'species':species,'sourceBitmap':key,'initialSpriteFlags':initial_flags,'tick':tick,'frame':frame,'sourceOffset':offset,'spriteFlags':h.r(actor+0xc0)&0xffffffff,'quad':[[h.r(actor+0x88+j*8),h.r(actor+0x8c+j*8)] for j in range(4)],'rgbaSha256':hashlib.sha256(rgba).hexdigest(),'nativeIndexedSha256':hashlib.sha256(screen).hexdigest()})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for path in ['analysis/native_winner_primary_raster.json','tests/fixtures/native-winner-primary-raster.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'nativeRiseUpdates':3*4*2*8,'nativePrimaryRasters':len(cases)})
