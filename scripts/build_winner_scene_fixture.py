#!/usr/bin/env python3
"""Compact complete native winner-manager state, retained ghosts and arena updates."""
from pathlib import Path
from research_trace import trace_bytes
import json,base64,zlib,hashlib
from replay_scene_nodes import SceneNodeReplay
root=Path(__file__).resolve().parents[1];paths=['native-winner-scene5','native-winner-scene1','native-winner-scene8'];cases=[]
manifest=json.loads((root/'analysis/afterimage_browser_assets.json').read_text())['characters'];offsets={c['species']:c['frames'] for c in manifest};names={'wiggly.bmp':0,'shreck.bmp':2,'burp.bmp':5,'bessie.bmp':8}
for path in paths:
 trace=json.loads(trace_bytes(root/f'work/{path}.json'));s=trace['arenas'][0];rows=[];ending=False;replay=None;actors={o['address'] for o in s['objects'] if o['type'] in [0,2,5,8]}
 for r in s['rows']:
  row={'tick':r['tick'],'mask':r['humanMask'],'seed':r['seed'],'phases':[a['phase'] if a else None for a in r['actors']]};live=[(slot,a) for slot,a in enumerate(r['actors']) if a]
  if len(live)==1 and live[0][1]['callback'] in ['0x401dd9','0x402090','0x40146a','0x402130','0x401136']:ending=True
  if not ending:row['normalActors']=[None if a is None else {k:a[k] for k in ['position','direction','speed','velocity','pending','temporary','cool','floor','heading','projected','navigation','active','spriteFlags']} for a in r['actors']]
  if ending:
   slot,a=live[0];winner_species=[s['character']]+[c for c in [0,2,5,8] if c!=s['character']];ghosts=[]
   for e in r['effects']:
    if e['callback']!='0x401361':continue
    n=next(n for n in r['drawList'] if n['address']==e['address']+0x50);source=n['source']-0x3000000;bitmap=s['bitmapFiles'][source//0x40000].replace('\\','/').split('/')[-1].lower();species=names[bitmap];frame=offsets[species].index(source%0x40000);ghosts.append({'species':species,'position':e['storedPosition'],'frame':frame,'flags':n['flags'],'scale':n['scale'],'brightness':n['brightness'],'age':e['age'],'priority':n['priority'],'quad':n['quad']})
   row.update(winner=slot,position=a['position'],phase=a['phase'],spriteFlags=a['spriteFlags'],quad=a['spriteQuad'],priority=a['drawPriority'],camera=r['camera'],clock=r['clock'],finished=r['endingFinished'],ghosts=ghosts,platforms=sorted([[*e['position'][:2],e['platformHeight']] for e in r['effects'] if 'platformHeight' in e]))
  if ending and 'trapVisuals' in r:row['trap']=r['trapVisuals']
  if ending and 'glassVisuals' in r:row['glass']=[{k:g[k] for k in ['phase','damage','active','brightness']} for g in r['glassVisuals']]
  if ending and 'bumperVisuals' in r:row['bumpers']=[b['position'] for b in r['bumperVisuals']]
  if ending and 'render' in r:
   primary=next(n for n in r['drawList'] if n['address']==next(o['address'] for o in s['objects'] if o['type']==winner_species[slot])+0x50)
   if primary['callback']=='0x41a6c0':
    if replay is None:replay=SceneNodeReplay(root,s,json.loads((root/f"work/native-bitmapbank{s['character']}.json").read_text()))
    old=set(r['arenaDrawList']);raw=replay.render([n for n in r['drawList'] if n['address'] in old],r['tick']);assert hashlib.sha256(raw).hexdigest()==r['render']['indexSha256']
    selected=old|{e['address']+0x50 for e in r['effects'] if e['callback']=='0x401361'}|{primary['address']};raw=replay.render([n for n in r['drawList'] if n['address'] in selected],r['tick']);row['raster']={'outputZlibBase64':base64.b64encode(zlib.compress(raw,9)).decode(),'indexSha256':hashlib.sha256(raw).hexdigest()}
  rows.append(row)
 cases.append({'arena':s['arena'],'character':s['character'],'seed':s['initialSeed'],'roundCount':s['roundCount'],'rows':rows,'executableSha256':trace['executable_sha256'],'traceSha256':hashlib.sha256(trace_bytes(root/f'work/{path}.json')).hexdigest()})
(root/'tests/fixtures/native-winner-scenes.json').write_text(json.dumps({'scope':__doc__,'cases':cases},separators=(',',':'))+'\n');print({'totalUpdates':sum(len(c['rows']) for c in cases),'endingUpdates':sum(sum('winner' in r for r in c['rows']) for c in cases)})

summary={'scope':__doc__,'scenes':[]}
for c in cases:
 ending=[r for r in c['rows'] if 'winner' in r];summary['scenes'].append({k:c[k] for k in ['arena','character','seed','roundCount','executableSha256','traceSha256']}|{'updates':len(c['rows']),'endingUpdates':len(ending),'afterimageObservations':sum(len(r['ghosts']) for r in ending),'rasterSamples':sum('raster' in r for r in c['rows']),'firstWinnerUpdate':ending[0]['tick'],'lastUpdate':c['rows'][-1]['tick'],'nativeFinished':ending[-1]['finished']})
for key in ['updates','endingUpdates','afterimageObservations']:summary[key]=sum(c[key] for c in summary['scenes'])
(root/'analysis/native_winner_scene_checks.json').write_text(json.dumps(summary,indent=2)+'\n')
