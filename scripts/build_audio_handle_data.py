#!/usr/bin/env python3
"""Package the actual native gameplay resource bank names."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1];data=json.loads((root/'tests/fixtures/native-audio-handles.json').read_text());names=[r['name'] for r in data['gameplay']];assert len(names)==26 and len(set(names))==26 and all(r['copies']==1 for r in data['gameplay']);(root/'outputs/browser/audio-handle-data.mjs').write_text('// Actual42d460 resource bank; each resource requests one DirectSound buffer.\nexport const GAMEPLAY_SOUND_RESOURCES='+json.dumps(names,separators=(',',':'))+';\n')
