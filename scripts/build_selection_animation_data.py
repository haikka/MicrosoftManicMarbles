#!/usr/bin/env python3
"""Copy actual native selection constructor arguments into the browser table."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1];rows=json.loads((root/'tests/fixtures/native-selection-construction.json').read_text())['animators'];(root/'outputs/browser/selection-animation-data.mjs').write_text('// Actual41f540 constructor/setter arguments; see native-selection-construction.json.\nexport const SELECTION_ANIMATIONS='+json.dumps(rows,separators=(',',':'))+';\n');print('Built selection-animation-data.mjs')
