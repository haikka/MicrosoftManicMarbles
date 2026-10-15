#!/usr/bin/env python3
"""Package native-decoded winner frames with the verified128-entry palette update.

Indices128..255 retain the arena roster293 palette. Index0 remains transparent.
Requires scripts/recover_victory_frames.py; originals and raw frames are immutable
inputs to this builder.
"""
from pathlib import Path
import json,hashlib
from PIL import Image
root=Path(__file__).resolve().parents[1];report=json.loads((root/'analysis/native_winner_animation.json').read_text());out=root/'outputs/browser/assets/winner';manifest=[]
for arena in [1,5,8]:
 folder=root/f'original/Mmarbles/App/levels/level{arena:02}';path=next(p for p in folder.glob('*.pal') if p.stem.lower()==f'level{arena:02}_293');b=path.read_bytes();scene=[list(b[i*4:i*4+3]) for i in range(256)];assert scene[0]==[0,0,0]
 for a in report['animations']:
  colors=a['source_palette_rgb'][:128]+scene[128:];sheet=Image.new('RGBA',(8*112,((a['frame_count']+7)//8)*112))
  for f in a['frames']:
   pixels=(root/f'assets/victory/{a["species"]}/frame_{f["index"]:03}.bin').read_bytes();assert hashlib.sha256(pixels).hexdigest()==f['indexed_sha256'];im=Image.new('RGBA',(112,112));im.putdata([(*colors[v],255 if v else 0) for v in pixels]);sheet.paste(im,((f['index']%8)*112,(f['index']//8)*112))
  output=out/f'level{arena}'/f'char{a["species"]}.png';output.parent.mkdir(parents=True,exist_ok=True);sheet.save(output);manifest.append({'arena':arena,'species':a['species'],'source_sha256':a['source_sha256'],'palette_sha256':hashlib.sha256(b).hexdigest(),'palette255':scene[255],'frames':a['frame_count'],'asset':str(output.relative_to(root)),'png_sha256':hashlib.sha256(output.read_bytes()).hexdigest()})
(root/'analysis/winner_browser_assets.json').write_text(json.dumps(manifest,indent=2)+'\n');print({'sheets':len(manifest),'frames':sum(a['frames'] for a in manifest)})
