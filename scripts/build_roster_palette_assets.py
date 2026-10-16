#!/usr/bin/env python3
"""Preserve indexed source BMP palettes and row order for the native RGB555 cache."""
from pathlib import Path
import json,hashlib,struct,zlib,base64
from PIL import Image
root=Path(__file__).resolve().parents[1];app=root/'outputs/browser';original=root/'original/Mmarbles/App'
def bitmap(path):
 data=path.read_bytes();width,height=struct.unpack_from('<ii',data,18);offset=struct.unpack_from('<I',data,10)[0];assert struct.unpack_from('<H',data,28)[0]==8 and struct.unpack_from('<I',data,30)[0]==0
 palette=[list(reversed(data[54+i*4:57+i*4])) for i in range(256)];stride=(width+3)&~3;pixels=b''.join(data[offset+y*stride:offset+y*stride+width] for y in range(height));return width,height,palette,pixels
assets={};sources={}
for species,name in [(0,'wiggly'),(2,'shreck'),(5,'burp'),(8,'bessie')]:
 record={}
 for role,suffix in [('sheet',''),('icon','Icon')]:
  path=next(p for p in (original/'marbles').iterdir() if p.name.lower()==(name+suffix+'.bmp').lower());width,height,palette,pixels=bitmap(path);record[role]=palette
  if role=='sheet':
   # Opaque RGB triples retain every palette index, including black and unused colors.
   image=Image.frombytes('L',(width,height),pixels).convert('RGB');image.save(app/f'assets/indices{species}.png');record.update(width=width,height=height,indexSha256=hashlib.sha256(pixels).hexdigest());sources[str(species)]={'width':width,'height':height,'indexZlibBase64':base64.b64encode(zlib.compress(pixels)).decode()}
 assets[str(species)]=record
fields={str(arena):bitmap(original/f'levels/level{arena:02}/playfield{arena:02}.bmp')[2] for arena in [1,5,8]}
(app/'roster-palette-data.mjs').write_text('export const ROSTER_BITMAPS='+json.dumps(assets,separators=(',',':'))+';\nexport const PLAYFIELD_BITMAP_PALETTES='+json.dumps(fields,separators=(',',':'))+';\n')
(root/'tests/fixtures/native-roster-sources.json').write_text(json.dumps(sources,separators=(',',':'))+'\n')
print('Preserved four indexed sheets, eight character palettes and three playfield palettes.')
