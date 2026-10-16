#!/usr/bin/env python3
"""Preserve coupled original Trap Door state and selected actual arena rasters."""
from pathlib import Path
import json,zlib,base64
root=Path(__file__).resolve().parents[1];cases=[]
for character in [5,2]:
 trace=json.loads((root/f'work/native-trap-arena{character}.json').read_text());case=trace['arenas'][0];samples=[];rows=[]
 for row in case['rows']:
  rows.append({'tick':row['tick'],'mask':row['humanMask'],'trap':row['trapVisuals']})
  if 'render' not in row:continue
  addresses=set(row['arenaDrawList']);samples.append({'tick':row['tick'],'nodes':[{k:n[k] for k in ['address','priority','callback','flags','quad','uv','brightness','strideLog2']}|{'sourceOffset':n['source']-0x3000000} for n in row['drawList'] if n['address'] in addresses],'indexSha256':row['render']['indexSha256'],'outputZlibBase64':base64.b64encode(zlib.compress(Path(row['render']['indexPath']).read_bytes(),9)).decode()})
 cases.append({'character':character,'seed':case['initialSeed'],'roundCount':case['roundCount'],'rows':rows,'samples':samples})
report={'executableSha256':trace['executable_sha256'],'scope':'Native mixed-input complete scene callbacks; sampled arena-only rasters execute original draw traversal with actual bitmap indices. Characters/effects omitted only for each raster sample and restored before the next update.','cases':cases}
(root/'tests/fixtures/native-trap-scene.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
(root/'analysis/native_trap_scene_recovery.json').write_text(json.dumps({**{k:v for k,v in report.items() if k!='cases'},'updates':sum(len(c['rows']) for c in cases),'rasterSamples':sum(len(c['samples']) for c in cases),'tilts':sorted({r['trap']['tilt'] for c in cases for r in c['rows']}),'angles':len({r['trap']['angle'] for c in cases for r in c['rows']})},indent=2)+'\n')
print({'updates':sum(len(c['rows']) for c in cases),'samples':sum(len(c['samples']) for c in cases)})
