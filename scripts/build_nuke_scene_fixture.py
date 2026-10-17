#!/usr/bin/env python3
"""Controlled four-neutral-human scene prefix and complete nuke continuation.

Original constructors, input poll and manager execute through actual completion;
recorded late window preserves actor/RNG/camera and nuke draw state. Original
raster replay of arena/primary/shadow/nuke nodes is a component reference, not a
claim of complete-game pixel equivalence or ordinary one-human/three-AI play.
"""
from pathlib import Path
from research_trace import trace_bytes,trace_exists
import json,hashlib,zlib,base64
from replay_scene_nodes import SceneNodeReplay
root=Path(__file__).resolve().parents[1];cases=[];visual=json.loads((root/'tests/fixtures/native-nuke-visuals.json').read_text());colors={c['arena']:c['colors'] for c in visual['cases']}
for arena in [1,5,8]:
 path=root/f'work/native-nuke-neutral{arena}.json'
 if not trace_exists(path):raise FileNotFoundError(f'Missing native trace or gzip archive: {path}')
 report=json.loads(trace_bytes(path));c=report['arenas'][0];actors=[o for o in c['objects'] if o['type'] in [0,2,5,8]];assert len(actors)==4;rows=[];replay=SceneNodeReplay(root,c,json.loads((root/'work/native-bitmapbank0.json').read_text()))
 for r in c['rows']:
  nodes={n['address']:n for n in r['drawList']};nuke=r['nuke'];row={k:r[k] for k in ['tick','seed','frameRandom','camera','endingFinished','nukeEnd']};row['actors']=[{**a,'shadow':{k:nodes[o['address']+0x448][k] for k in ['flags','quad','priority']}} for a,o in zip(r['actors'],actors)]
  for a,o in zip(row['actors'],actors):
   a['auxiliaries']={'charge':None,'bertha':None}
   for name,offset in [('charge',0x1c0),('bertha',0x260)]:
    if name=='bertha' and o['type']!=5:continue
    n=nodes.get(o['address']+offset)
    if n is not None and not n['flags']&0x80000000:a['auxiliaries'][name]={k:n[k] for k in ['quad','flags','priority']}|{'sourceOffset':(n['source']-0x3000000)%0x40000}
  if nuke:row['nuke']={k:v for k,v in nuke.items() if k not in ['address','drawNodes']};row['nuke']['nodes']=[{k:nodes[a][k] for k in ['flags','quad','priority']} for a in nuke['drawNodes']]
  else:row['nuke']=None
  if 'render'in r:
   draw_state={'colors':colors[arena],'projected':nuke['projected']} if nuke else None
   # Independently validate replay against the complete actual native raster first.
   raw=replay.render(r['drawList'],r['tick'],draw_state);assert hashlib.sha256(raw).hexdigest()==r['render']['indexSha256'],(arena,r['tick'],'complete native raster replay')
   selected={o['address']+offset for o in actors for offset in [0x50,0x448]}
   for n in r['drawList']:
    if n['binding'] and n['callback'] not in ['0x41a6c0','0x435f50']:selected.add(n['address'])
   if nuke:selected.update(nuke['drawNodes'])
   raw=replay.render([n for n in r['drawList'] if n['address'] in selected],r['tick'],draw_state);row['raster']={'outputZlibBase64':base64.b64encode(zlib.compress(raw,9)).decode(),'indexSha256':hashlib.sha256(raw).hexdigest()}
  rows.append(row)
 cases.append({'arena':arena,'character':c['character'],'seed':c['initialSeed'],'executedTicks':c['executedTicks'],'recordFrom':report['configuration']['recordFrom'],'traceSha256':hashlib.sha256(trace_bytes(path)).hexdigest(),'executableSha256':report['executable_sha256'],'rows':rows})
(root/'tests/fixtures/native-nuke-scenes.json').write_text(json.dumps({'scope':__doc__,'cases':cases},separators=(',',':'))+'\n');print({'cases':len(cases),'rows':sum(len(c['rows']) for c in cases),'rasters':sum(sum('raster'in r for r in c['rows']) for c in cases)})
