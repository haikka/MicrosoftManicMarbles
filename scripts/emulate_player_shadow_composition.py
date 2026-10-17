#!/usr/bin/env python3
"""Original raster replay of six saved scenes' arena/chip/shadow draw nodes.

Arena-only replay is first checked against actual coupled native raster samples.
Then original shadow/chip nodes are retained in their recorded traversal order.
Primary sprites, auxiliary layers, projectiles and HUD are outside this scope.
"""
from pathlib import Path
import json,hashlib,base64,zlib
from replay_scene_nodes import SceneNodeReplay
root=Path(__file__).resolve().parents[1];fixture_path=root/'tests/fixtures/native-player-shadow-scenes.json';fixture=json.loads(fixture_path.read_text());checked=0;samples=0
paths=['native-bumpers-arena5','native-bumpers-arena2','native-trap-arena5','native-trap-arena2','native-corners-1996','native-corners-42']
for c,path in zip(fixture['cases'],paths):
 scene=json.loads((root/f'work/{path}.json').read_text())['arenas'][0];bank=json.loads((root/f"work/native-bitmapbank{c['character']}.json").read_text());replay=SceneNodeReplay(root,scene,bank);players=[o for o in scene['objects'] if o['type'] in [0,2,5,8]];shadows={o['address']+0x448 for o in players}
 for r,saved in zip(scene['rows'],c['rows']):
  if 'render' not in r:continue
  old={*r['arenaDrawList']};raw=replay.render([n for n in r['drawList'] if n['address'] in old],r['tick']);assert hashlib.sha256(raw).hexdigest()==r['render']['indexSha256'];checked+=1
  chips={e['address']+0x50 for e in r.get('effects',[]) if e['callback']=='0x401087'};selected=old|chips|shadows;pixels=replay.render([n for n in r['drawList'] if n['address'] in selected],r['tick']);saved['raster']={'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()};samples+=1
fixture['compositionScope']=__doc__;fixture_path.write_text(json.dumps(fixture,separators=(',',':'))+'\n');print({'previousLiveFramesVerified':checked,'arenaChipShadowSamples':samples})
