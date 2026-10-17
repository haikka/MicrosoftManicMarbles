#!/usr/bin/env python3
"""Package original-derived media and executable tables for the browser reconstruction."""
from pathlib import Path
from PIL import Image
import json, shutil, struct, pefile, subprocess, sys
root=Path(__file__).resolve().parents[1];out=root/'outputs/browser/assets';out.mkdir(parents=True,exist_ok=True)
pe=pefile.PE(str(root/'original/Mmarbles/App/marbles.mmb'))
chars=[c for c in json.loads((root/'analysis/character_tables.json').read_text()) if c['trial_playable']]
manifest=json.loads((root/'analysis/asset_manifest.json').read_text());frames=json.loads((root/'analysis/frame_manifest.json').read_text())+json.loads((root/'analysis/action_frame_manifest.json').read_text())
for level in [1,5,8]:
 folder=out/f'level{level}';folder.mkdir(exist_ok=True)
 src=root/f'assets/palette_previews/level{level:02}'
 im=Image.open(src/f'playfield{level:02}.png');im.crop((0,im.height-256,256,im.height)).save(folder/'floor.png')
 for c in chars:
  im=Image.open(src/Path(c['sprite']).with_suffix('.png').name).convert('RGBA')
  # Transparent key is exact remapped palette zero, which is black in mask293.
  im.putdata([(r,g,b,0 if (r,g,b)==(0,0,0) else 255) for r,g,b,a in im.get_flattened_data()])
  strip=Image.new('RGBA',(56*12,56*6))
  for f in [f for f in frames if f['character_id']==c['id']]:
   x,y,w,h=f['top_origin_rect'];k=f['frame_index'];strip.paste(im.crop((x,y,x+w,y+h)),((k%12)*56,(k//12)*56))
  strip.save(folder/f'char{c["id"]}.png')
for name in ['GAME_SETUP','SEL_CHAR','GAME_STP','OPTIONS','PASSWRD','HI_SCOR','QUIT','MICROSOFT','SPLASH','MICROSOFT2','MAINMENU','LEVEL01','LEVEL02','LEVEL03','BIO_WIGGS','BIO_SCHRECK','BIO_BERTHA','BIO_BESSIE','VICTORY','SEL_SPECIES','SEL_LEVEL','SEL_LEVL','SEL_LEVR','SINGL_SCORE','DRAW','SS_HILITE','VIC_WINNER','VIC_GOVER','AOCU','ABOMB','AASHC','ABURP','ASUMO','APETE1','APETE2','ASCHRECK2','AWIGGLY','ASCHRECK1','AFLU','WIGGS','SCHRECK','BERTHA','BESSIE','H2_WIGS','H2_SCHR','H2_BURP','H2_PNB','S2_WIGS','S2_SCHR','S2_BURP','S2_PNB','VS_WIGS','VS_SCHR','VS_BURP','VS_PNB']:
 r=next(r for r in manifest['resources'] if r['name']==name);shutil.copy2(root/r['preview'],out/f'{name}.png')
# VS trophy sprites use a black color key; preserve only visible indexed artwork.
for name in ['VS_WIGS','VS_SCHR','VS_BURP','VS_PNB']:
 path=out/f'{name}.png';im=Image.open(path).convert('RGBA')
 im.putdata([(r,g,b,0 if (r,g,b)==(0,0,0) else 255) for r,g,b,a in im.get_flattened_data()]);im.save(path)
for r in manifest['resources']:
 if r['type']=='WAV':shutil.copy2(root/'assets'/r['path'],out/f'{r["name"]}.wav')
# Constructor texture offsets: arena base+0x14000 (bottom-up row320).
# Elevators use 64x64, top at +0x40 (corner) / +0x80 (center).
level5=Image.open(root/'assets/palette_previews/level05/playfield05.png')
for name,x in [('elevatorSide',0),('elevatorTop',64),('elevatorCenter',128)]:
 level5.crop((x,0,x+64,64)).save(out/f'{name}.png')
level1=Image.open(root/'assets/palette_previews/level01/playfield01.png')
level1.crop((0,0,32,32)).save(out/'bumperTexture.png')
for c in chars:
 im=Image.open(root/f'assets/frames/{c["id"]}/rolling_00.png').convert('RGBA');im.putdata([(r,g,b,0 if (r,g,b)==(0,0,0) else 255) for r,g,b,a in im.get_flattened_data()]);im.save(out/f'portrait{c["id"]}.png')
def ints(a,n):return list(struct.unpack('<'+'i'*n,pe.get_data(a-0x400000,n*4)))
tables={'characters':chars,'directionFrames':ints(0x44c368,16),'phaseRates':ints(0x44c3a8,16),'screamForces':ints(0x44c3e8,9),'provenance':{'binary_sha256':'e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46','palette_mask':293,'palette_slot_order':[0,2,5,8],'phaseRates_va':'0x44c3a8','directionFrames_va':'0x44c368','screamForces_va':'0x44c3e8'}}
(out/'tables.json').write_text(json.dumps(tables,indent=2));(out.parent/'tables.mjs').write_text('export default '+json.dumps(tables)+';\n')
print('Packaged original-derived sprites, three floor textures, UI art, WAVs, and executable tables.')

# Complete the runtime media set from the external native winner streams.
subprocess.run([sys.executable,str(root/'scripts/recover_victory_frames.py')],check=True)
subprocess.run([sys.executable,str(root/'scripts/build_winner_assets.py')],check=True)

subprocess.run([sys.executable,str(root/'scripts/build_afterimage_assets.py')],check=True)

subprocess.run([sys.executable,str(root/'scripts/build_roster_palette_assets.py')],check=True)
