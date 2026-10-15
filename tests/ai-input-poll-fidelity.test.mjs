import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {isDeepStrictEqual} from 'node:util';import {World,CHARACTERS} from '../outputs/browser/simulation.mjs';import {nativeDeadCPUInput,nativeMaskInput} from '../outputs/browser/native-ai.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-ai-input-poll.json',import.meta.url))),failures=[];let checked=0;
const mask=i=>(i.x<0?0x400:i.x>0?0x800:0)|(i.y<0?0x100:i.y>0?0x200:0)|(i.charge?1:0)|(i.jump?2:0)|(i.offense?4:0)|(i.defense?32:0);
test('1040 complete native CPU polls match decisions, context, duel state and every CRT random draw',()=>{
assert.equal(fixture.cases.length,1040);
for(const [n,c] of fixture.cases.entries()){
 assert.equal(c.fault,null,`native fixture ${n} must return without a fault`);const w=new World({arena:c.arena});w.tick=c.tick;w.seed=c.seed;w.frameRandom=c.frameRandom;w.aiDuel={...c.duel};w.aiHazardObjects=structuredClone(c.objects);
 for(const [slot,a] of c.actors.entries()){const p=w.players[slot];Object.assign(p,{id:a.species,spec:CHARACTERS.find(s=>s.id===a.species),alive:a.alive,x:a.position[0],y:a.position[1],z:a.position[2],forcedFloor:0,vx:a.velocity[0],vy:a.velocity[1],cool:[...a.cool],motion:{speed:a.speed,dir:{x:65536,y:0,z:0}},chargeActive:a.charging,aimTarget:a.target,deadCPU:{...a.deadCPU},input:nativeMaskInput(a.inputMask),ai:{skill:a.skill,navigation:structuredClone(a.navigation),hazard:structuredClone(a.hazard)}});}
 const rng=[],original=w.rand.bind(w);let slot=0;w.rand=()=>{const value=original();rng.push({slot,value,seed:w.seed});return value;};w.updateAIHazards();
 for(slot=1;slot<4;slot++){const p=w.players[slot];if(p.alive)p.input=w.nativeAIInput(p);else{const r=nativeDeadCPUInput(p.deadCPU,c.tick,c.frameRandom,()=>w.rand());p.deadCPU=r.context;p.input=nativeMaskInput(r.mask);}}
 const after=w.players.map(p=>({mask:mask(p.input),changed:mask(p.input)^c.actors[p.slot].inputMask,navigation:{state:p.ai.navigation.state,index:p.ai.navigation.index,target:p.ai.navigation.target,goal:p.ai.navigation.goal,deadline:p.ai.navigation.deadline},skill:p.ai.skill,hazard:p.ai.hazard,deadCPU:p.deadCPU}));
 const expectedRng=c.randomCalls.map(({slot,value,seed})=>({slot,value,seed}));for(const [key,a,b] of [['after',after,c.after],['duel',w.aiDuel,c.afterDuel],['rng',rng,expectedRng],['seed',w.seed,c.afterSeed]])if(!isDeepStrictEqual(a,b))failures.push({n,key,actual:a,expected:b});checked++;
}
assert.equal(checked,1040);assert.deepEqual(failures,[]);
});
