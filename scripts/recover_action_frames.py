#!/usr/bin/env python3
"""Recover valid non-rolling entries of native sprite table0x44d428.

Identified: Wiggly49-53 flatten and54-56 spit, Pete49-51 milk, Bertha55
bubble/shield. Other valid frames are cataloged without invented meanings.
"""
from pathlib import Path
import json,struct
import pefile
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1];pe=pefile.PE(str(root/'original/Mmarbles/App/marbles.mmb'));offsets=struct.unpack('<72I',pe.get_data(0x4d428,72*4));rows=[];gallery=Image.new('RGB',(12*64,4*160),'#272a2e');draw=ImageDraw.Draw(gallery)
chars=[c for c in json.loads((root/'analysis/character_tables.json').read_text()) if c['trial_playable']]
for r,c in enumerate(chars):
 file=next(p for p in (root/'original/Mmarbles/App/marbles').iterdir() if p.name.lower()==c['sprite'].lower());im=Image.open(file);draw.text((4,r*160+4),c['name'],fill='white')
 for k in range(48,72):
  off=offsets[k];x,y=off%512,im.height-off//512-56
  if x+56>im.width or y<0 or y+56>im.height:continue
  j=k-48;dst=root/f'assets/frames/{c["id"]}/action_{k:02}.png';dst.parent.mkdir(parents=True,exist_ok=True);im.crop((x,y,x+56,y+56)).convert('RGB').save(dst);gx=(j%12)*64;gy=r*160+20+(j//12)*70;gallery.paste(im.crop((x,y,x+56,y+56)).convert('RGB'),(gx,gy));draw.text((gx,gy+56),str(k),fill='white')
  rows.append({'character_id':c['id'],'character':c['name'],'source':str(file.relative_to(root)),'table_va':hex(0x44d428+4*k),'source_byte_offset':off,'top_origin_rect':[x,y,56,56],'frame_index':k,'path':str(dst.relative_to(root)),'meaning':'flatten/unfold' if c['id']==0 and 49<=k<=53 else 'Yarnish spit' if c['id']==0 and 54<=k<=56 else 'milk squirt' if c['id']==8 and 49<=k<=51 else 'bubble/shield' if c['id']==5 and k==55 else 'unclassified native frame'})
(root/'analysis/action_frame_manifest.json').write_text(json.dumps(rows,indent=2)+'\n');(root/'tests/fixtures/action-frames.json').write_text(json.dumps(rows,separators=(',',':'))+'\n');gallery.save(root/'outputs/ACTION_FRAME_GALLERY.png');print({'additionalFrames':len(rows),'identifiedWigglyFlattenFrames':5})
