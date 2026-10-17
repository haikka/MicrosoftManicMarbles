#!/usr/bin/env python3
"""Create an offline single-file build and a portable editable-source ZIP."""
from pathlib import Path
import base64,json,re,zipfile,shutil
root=Path(__file__).resolve().parents[1];app=root/'outputs/browser';out=root/'outputs'
assets={str(p.relative_to(app/'assets')):'data:'+('audio/wav' if p.suffix=='.wav' else 'image/png')+';base64,'+base64.b64encode(p.read_bytes()).decode() for p in (app/'assets').rglob('*') if p.is_file() and p.suffix in ['.png','.wav']}
js='const BUNDLED_ASSETS='+json.dumps(assets)+';\nconst tables='+ (app/'assets/tables.json').read_text()+';\n'
for name in ['math-tables.mjs','fixed-math.mjs','contact-surfaces.mjs','arena-surfaces.mjs','platform-glass.mjs','native-ai.mjs','nuke-physics.mjs','perimeter-physics.mjs','projectile-physics.mjs','target-acquisition.mjs','second-chance.mjs','ability-physics.mjs','glass-shards.mjs','glass-shard-render.mjs','player-shadows.mjs','planar-projectiles.mjs','line-raster.mjs','nuke-geometry-data.mjs','nuke-visuals.mjs','scream-visuals.mjs','milk-particles.mjs','actor-auxiliaries.mjs','simulation.mjs','camera.mjs','intro-camera.mjs','nuke-camera.mjs','afterimages.mjs','shade-data.mjs','indexed-effects.mjs','quad-raster.mjs','mesh-bindings.mjs','scene-raster.mjs','corners-geometry-data.mjs','draw-order.mjs','corners-depth.mjs','corners-geometry.mjs','bumper-visuals.mjs','bumper-geometry-data.mjs','bumper-depth.mjs','bumper-geometry.mjs','glass-visuals.mjs','glass-shade-data.mjs','bumpers-arena-data.mjs','bumpers-arena.mjs','trap-arena-data.mjs','trap-arena.mjs','roster-palette-data.mjs','roster-palettes.mjs','winner-sequence.mjs','render.mjs','audio-handle-data.mjs','audio.mjs','presentation.mjs','result-sequence.mjs','field-selection-data.mjs','field-selection.mjs','selection-animation-data.mjs','selection-sequence.mjs','ui.mjs','app.mjs']:
 s=(app/name).read_text();s=re.sub(r'^import .*?;\n','',s,flags=re.M);s=re.sub(r'\bexport (?=(const|class|function)\b)','',s)
 s=s.replace('fetch(`assets/${name}.wav`)','fetch(BUNDLED_ASSETS[`${name}.wav`])')
 s=s.replace('im.src=`assets/${path}`','im.src=BUNDLED_ASSETS[path]')
 for expr in ['c.id','p.id']:
  s=s.replace('src="assets/portrait${'+expr+'}.png"','src="${BUNDLED_ASSETS[\'portrait\'+'+expr+'+\'.png\']}"')
 s=s.replace('src="assets/LEVEL0${i+1}.png"','src="${BUNDLED_ASSETS[\'LEVEL0\'+(i+1)+\'.png\']}"')
 s=s.replace('export default ', 'const lookups=' ) if name=='math-tables.mjs' else s
 js+='\n'+s
html=(app/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(app/'style.css').read_text()+'</style>')
html=re.sub(r'src="assets/([^"]+)"',lambda m:'src="'+assets[m[1]]+'"',html)
html=html.replace('<script type="module" src="app.mjs"></script>','<script type="module">'+js.replace('</script','<\\/script')+'</script>')
(out/'PLAY_MARBLES.html').write_text(html)
shutil.copy2(app/'FIDELITY.md',out/'BROWSER_FIDELITY.md')
# The single-file build sits alongside the prior reports.
html=(out/'PLAY_MARBLES.html').read_text().replace('href="FIDELITY.md"','href="BROWSER_FIDELITY.md"')
(out/'PLAY_MARBLES.html').write_text(html)
with zipfile.ZipFile(out/'MARBLES_BROWSER_SOURCE.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in app.rglob('*'):
  if p.is_file():z.write(p,'marbles-browser/'+str(p.relative_to(app)))
 for p in (root/'tests').rglob('*'):
  if p.is_file() and p.suffix in ['.mjs','.json']:z.writestr('tests/'+str(p.relative_to(root/'tests')),p.read_text().replace('../outputs/browser/','../marbles-browser/'))
 z.writestr('README.md','Open marbles-browser/README.md for launch instructions. Run tests with: node --test tests/*.test.mjs\n')
print('Offline HTML:',(out/'PLAY_MARBLES.html').stat().st_size,'bytes')
