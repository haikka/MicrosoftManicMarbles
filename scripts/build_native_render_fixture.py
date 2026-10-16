#!/usr/bin/env python3
"""Preserve original-code arena raster references and their native-index bitmap inputs."""
from pathlib import Path
import json,zlib,base64,hashlib,shutil,collections
root=Path(__file__).resolve().parents[1];bank=json.loads((root/'work/native-bitmapbank5.json').read_text());fixture={'executableSha256':bank['executable_sha256'],'roster':bank['roster'],'bitmaps':bank['bitmaps']};(root/'tests/fixtures/native-scene-render-bitmaps.json').write_text(json.dumps(fixture,separators=(',',':'))+'\n');frames=[];summaries=[]
for arena,name in [(1,'BUMPERS'),(5,'4_CORNERS'),(8,'TRAP_DOOR')]:
 native=json.loads((root/f'work/native-render{arena}.json').read_text());assert native['executable_sha256']==fixture['executableSha256'];case=native['arenas'][0];row=case['rows'][-1];render=row['render'];raw=Path(render['indexPath']).read_bytes();assert len(raw)==76800 and hashlib.sha256(raw).hexdigest()==render['indexSha256'];nodes=[]
 for item in row['drawList']:
  node=dict(item);slot=(item['source']-0x3000000)//0x40000
  if 0<=slot<len(case['bitmapFiles']):
   filename=case['bitmapFiles'][slot].replace('\\','/').split('/')[-1].lower();node['sourceBitmap']=f'{arena}/{filename}';node['sourceOffset']=item['source']-(0x3000000+slot*0x40000);assert node['sourceBitmap'] in fixture['bitmaps']
  else:node['sourceBitmap']=None;node['sourceOffset']=0
  nodes.append(node)
 record={'arena':arena,'tick':row['tick'],'configuration':native['configuration'],'bitmapFiles':case['bitmapFiles'],'initialObjects':case['objects'],'objectMeshes':row.get('objectMeshes',[]),'actors':row['actors'],'camera':row['camera'],'drawList':nodes,'expectedRawFramebufferZlibBase64':base64.b64encode(zlib.compress(raw,9)).decode(),'render':render};frames.append(record)
 output=root/f'outputs/NATIVE_RENDER_{name}.png';shutil.copy2(render['path'],output);summaries.append({'arena':arena,'tick':row['tick'],'drawNodeCount':len(nodes),'visibleNodeCount':sum(not(n['flags']&0x80000000) for n in nodes),'callbackCounts':dict(collections.Counter(n['callback'] for n in nodes)),'meshVertexCounts':[len(o.get('mesh',{}).get('vertices',[])) for o in case['objects']],'raster':render,'output':str(output.relative_to(root))})
(root/'tests/fixtures/native-scene-render-frames.json').write_text(json.dumps({'executableSha256':fixture['executableSha256'],'scope':'Actual original draw-list traversal/raster callbacks in memory emulation, with original-index bitmap/shade inputs. Existing resource/HUD/audio/platform boundaries remain; no original Windows runtime.','cases':frames},separators=(',',':'))+'\n');(root/'analysis/native_scene_render_recovery.json').write_text(json.dumps({'executableSha256':fixture['executableSha256'],'roster':fixture['roster'],'bitmapCount':len(fixture['bitmaps']),'bitmapInputs':{key:{k:v for k,v in value.items() if k!='indicesZlibBase64'} for key,value in fixture['bitmaps'].items()},'cases':summaries},indent=2)+'\n');print({'frames':len(frames),'bitmaps':len(fixture['bitmaps'])})
