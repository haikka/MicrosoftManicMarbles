import test from 'node:test';import assert from 'node:assert/strict';import {World} from '../outputs/browser/simulation.mjs';
test('default neutral keyboard bubble remains available; original-control replay rejects neutral bubble as 0x418c50 does',()=>{
 for(const keyboardAssistance of [true,false]){const w=new World({arena:5,character:5,keyboardAssistance});w.aiInput=()=>({});w.step({offense:true});assert.equal(w.players[0].cool[2],keyboardAssistance?170:0);assert.equal(w.projectiles.some(p=>p.creator===0&&p.kind==='bubble'),keyboardAssistance);}
});
test('original-control replay retains neutral charge sentinel and milk zero-heading fallback',()=>{
 const w=new World({character:8,keyboardAssistance:false}),p=w.players[0];w.aimAt(p,{},'charge');assert.equal(p.aimRaw,-65536);w.aimAt(p,{},'offense');assert.equal(p.aimRaw,0);assert.equal(p.aimFound,false);
});
