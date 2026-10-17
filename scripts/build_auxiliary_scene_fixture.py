#!/usr/bin/env python3
"""Active trial charge marker and Bertha overlay in complete original scenes."""
from pathlib import Path
from research_trace import trace_bytes
import json,hashlib
root=Path(__file__).resolve().parents[1];frames={c['species']:c['frames'] for c in json.loads((root/'analysis/afterimage_browser_assets.json').read_text())['characters']};cases=[];charge_texture=None
for arena in [1,5,8]:
 path=root/f'work/native-winner-scene{arena}.json';report=json.loads(trace_bytes(path));c=report['arenas'][0];actors={o['type']:o for o in c['objects'] if o['type'] in [0,2,5,8]};roster=[c['character']]+[s for s in [0,2,5,8] if s!=c['character']];rows=[]
 for r in c['rows']:
  nodes={n['address']:n for n in r['drawList']};row={'tick':r['tick'],'actors':[]}
  for slot,species in enumerate(roster):
   o=actors[species];entry={'charge':None,'bertha':None,'chargeBeforeShadow':None}
   for name,offset in [('charge',0x1c0),('bertha',0x260)]:
    if name=='bertha' and species!=5:continue
    n=nodes.get(o['address']+offset)
    if n is None or n['flags']&0x80000000:continue
    node={k:n[k] for k in ['quad','flags','priority']};node['sourceOffset']=(n['source']-0x3000000)%0x40000
    if name=='bertha':node['frame']=frames[species].index(node['sourceOffset']);node['scale']=n['scale']
    if name=='charge':
     texture={k:n[k] for k in ['uv','strideLog2']};texture['sourceOffset']=node['sourceOffset']
     if charge_texture is None:charge_texture=texture
     else:assert texture==charge_texture
    entry[name]=node
   shadow=nodes.get(o['address']+0x448);charge=nodes.get(o['address']+0x1c0)
   if entry['charge'] is not None and shadow is not None and not shadow['flags']&0x80000000 and shadow['priority']==charge['priority']:
    order=[n['address'] for n in r['drawList']];entry['chargeBeforeShadow']=order.index(charge['address'])<order.index(shadow['address'])
   row['actors'].append(entry)
  rows.append(row)
 cases.append({'arena':arena,'character':c['character'],'seed':c['initialSeed'],'roundCount':c['roundCount'],'traceSha256':hashlib.sha256(trace_bytes(path)).hexdigest(),'rows':rows})
report={'scope':__doc__,'chargeTexture':charge_texture,'cases':cases};(root/'tests/fixtures/native-auxiliary-scenes.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'updates':sum(len(c['rows']) for c in cases),'chargeObservations':sum(sum(sum(a['charge'] is not None for a in r['actors']) for r in c['rows']) for c in cases),'berthaObservations':sum(sum(sum(a['bertha'] is not None for a in r['actors']) for r in c['rows']) for c in cases),'texture':charge_texture})
