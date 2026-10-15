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
