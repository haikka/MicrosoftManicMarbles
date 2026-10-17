#!/usr/bin/env python3
"""Actual Canvas/Web Audio proof of the disclosed result presentation adjustment."""
from pathlib import Path
import re
root=Path(__file__).resolve().parents[1]
def inline(name):
    text=(root/'outputs/browser'/name).read_text()
    text=re.sub(r'^import .*?;\n','',text,flags=re.M)
    return re.sub(r'\bexport (?=(const|class|function)\b)','',text)
js='\n'.join(inline(n) for n in ['result-sequence.mjs','ui.mjs','audio.mjs'])
js=js.replace('fetch(`assets/${name}.wav`)','fetch(`browser/assets/${name}.wav`)')
html='''<!doctype html><meta charset="utf-8"><title>Result presentation adjustment</title>
<style>body{background:#181818;color:#eee;font:17px system-ui;margin:24px}canvas{width:640px;max-width:100%;image-rendering:pixelated}button{padding:12px}p{max-width:850px}</style>
<h1>Result screen: browser adjustment</h1><p>The original loop still runs, but the displayed banner changes once every three seconds and the winner voice plays once per screen. This is a deliberate browser adaptation, not recovered original timing.</p>
<button id="start">Run twelve-second Canvas and audio check</button><p id="status">Waiting.</p><canvas width="640" height="480"></canvas><script type="module">'''+js+'''
document.querySelector('#start').onclick=async()=>{try{
 document.querySelector('#start').disabled=true;
 const sound=new Sound();await sound.init();await sound.load(['WIGGLY_WIN_VOCAL']);if(sound.errors.length)throw Error(sound.errors.join(';'));
 const images={};await Promise.all(['VICTORY','VIC_WINNER','VIC_GOVER','H2_WIGS','VS_WIGS'].map(name=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{images[name]=im;resolve();};im.onerror=reject;im.src=`browser/assets/${name}.png`;})));
 const sequence=new ResultSequence({kind:'victory',order:[{id:0}],winnerId:0,seed:1996}),presentation=new ResultPresentation(sequence),result={sequence,presentation},ctx=document.querySelector('canvas').getContext('2d');
 let starts=0,previous='VIC_WINNER',transitions=0;const begin=performance.now();
 function frame(now){const elapsed=now-begin,voice=presentation.advance(elapsed);if(voice&&sound.playResultVoice(voice))starts++;if(presentation.banner!==previous){transitions++;previous=presentation.banner;}drawResult(ctx,images,result,elapsed);
 document.querySelector('#status').textContent=`${elapsed<12000?'Running':'PASS'}: ${Math.floor(elapsed)}ms · ${sequence.voiceCount} native voice requests · ${starts} audible starts · ${transitions} displayed banner changes.`;
 if(elapsed<12000)requestAnimationFrame(frame);else if(starts!==1||transitions!==4||sequence.voiceCount<2){document.querySelector('#status').textContent='FAILED: unexpected presentation/audio counts';} }
 requestAnimationFrame(frame);
}catch(e){document.querySelector('#status').textContent='FAILED: '+e.message;console.error(e);}};
</script>'''
(root/'outputs/RESULT_COMFORT_CHECK.html').write_text(html)
print('Built outputs/RESULT_COMFORT_CHECK.html')
