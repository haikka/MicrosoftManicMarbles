import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {nativeAIDistance,nativeSteering,nativeTargetChoice,nativeChargeDecision,nativeOffenseDecision,nativeChargeStart,nativeOffenseStart} from '../outputs/browser/native-ai.mjs';
const evidence=JSON.parse(fs.readFileSync(new URL('./fixtures/native-ai-controls.json',import.meta.url)));
test('240 steering and braking masks match original x86, including hazard adjustment and cadence flags',()=>{for(const c of evidence.steering)assert.equal(nativeSteering(c.actor,c.goal,c.flags,c.tick),c.mask,JSON.stringify(c));});
test('288 target selections match native live-slot, random, nearest and mode-one fallback rules',()=>{for(const c of evidence.targets)assert.equal(nativeTargetChoice(c.slot,c.mode,c.live,c.current,c.random,c.distances),c.result,JSON.stringify(c));});
test('50 charge/offense input masks and completion decisions match native routines',()=>{for(const c of evidence.controls){const r=c.kind==='charge'?nativeChargeDecision(c.actor,c.target,c.tick,c.deadline):nativeOffenseDecision(c.actor,c.target,c.remaining,c.reset,c.window,c.tick);assert.deepEqual(r,{mask:c.mask,result:c.result},JSON.stringify(c));}});

import {World,Q} from '../outputs/browser/simulation.mjs';
function duel(){const w=new World({arena:8,character:2}),p=w.players[1],t=w.players[0];w.players.slice(2).forEach(a=>a.alive=false);p.x=0;p.y=5*Q;t.x=Q;t.y=5*Q;p.ai.target=0;p.ai.until=1000;p.ai.navigation={state:0x200,index:0,target:0,goal:[0,0],deadline:1000};w.rand=()=>0;return {w,p,t};}
test('CPU cannot begin charge/offense/jump while another action counter remains busy',()=>{const {w,p,t}=duel();t.x=3*Q;p.cool[3]=1;const i=w.aiInput(p);assert.equal(i.charge,false);assert.equal(i.offense,false);assert.equal(i.jump,false);});
test('CPU offense stays held through its recovered window instead of random rapid taps',()=>{const {w,p}=duel();const started=w.aiInput(p);assert.equal(started.offense,true);assert.equal(started.x,1);p.cool[2]=42;for(let counter=42;counter>2;counter--){p.cool[2]=counter;w.tick++;assert.equal(w.aiInput(p).offense,true);}p.cool[2]=2;assert.equal(w.aiInput(p).offense,false);assert.equal(p.ai.navigation.state,0x10);});
test('CPU charge uses frame-random hold deadline and finishes at that deadline',()=>{const {w,p,t}=duel();t.x=3*Q;w.frameRandom=15;w.rand=()=>255;assert.equal(w.aiInput(p).charge,false);assert.equal(p.ai.navigation.deadline,25);w.tick=1;assert.equal(w.aiInput(p).charge,true);w.tick=24;assert.equal(w.aiInput(p).charge,true);w.tick=25;assert.equal(w.aiInput(p).charge,false);});
test('an airborne target ends charge selection with the original held-input decision',()=>{const {w,p,t}=duel();p.ai.navigation.state=0x40;p.ai.navigation.deadline=20;t.z=Q;assert.equal(w.aiInput(p).charge,true);assert.equal(p.ai.navigation.state,0x200);assert.equal(w.aiInput(p).charge,false);});
test('loss of an offensive target releases attack rather than continuing against a new target',()=>{const {w,p,t}=duel();p.ai.navigation.state=0x8000;p.offTime=20;p.cool[2]=42;t.alive=false;w.players[2].alive=true;w.players[2].x=Q;w.players[2].y=5*Q;const i=w.aiInput(p);assert.equal(i.offense,false);assert.equal(p.ai.navigation.state,0x10);});

test("128 AI distance-table calculations match original fixed-point square-root results",()=>{for(const c of evidence.distances)assert.equal(nativeAIDistance(c.a,c.b),c.result);});

test("160 charge-entry cases match the native all-counter gate and random hold deadline",()=>{for(const c of evidence.starts){const r=nativeChargeStart(c.cool,c.tick,c.random);assert.equal(r?.state??1,c.state);assert.equal(r?.deadline??77,c.deadline);}});

test("20 offensive entry cases match native all-counter gating and OR-preserved steering",()=>{for(const c of evidence.offStarts){const r=nativeOffenseStart(c.cool,c.mask);assert.equal(r?.state??1,c.state);assert.equal(r?.mask??c.mask,c.resultMask);}});
