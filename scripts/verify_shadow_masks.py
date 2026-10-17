#!/usr/bin/env python3
"""Verify packaged PNG alpha against actual converted first-frame shadow sources."""
from pathlib import Path
import json,zlib,base64,hashlib
from PIL import Image
root=Path(__file__).resolve().parents[1];rows=[]
for bank_path in [root/'tests/fixtures/native-scene-render-bitmaps.json',root/'work/native-bitmapbank2.json']:
 bank=json.loads(bank_path.read_text())['bitmaps']
 for arena in [1,5,8]:
  for species,name in [(0,'wiggly'),(2,'shreck'),(5,'burp'),(8,'bessie')]:
   path=root/f'outputs/browser/assets/mask{species}.png';mask=Image.open(path).convert('RGBA');source=zlib.decompress(base64.b64decode(bank[f'{arena}/{name}.bmp']['indicesZlibBase64']));actual=bytes(bool(mask.getpixel((i%512,i//512))[3]) for i in range(512*56));expected=bytes(bool(v) for v in source[:512*56]);assert actual==expected
   rows.append({'bank':str(bank_path.relative_to(root)),'arena':arena,'species':species,'pngSha256':hashlib.sha256(path.read_bytes()).hexdigest(),'first56RowsMaskSha256':hashlib.sha256(actual).hexdigest()})
report={'scope':__doc__,'cases':rows};(root/'analysis/native_shadow_mask_validation.json').write_text(json.dumps(report,indent=2)+'\n');print({'validatedMasks':len(rows)})
