#!/usr/bin/env python3
from pathlib import Path
import json,html
root=Path(__file__).resolve().parents[1];j=json.loads((root/'analysis/asset_manifest.json').read_text())
a=['<!doctype html><meta charset="utf-8"><title>Manic Marbles recovered assets</title><style>body{background:#181a21;color:#eaeaf0;font:16px system-ui;margin:35px}h1,h2{color:#f8cc58}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:18px}article{background:#262a35;padding:15px;overflow:auto}img{max-width:100%;max-height:400px;object-fit:contain;image-rendering:pixelated}audio{width:100%}small{display:block;overflow-wrap:anywhere;color:#afb7cb}</style><h1>Microsoft Manic Marbles — recovered assets</h1><p>Static inspection of the supplied SideWinder trial distribution. Original artwork and audio; no game recreation. PNG previews retain opaque source backgrounds; transparency and frame timing need renderer interpretation.</p><p><a href="../analysis/asset_manifest.json">Machine-readable manifest</a> · <a href="../docs/ASSET_INVENTORY.md">Inventory</a></p>']
a+=['<h2>Code-derived rolling frames</h2><p>48 source-color crops per enabled character. These sheets show source rectangles, not runtime playback timing.</p><section>']
for species,name in [(0,'Wiggly Squiggly'),(2,'The Schreckster'),(5,'Bertha Burp'),(8,'Farmer Pete and Bessie')]:
 path=f'../assets/contact_sheets/rolling_{species}.png'
 a += [f'<article><b>{name}</b><a href="{path}"><img src="{path}"></a></article>']
a+=['</section><h2>Arena-conditioned palettes</h2><p>Example roster mask 293; slot order Wiggly, Schreck, Bertha, Bessie. Analysis previews, not gameplay screenshots.</p><section>']
for level in [1,5,8]:
 for path in sorted((root/f'assets/palette_previews/level{level:02}').glob('*.png')):
  rel='../'+str(path.relative_to(root))
  a += [f'<article><b>Level {level}: {path.stem}</b><a href="{rel}"><img loading="lazy" src="{rel}"></a></article>']
a+=['</section>']
for title,rows in [('Embedded bitmaps',j['resources']),('External bitmap sheets',j['external_app_files']),('Embedded audio',j['resources']),('External audio',j['external_app_files'])]:
 a+=['<h2>'+title+'</h2><section>']
 for r in rows:
  isaudio='audio'in title
  if isaudio and 'channels'not in r or not isaudio and 'preview'not in r:continue
  name=r.get('name',r['path'].split('/')[-1]);a+=['<article><b>'+html.escape(name)+'</b>']
  if isaudio:
   path='assets/'+r['path'] if 'type'in r else 'original/'+r['path'];a+=['<audio controls preload="none" src="../'+path+'"></audio>',f"<small>{r['duration_seconds']:.3f}s; {r['sample_rate']} Hz; {r['channels']} channel(s); {r['sample_width']*8}-bit PCM</small>"]
  else:a+=['<a href="../'+r['preview']+'"><img loading="lazy" src="../'+r['preview']+'"></a>',f"<small>{r['width']} × {r['height']}</small>"]
  a+=['<small>'+html.escape(r['path'])+'</small></article>']
 a+=['</section>']
(root/'outputs/ASSET_GALLERY.html').write_text('\n'.join(a))
