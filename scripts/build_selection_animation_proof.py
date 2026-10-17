#!/usr/bin/env python3
"""Canvas check of native selection animation and browser prompt composition."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1];app=root/'outputs/browser'
def inline(name):
 s=(app/name).read_text();s=re.sub(r'^import .*?;\n','',s,flags=re.M);return re.sub(r'\bexport (?=(const|class|function)\b)','',s)
js='\n'.join(inline(name) for name in ['result-sequence.mjs','selection-animation-data.mjs','selection-sequence.mjs','ui.mjs'])+'\nconst fixture='+(root/'tests/fixtures/native-selection-animation.json').read_text()+';\n'
html='''<!doctype html><meta charset="utf-8"><title>Original selection animation verification</title><style>body{font:16px system-ui;background:#111;color:#ddd;margin:24px}p{max-width:1000px}button{padding:12px}main{display:flex;flex-wrap:wrap;gap:18px}figure{margin:0}canvas{width:480px;height:360px;image-rendering:pixelated}figcaption{margin:8px 0}</style><h1>Original character-selection animation</h1><p>Native constructors and ambient instructions supply portrait variants, frame counts, stop/restart flags, visibility, RNG and clocks. The browser keeps its keyboard prompt and dimmed locked characters. This checks Canvas source/destination rectangles, not Windows framebuffer identity or the original input graph.</p><button id="verify">Verify selection animation</button><p id="status">Waiting.</p><main id="views"></main><script type="module">'''+js+'''
document.querySelector('#verify').onclick=async()=>{try{const images={},names=new Set(['SEL_SPECIES','SS_HILITE','WIGGS','SCHRECK','BERTHA','BESSIE',...SELECTION_ANIMATIONS.map(d=>d.name)]);await Promise.all([...names].map(name=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{images[name]=im;resolve();};im.onerror=reject;im.src=`browser/assets/${name}.png`;})));
 const equal=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label);};let count=0;document.querySelector('#views').replaceChildren();
 for(const c of fixture.cases){const sequence=new SelectionSequence(c.seed),canvas=document.createElement('canvas');canvas.width=640;canvas.height=480;const ctx=canvas.getContext('2d'),shown=new Set();
  for(const row of c.rows){sequence.step(row.elapsed,100000+row.elapsed);equal(sequence.seed,row.rng,'RNG');equal(sequence.nodes.map(n=>[n.flags,n.last,n.frame,+n.visible]),row.nodes,'native state');
   const calls=[],record={clearRect(){},fillRect(){},drawImage(im,...args){calls.push([Object.keys(images).find(n=>images[n]===im),...args]);}};drawSelection(record,images,'character',0,1,row.elapsed,sequence);
   const hf=row.nodes[18][2],expected=[['SEL_SPECIES',0,0],['SEL_SPECIES',520,231,94,43,520,207,94,43],['SS_HILITE',hf*118,0,118,84,125,206,118,84]];
   row.nodes.slice(0,18).forEach((n,i)=>{if(!n[3])return;const d=SELECTION_ANIMATIONS[i],frame=n[2];expected.push([d.name,(frame%d.columns)*96,Math.floor(frame/d.columns)*58,96,58,...d.position,96,58]);});expected.push(['WIGGS',133,296]);equal(calls,expected,'draw rectangles');drawSelection(ctx,images,'character',0,1,row.elapsed,sequence);count++;
   const active=[['Pete alternate',14],['Schreck alternate',16]].find(([label,i])=>!shown.has(label)&&row.nodes[i][3]&&row.nodes[i][2]>0);
   if(active){shown.add(active[0]);const f=document.createElement('figure'),copy=document.createElement('canvas');copy.width=640;copy.height=480;copy.getContext('2d').drawImage(canvas,0,0);const caption=document.createElement('figcaption');caption.textContent=`${active[0]} · seed${c.seed} · ${row.elapsed}ms`;f.append(copy,caption);document.querySelector('#views').append(f);}
  }
 }
 document.querySelector('#status').textContent=`PASS: ${count} native animation iterations / ${count*19} sprite observations and Canvas drawing rectangles match.`;
}catch(e){document.querySelector('#status').textContent=`FAILED: ${e.message}`;console.error(e);}};
</script>''';(root/'outputs/SELECTION_ANIMATION_CHECK.html').write_text(html);print('Built SELECTION_ANIMATION_CHECK.html')
