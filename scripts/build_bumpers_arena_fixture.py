#!/usr/bin/env python3
"""Preserve complete native Bumpers arena rasters and glass state from live scenes."""
from pathlib import Path
import json,zlib,base64
root=Path(__file__).resolve().parents[1];cases=[]
for name in ['native-bumpers-arena5','native-bumpers-arena2','native-default-glass-flash']:
 trace=json.loads((root/f'work/{name}.json').read_text());case=trace['arenas'][0];character=case['character'];samples=[];rows=[]
 for row in case['rows']:
  rows.append({'tick':row['tick'],'mask':row['humanMask'],'glass':row['glassVisuals']})
  if 'render' not in row:continue
  addresses=set(row['arenaDrawList']);samples.append({'tick':row['tick'],'nodes':[{k:n[k] for k in ['address','priority','callback','flags','quad','uv','brightness','strideLog2']}|{'sourceOffset':n['source']-0x3000000} for n in row['drawList'] if n['address'] in addresses],'indexSha256':row['render']['indexSha256'],'outputZlibBase64':base64.b64encode(zlib.compress(Path(row['render']['indexPath']).read_bytes(),9)).decode()})
 cases.append({'character':character,'seed':case['initialSeed'],'roundCount':case['roundCount'],'rows':rows,'samples':samples})
report={'executableSha256':trace['executable_sha256'],'scope':'Actual original arena-only draw-list traversal with native bitmaps, shade tables and startup lookup bytes. Characters/effects omitted only for controlled raster sample, restored before next update. Glass state sampled from complete scene callbacks.','cases':cases};(root/'tests/fixtures/native-bumpers-arena.json').write_text(json.dumps(report,separators=(',',':'))+'\n');(root/'analysis/native_bumpers_arena_recovery.json').write_text(json.dumps({**{k:v for k,v in report.items() if k!='cases'},'updates':sum(len(c['rows']) for c in cases),'rasterSamples':sum(len(c['samples']) for c in cases),'maximumBrightness':max(g['brightness'] for c in cases for row in c['rows'] for g in row['glass'])},indent=2)+'\n');print({'updates':sum(len(c['rows']) for c in cases),'rasters':sum(len(c['samples']) for c in cases)})
