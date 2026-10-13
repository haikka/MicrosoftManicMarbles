#!/usr/bin/env python3
"""Verify preservation hashes and generated artifacts, without executing game code."""
from pathlib import Path
import hashlib,json,re
from PIL import Image
root=Path(__file__).resolve().parents[1]
def read(name):return json.loads((root/name).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
expected,source=(root/'analysis/archive_sha256.txt').read_text().strip().split('  ',1)
assert digest(Path(source))==expected
inventory=read('analysis/archive_inventory.json')
for r in inventory:
 p=root/'original'/r['path'];assert p.stat().st_size==r['size'] and digest(p)==r['sha256'],p
manifest=read('analysis/asset_manifest.json')
for r in manifest['resources']:
 p=root/'assets'/r['path'];assert digest(p)==r['sha256'],p
previews=[r['preview'] for rs in manifest.values() if isinstance(rs,list) for r in rs if 'preview' in r]
for name in previews:
 with Image.open(root/name) as im:im.verify()
frames=read('analysis/frame_manifest.json')
for r in frames:
 with Image.open(root/r['path']) as im:assert im.size==(56,56);im.verify()
assert len(inventory)==805 and len(manifest['resources'])==170 and len(previews)==167 and len(frames)==192
for name in ['ASSET_INVENTORY','BINARY_ANALYSIS','GAMEPLAY_SPEC','RECONSTRUCTION_PLAN','OPEN_QUESTIONS']:
 assert (root/f'docs/{name}.md').stat().st_size>1000
html=(root/'outputs/ASSET_GALLERY.html').read_text()
for href in re.findall(r'(?:href|src)="([^"]+)"',html):
 if not href.startswith(('http:','https:','#')):assert (root/'outputs'/href).exists(),href
result={'archive_sha256':expected,'archive_unchanged':True,'original_files_hash_verified':len(inventory),'embedded_resources_hash_verified':170,'image_previews_decoded':len(previews),'rolling_frames_decoded':len(frames),'palette_sheet_previews':len(list((root/'assets/palette_previews').rglob('*.png'))),'exported_decompilation_files':len(list((root/'analysis/ghidra/decompiled').glob('*.c'))),'gallery_local_links_exist':True,'original_executed':False}
(root/'analysis/validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
