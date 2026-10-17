#!/usr/bin/env python3
"""Package field GUI arguments captured from original42ad90 execution."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1];c=json.loads((root/'tests/fixtures/native-field-selection.json').read_text())['cases'][0];d={'arrows':c['animators'],'position':c['rows'][0]['thumbnails'][0][:2],'size':c['rows'][0]['thumbnails'][0][2:4],'labelPosition':c['labelPosition'],'labelColor':c['labelColor']};(root/'outputs/browser/field-selection-data.mjs').write_text('// Actual42ad90 widget/animator placement; no 3D carousel transform.\nexport const FIELD_LAYOUT='+json.dumps(d,separators=(',',':'))+';\n')
