#!/usr/bin/env python3
"""Preserve shadow nodes from six complete native mixed-input arena traces."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1];cases=[]
for path in ['native-bumpers-arena5','native-bumpers-arena2','native-trap-arena5','native-trap-arena2','native-corners-1996','native-corners-42']:
 trace=json.loads((root/f'work/{path}.json').read_text());scene=trace['arenas'][0];players=[o for o in scene['objects'] if o['type'] in [0,2,5,8]];rows=[]
 assert len(players)==4
 for r in scene['rows']:
  shadows=[]
  for obj in players:
   node=next((n for n in r['drawList'] if n['address']==obj['address']+0x448),None)
   shadows.append(None if node is None else {k:node[k] for k in ['priority','flags','brightness','quad']})
  primary=[next((n['priority'] for n in r['drawList'] if n['address']==o['address']+0x50),None) for o in players]
  rows.append({'tick':r['tick'],'mask':r['humanMask'],'shadows':shadows,'primaryPriorities':primary})
 cases.append({'arena':scene['arena'],'character':scene['character'],'seed':scene['initialSeed'],'roundCount':scene['roundCount'],'rows':rows})
report={'scope':__doc__,'executableSha256':trace['executable_sha256'],'cases':cases}
(root/'tests/fixtures/native-player-shadow-scenes.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'sceneUpdates':sum(len(c['rows']) for c in cases),'shadowObservations':sum(sum(s is not None for s in r['shadows']) for c in cases for r in c['rows'])})
