import test from 'node:test';
import assert from 'node:assert/strict';
import {RoundOutro} from '../outputs/browser/presentation.mjs';
test('round outro holds the field, fades, and completes exactly once',()=>{const outro=new RoundOutro();assert.equal(outro.advance(1199),false);assert.equal(outro.opacity,0);assert.equal(outro.advance(176),false);assert.equal(outro.opacity,.5);assert.equal(outro.advance(175),true);assert.equal(outro.opacity,1);assert.equal(outro.advance(5000),false);});
test('hidden pages and open dialogs do not consume the round outro',()=>{const outro=new RoundOutro();outro.advance(500);assert.equal(outro.advance(10000,true),false);assert.equal(outro.elapsed,500);assert.equal(outro.advance(1050),true);});

test('native winner outro continues presentation at fixed cadence and completes once',async()=>{
 const {WinnerOutro}=await import('../outputs/browser/presentation.mjs'),{World}=await import('../outputs/browser/simulation.mjs'),w=new World({arena:8});w.tick=240;w.finished=true;w.winner=0;for(const p of w.players)p.alive=p.slot===0;const p=w.players[0],oldX=p.x,oldY=p.y,outro=new WinnerOutro(w,36);assert.equal(outro.opacity,0);assert.equal(outro.advance(1000,true),false);assert.equal(outro.updates,0);
 let completions=0;for(let i=0;i<1000;i++){if(outro.advance(1000/36))completions++;if(outro.done)break;}assert.equal(completions,1);assert(outro.sequence.bitmapVisible);assert.equal(outro.sequence.animationFrame,33);assert.equal(outro.advance(5000),false);assert.equal(p.x,oldX);assert.equal(p.y,oldY);assert(p.z>25*65536);assert.equal(w.winner,0);assert.equal(w.finished,true);assert.deepEqual(p.cool,[0,0,0,0]);
});
test('winner presentation duration preserves native sampled clock gates at 30/36/60Hz',async()=>{
 const {WinnerOutro}=await import('../outputs/browser/presentation.mjs'),{World}=await import('../outputs/browser/simulation.mjs');for(const hz of [30,36,60]){const w=new World({arena:8,character:2});w.finished=true;w.winner=0;w.tick=240;const outro=new WinnerOutro(w,hz);let holdStart=null;for(let frame=0;frame<2000&&!outro.done;frame++){outro.advance(1000/hz);if(outro.sequence.stage==='hold'&&holdStart===null)holdStart=outro.elapsed;}assert(outro.done);assert(outro.elapsed-holdStart>3000-1e-6);assert(outro.elapsed-holdStart<=3000+1000/hz+1);}
});

test('winner adapter adds no extra spinning delay to the native handoff fixtures at 36Hz',async()=>{
 const fs=await import('node:fs'),{WinnerOutro}=await import('../outputs/browser/presentation.mjs');
 const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-winner-sequence.json',import.meta.url)));
 for(const c of fixture.cases.filter(c=>c.mode==='handoff')){
  const p={id:c.species,x:c.initialPosition[0],y:c.initialPosition[1],z:c.initialPosition[2],meshDiameter:c.meshDiameter,phase:c.initialPhase,cameraVertex:c.initialProjected,cool:[0,0,0,0]};
  const world={players:[p],winner:0,camera:c.initialCamera,tick:c.initialTick-1},outro=new WinnerOutro(world,36);outro.clockBase=5000;
  let frame=0,spinningUpdates=0;
  while(!outro.done&&frame++<1000){const old=outro.updates,stage=outro.sequence.stage;outro.advance(1000/60);if(['rise','depart','place'].includes(stage))spinningUpdates+=outro.updates-old;if(outro.updates>0)assert.equal(p.visual.flags,c.rows[outro.updates-1].spriteFlags);}
  assert.equal(outro.updates,c.rows.length,`${c.species}/${c.scenario} native completion update`);
  assert.equal(spinningUpdates,c.rows.filter(r=>['rise','depart','place'].includes(r.stage)).length,`${c.species}/${c.scenario} spinning updates`);
  assert.ok(outro.elapsed-c.rows.length*1000/36<1000/60+1e-6);
 }
});

test('winner action flags release retained milk even while the raw attack input remains held',async()=>{const {World}=await import('../outputs/browser/simulation.mjs'),{WinnerOutro}=await import('../outputs/browser/presentation.mjs');const w=new World({arena:1,character:8,intro:false});for(const p of w.players)p.alive=p.slot===0;const p=w.players[0];p.input.offense=true;p.aim=0;p.aimRaw=0;p.aimTarget=-1;w.offense(p);w.finished=true;w.winner=0;const outro=new WinnerOutro(w,36);outro.advance(1000/36,false,{offense:true});assert.ok(w.projectiles.every(s=>s.removePending||s.deleted));assert.equal(p.input.offense,true);assert.equal(p.offTime,0);});
test('winner sound events survive batched updates and drain exactly once',async()=>{const {World}=await import('../outputs/browser/simulation.mjs'),{WinnerOutro}=await import('../outputs/browser/presentation.mjs');const w=new World({arena:5,intro:false});for(const p of w.players)p.alive=p.slot===0;w.finished=true;w.winner=0;const finish=w.endWinnerFrame.bind(w);w.endWinnerFrame=()=>{finish();w.events.push({type:'sound',name:'test-arena-cue'});};const outro=new WinnerOutro(w,36);outro.advance(3*1000/36);assert.equal(outro.drainEvents().filter(e=>e.name==='test-arena-cue').length,3);assert.deepEqual(outro.drainEvents(),[]);});
