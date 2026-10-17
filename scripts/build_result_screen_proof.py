#!/usr/bin/env python3
"""Build a browser Canvas/audio-request check from actual original GUI traces."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1];app=root/'outputs/browser'
def inline(name):
 s=(app/name).read_text();s=re.sub(r'^import .*?;\n','',s,flags=re.M);return re.sub(r'\bexport (?=(const|class|function)\b)','',s)
js=inline('result-sequence.mjs')+inline('ui.mjs')+'\nconst fixture='+(root/'tests/fixtures/native-result-screens.json').read_text()+';\n'
html='''<!doctype html><meta charset="utf-8"><title>Original result screen verification</title><style>body{background:#111;color:#ddd;font:16px system-ui;margin:24px}button{padding:12px}main{display:flex;flex-wrap:wrap;gap:18px}figure{margin:0}canvas{width:480px;height:360px;image-rendering:pixelated}figcaption{max-width:480px;margin:8px 0}p{max-width:1000px}</style><h1>Original result screens</h1><p>Original x86 score/victory/draw loops supply the animation frames, RNG decisions, banner visibility and voice-request times. Browser Canvas composes recovered artwork. This checks requests and drawing coordinates; it does not compare Windows DirectDraw pixels or audio mixing.</p><button id="verify">Verify result screens</button><p id="status">Waiting.</p><main id="views"></main><script type="module">'''+js+'''
document.querySelector('#verify').onclick=async()=>{try{
 const images={},names=new Set(['VICTORY','DRAW','SINGL_SCORE','VIC_WINNER','VIC_GOVER']);for(const c of fixture.cases)for(const a of c.art)names.add(a.name);
 await Promise.all([...names].map(name=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{images[name]=im;resolve();};im.onerror=reject;im.src=`browser/assets/${name}.png`;})));
 const compare=(a,b,label)=>{if(JSON.stringify(a)!==JSON.stringify(b))throw Error(label);};let count=0,voices=0;document.querySelector('#views').replaceChildren();
 for(const c of fixture.cases){const ids=c.kind==='score'?[c.ids[c.winner],...c.ids.filter((id,i)=>i!==c.winner)]:c.kind==='victory'?[c.ids[c.winner]]:c.ids,order=ids.map(id=>({id,slot:c.ids.indexOf(id)})),sequence=new ResultSequence({kind:c.kind,order,winnerId:c.kind==='draw'?null:c.ids[c.winner],seed:c.seed});
  const result={sequence,order,scores:c.kind==='score'?c.scores:[0,1,2,3]},canvas=document.createElement('canvas');canvas.width=640;canvas.height=480;const ctx=canvas.getContext('2d');
  for(const row of c.rows){if(sequence.step(row.elapsed,100000+row.elapsed))voices++;compare(sequence.seed,row.rng,'RNG');compare(sequence.nodes.map(s=>({name:s.name,flags:s.flags,last:s.last,frame:s.frame,rect:s.rect})),row.nodes,'native state');
   const calls=[],labels=[],record={clearRect(){},drawImage(im,...args){calls.push([Object.keys(images).find(name=>images[name]===im),...args]);},fillText(text,x,y){labels.push({text,position:[x,y],color:this.fillStyle});}};drawResult(record,images,result,row.elapsed);
   const expected=c.kind==='victory'?[['VICTORY',0,0],[row.banner,249,344]]:[[c.background[0],0,0]];
   row.nodes.forEach((n,i)=>{const [l,t,r,b]=n.rect,[x,y]=c.art.find(a=>a.name===n.name).position;expected.push([n.name,l,t,r-l,b-t,x,y,r-l,b-t]);});compare(calls,expected,'drawImage source/destination');compare(labels,c.texts.map(t=>({text:t.text,position:t.position,color:'#'+[t.foreground&255,(t.foreground>>>8)&255,(t.foreground>>>16)&255].map(x=>x.toString(16).padStart(2,'0')).join('')})),'native score labels');drawResult(ctx,images,result,row.elapsed);count++;
   if((c.kind==='draw'&&row.elapsed===c.period*150)||(c.kind!=='draw'&&[c.period*42,c.period*150].includes(row.elapsed))){const figure=document.createElement('figure'),copy=document.createElement('canvas');copy.width=640;copy.height=480;copy.getContext('2d').drawImage(canvas,0,0);const caption=document.createElement('figcaption');caption.textContent=`${c.kind} · species${c.ids[c.winner]} · ${row.elapsed}ms · ${sequence.voiceCount} voice requests`;figure.append(copy,caption);document.querySelector('#views').append(figure);}
  }
 }
 document.querySelector('#status').textContent=`PASS: ${count} original GUI frames, ${voices} voice requests and all source/destination drawing rectangles match. Canvas rendered every frame.`;
}catch(e){document.querySelector('#status').textContent=`FAILED: ${e.message}`;console.error(e);}};
</script>'''
(root/'outputs/RESULT_SCREEN_CHECK.html').write_text(html);print('Built outputs/RESULT_SCREEN_CHECK.html')
