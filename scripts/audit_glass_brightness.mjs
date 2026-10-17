// Finite browser range audit after the default-game strong glass flash crash.
// Native execution separately proves the seed2973 idle brightness89 regression.
import fs from 'node:fs';import {World} from '../outputs/browser/simulation.mjs';
const cases=[];
function run(character,difficulty,seed,mode){
 const w=new World({arena:1,character,difficulty,seed,intro:true});let maximum=0,maxTick=0;
 for(let n=0;n<12000&&!w.finished;n++){
  const input=mode==='default-idle'?{}:mode==='CPU'?w.aiInput(w.players[0]):{x:Math.sign(Math.sin(n/37)),y:Math.sign(Math.cos(n/29)),charge:n%80<15,jump:n%60<7,offense:character===2||character===8?n%35<20:n%8===0,defense:n%100<15};w.step(input);
  for(const g of w.glassPanels)if(g.active&&g.visual.brightness>maximum){maximum=g.visual.brightness;maxTick=w.tick;}
 }cases.push({character,difficulty,seed,mode,max:maximum,maxTick});
}
for(const character of [0,2,5,8])for(const difficulty of ['easy','normal','hard'])for(const seed of [1996,213,712,2973])for(const mode of ['CPU','scripted'])run(character,difficulty,seed,mode);
for(const character of [0,2,5,8])run(character,'normal',2973,'default-idle');
const report={scope:'Targeted finite browser range audit after the strong-glass render crash. This is not an original-execution proof.',maximum:Math.max(...cases.map(c=>c.max)),scenarios:cases.length,cases};fs.writeFileSync('analysis/glass_brightness_range_audit.json',JSON.stringify(report,null,2)+'\n');console.log({scenarios:cases.length,maximum:report.maximum,aboveOriginalTail:cases.filter(c=>c.max>75)});
