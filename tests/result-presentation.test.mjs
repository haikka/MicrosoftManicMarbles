import test from 'node:test';
import assert from 'node:assert/strict';
import {ResultSequence,ResultPresentation} from '../outputs/browser/result-sequence.mjs';

test('browser result comfort policy retains native state but suppresses repeat voices for every winner',()=>{
 for(const kind of ['score','victory'])for(const id of [0,2,5,8]){
  const options={kind,order:[id,...[0,2,5,8].filter(x=>x!==id)].map(id=>({id})),winnerId:id,seed:1996};
  const native=new ResultSequence(options),sequence=new ResultSequence(options),presentation=new ResultPresentation(sequence),heard=[],requested=[];
  for(let time=0;time<=120000;time+=51){const request=native.advance(time),voice=presentation.advance(time);if(request)requested.push(time);if(voice)heard.push(time);assert.deepEqual(sequence,native);assert.equal(presentation.banner,Math.floor(time/3000)%2?'VIC_GOVER':'VIC_WINNER');}
  assert.ok(requested.length>10);assert.deepEqual(heard,[requested[0]]);
 }
});
test('banner holds for three seconds, stalls do not burst audio and new screens admit their own entry voice',()=>{
 const make=()=>new ResultPresentation(new ResultSequence({kind:'victory',order:[{id:0}],winnerId:0}));
 const p=make();for(const [time,banner] of [[0,'VIC_WINNER'],[2999,'VIC_WINNER'],[3000,'VIC_GOVER'],[5999,'VIC_GOVER'],[6000,'VIC_WINNER']]){p.advance(time);assert.equal(p.banner,banner);}
 assert.equal(p.advance(1000000),null);assert.equal(make().advance(1000),'WIGGLY_WIN_VOCAL');
 const draw=new ResultPresentation(new ResultSequence({kind:'draw',order:[0,2,5,8].map(id=>({id}))}));for(let t=0;t<30000;t+=16)assert.equal(draw.advance(t),null);
});
