#!/usr/bin/env python3
"""Recover normal rolling frames using executable source offsets, plus palette-293 previews.
No timing, physics, or gameplay implementation. Sprite transparency uses source black as
an analysis preview convention; runtime remaps through a shared RGB555 cache first.
"""
from pathlib import Path
import pefile,struct,json
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1];p=pefile.PE(str(root/'original/Mmarbles/App/marbles.mmb'))
offsets=struct.unpack('<48I',p.get_data(0x4d428,192));chars=json.loads((root/'analysis/character_tables.json').read_text());rows=[]
for c in chars:
 if not c['trial_playable']:continue
 matches=[f for f in (root/'original/Mmarbles/App/marbles').iterdir() if f.name.lower()==c['sprite'].lower()];im=Image.open(matches[0]);im.load()
 out=root/'assets/frames'/str(c['id']);out.mkdir(parents=True,exist_ok=True);sheet=Image.new('RGB',(12*64,4*80),'#363941');draw=ImageDraw.Draw(sheet)
 for k,off in enumerate(offsets):
  x=off%512;stored_y=off//512;y=im.height-stored_y-56
  assert x+56<=im.width and y>=0
  crop=im.crop((x,y,x+56,y+56));path=out/f'rolling_{k:02}.png';crop.convert('RGB').save(path)
  rows.append({'character_id':c['id'],'character':c['name'],'source':str(matches[0].relative_to(root)),'table_va':hex(0x44d428+k*4),'source_byte_offset':off,'top_origin_rect':[x,y,56,56],'frame_index':k,'path':str(path.relative_to(root)),'evidence':'0x415290 direction base + 0x42abe0 phase [0,12); 0x42a9a0 size 0x370000 endpoints'})
  xx=k%12*64;yy=k//12*80;sheet.paste(crop.convert('RGB'),(xx,yy));draw.text((xx,yy+58),str(k),fill='white')
 sheet.save(root/f'assets/contact_sheets/rolling_{c["id"]}.png')
(root/'analysis/frame_manifest.json').write_text(json.dumps(rows,indent=2))
# Reproduce shared RGB555 cache palette remapping in original load order for a sample
# four-character setup [Wiggly, Schreck, Bertha, Bessie]. Slot-order cache collisions may matter.
for level in [1,5,8]:
 folder=root/f'original/Mmarbles/App/levels/level{level:02}'
 palfile=next(f for f in folder.glob('*.pal') if f.stem.lower()==f'level{level:02}_293')
 b=palfile.read_bytes();target=[tuple(b[i:i+3]) for i in range(0,1024,4)] # on-disk RGB0; loader swaps to BGR0
 cache={0:0};order=[folder/f'playfield{level:02}.bmp']
 for c in chars:
  if c['trial_playable']:
   for name in [c['sprite'],c['icon']]:order.append(next(f for f in (root/'original/Mmarbles/App/marbles').iterdir() if f.name.lower()==name.lower()))
 for file in order:
  im=Image.open(file);src=im.getpalette();mapping=[]
  for i in range(256):
   r,g,bl=src[i*3:i*3+3];key=((r>>3)<<10)|((g>>3)<<5)|(bl>>3)
   if key==0 and (r or g or bl):key=1
   if key not in cache:
    idx=min(range(256),key=lambda j:sum((a-b)**2 for a,b in zip((r,g,bl),target[j])));cache[key]=idx or 1
   mapping.append(cache[key])
  outim=Image.frombytes('P',im.size,bytes(mapping[i] for i in im.tobytes()));outim.putpalette([v for t in target for v in t]);dst=root/f'assets/palette_previews/level{level:02}'/file.with_suffix('.png').name;dst.parent.mkdir(parents=True,exist_ok=True);outim.convert('RGB').save(dst)
print('192 rolling frame crops and 27 palette-conditioned sheet previews')
