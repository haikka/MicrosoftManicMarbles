#!/usr/bin/env python3
"""Build the explicit browser comparison with current modules inlined to avoid stale imports."""
from pathlib import Path
import ast,re
root=Path(__file__).resolve().parents[1];line=next(line for line in (root/'scripts/package_browser.py').read_text().splitlines() if line.startswith('for name in ['));names=ast.literal_eval(line.split('in ',1)[1][:-1]);js='const tables='+(root/'outputs/browser/assets/tables.json').read_text()+';\n'
for name in names:
 if name in ['app.mjs','ui.mjs','audio.mjs']:continue
 code=(root/'outputs/browser'/name).read_text();code=re.sub(r'^import .*?;\n','',code,flags=re.M);code=re.sub(r'\bexport (?=(const|class|function)\b)','',code);js+=code.replace('export default ','const lookups=')+'\n'
html=(root/'scripts/fixtures/afterimage_check.html').read_text();html=re.sub(r'^import .*?;\s*import .*?;\n','',html,flags=re.M);html=html.replace('<script type="module">','<script type="module">\n'+js);(root/'outputs/AFTERIMAGE_CHECK.html').write_text(html)
print('Built outputs/AFTERIMAGE_CHECK.html')
