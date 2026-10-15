#!/usr/bin/env python3
"""Decode external winner animations with original0x41e3e0 and verify0x41a600.

Memory-only x86 execution; no Windows startup, substituted RLE decoder or source
image edits. PNG row order follows the native display blitter, not Pillow's
whole-BMP orientation. Palette RGB values come from each original BMP.
"""
from pathlib import Path
import hashlib,json,struct
from PIL import Image,ImageDraw
from native_harness import NativeHarness
from unicorn.x86_const import UC_X86_REG_EDX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.u.mem_map(0x300000,0x100000);out=root/'assets/victory';out.mkdir(parents=True,exist_ok=True);report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'animations':[]};gallery=Image.new('RGB',(112*6,150*4),(24,27,28));draw=ImageDraw.Draw(gallery)
for row,(species,name) in enumerate([(0,'wigglyVictory.bmp'),(2,'shreckVictory.bmp'),(5,'burpVictory.bmp'),(8,'bessieVictory.bmp')]):
 path=root/'original/Mmarbles/App/marbles'/name;b=path.read_bytes();offset=struct.unpack_from('<I',b,10)[0];width,height=struct.unpack_from('<ii',b,18);assert width==112 and height%112==0;count=height//112;palette=b[54:1078];rgb=[tuple(palette[i*4+j] for j in [2,1,0]) for i in range(256)];stream=b[offset:];h.u.mem_write(0x300000,stream);h.u.mem_write(0x200000,b'\0'*(112*112));cursor=0x300000;folder=out/str(species);folder.mkdir(exist_ok=True);sheet=Image.new('RGBA',(112*8,112*((count+7)//8)));frames=[];maximum=0
 for n in range(count):
  start=cursor;cursor=h.call(0x41e3e0,[cursor,0x200000,112,112]);end=cursor or h.u.reg_read(UC_X86_REG_EDX);assert end>start and (cursor or n==count-1),(name,n,count,hex(start),cursor);pixels=bytes(h.u.mem_read(0x200000,112*112));(folder/f'frame_{n:03}.bin').write_bytes(pixels);maximum=max(maximum,max(pixels));im=Image.new('RGBA',(112,112));im.putdata([(*rgb[v],255 if v else 0) for v in pixels]);im.save(folder/f'frame_{n:03}.png');sheet.paste(im,((n%8)*112,(n//8)*112));frames.append({'index':n,'stream_start':start-0x300000,'stream_end':end-0x300000,'returned_null':cursor==0,'indexed_sha256':hashlib.sha256(pixels).hexdigest(),'png_sha256':hashlib.sha256((folder/f'frame_{n:03}.png').read_bytes()).hexdigest()})
  # Actual display helper places memory row0 at displayY79 for y=80.
  if n==0:
   poly=0x205000;h.u.mem_write(poly,b'\0'*128)
   for a,v in [(12,104*65536),(16,80*65536),(20,0x200000),(24,112),(28,112),(36,112),(112,128)]:h.w(poly+a,v)
   h.u.mem_write(0x4606f0,b'\0'*76800);h.call(0x41a600,[poly]);buffer=bytes(h.u.mem_read(0x4606f0,76800));expected=bytearray(76800)
   for y in range(112):
    for x in range(112):
     v=pixels[y*112+x]
     if v:expected[(239-(79+y))*320+104+x]=(v+128)&255
   assert buffer==expected,'native display orientation/offset differs'
 sheet.save(folder/'sheet.png');terminator=h.call(0x41e3e0,[cursor,0x200000,112,112]) if cursor else 0;assert terminator==0;draw.text((4,row*150+4),f'{name}: {count} frames,112x112',fill=(230,230,220))
 for col,n in enumerate([0,count//5,count*2//5,count*3//5,count*4//5,count-1]):
  im=Image.open(folder/f'frame_{n:03}.png');gallery.paste(im,(col*112,row*150+26),im);draw.text((col*112+4,row*150+138),str(n),fill=(175,190,180))
 report['animations'].append({'species':species,'source':str(path.relative_to(root)),'source_sha256':hashlib.sha256(b).hexdigest(),'width':112,'height':112,'bmp_height':height,'source_palette_rgb':rgb,'frame_count':count,'stream_size':len(stream),'last_frame_end':end-0x300000,'maximum_index':maximum,'palette_zero_transparent':True,'display_test':{'function':'0x41a600','x':104,'y':80,'display_top':79,'palette_offset':128,'full_buffer_match':True},'sheet':str((folder/'sheet.png').relative_to(root)),'frames':frames})
(root/'analysis/native_winner_animation.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-winner-animation.json').write_text(json.dumps(report,separators=(',',':'))+'\n');gallery.save(root/'outputs/WINNER_ANIMATION_GALLERY.png');print([{k:r[k] for k in ['species','frame_count','maximum_index','last_frame_end']} for r in report['animations']])
