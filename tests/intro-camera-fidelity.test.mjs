import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {nativeIntroStart,nativeIntroCamera} from '../outputs/browser/intro-camera.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-intro-camera.json',import.meta.url)));
test('original first-round human-only camera tour, voice requests, settling and control gate match every callback',()=>{
 assert.equal(fixture.cases.length,21);for(const c of fixture.cases){let state=nativeIntroStart(c.humans,c.roundCount);const players=c.positions.map(([x,y,z],slot)=>({x,y,z,id:[0,2,5,8][slot]})),voices=[];
  assert.equal(state.stage==='play',c.rows.length===0);if(c.roundCount>0){assert.deepEqual(state.camera.eye,c.initial.eye);assert.deepEqual(state.camera.target,c.initial.target);assert.deepEqual(state.camera.matrix,c.initial.matrix);}
  for(const r of c.rows){state=nativeIntroCamera(state,players);assert.deepEqual({mode:state.mode,current:state.current,next:state.next},{mode:r.mode,current:r.current,next:r.next});assert.equal(state.stage!=='tour',r.controlsEnabled);assert.deepEqual(state.camera.eye,r.camera.eye,`eye arena${c.arena} humans${c.humans} tick${r.tick}`);assert.deepEqual(state.camera.target,r.camera.target);assert.deepEqual(state.camera.matrix,r.camera.matrix,`arena${c.arena} humans${c.humans} tick${r.tick}`);for(const v of state.voices)voices.push({tick:r.tick,...v});}
  assert.equal(state.stage,'play');assert.deepEqual(voices,c.voices);
 }
});

import {World,CHARACTER_IDS} from '../outputs/browser/simulation.mjs';
test('live first-round intro polls CPUs while suppressing movement, actions and counter updates until native unlock',()=>{
 for(const arena of [1,5,8])for(const character of CHARACTER_IDS){const w=new World({arena,character,intro:true}),initial=w.players.map(p=>[p.x,p.y,p.z]),seed=w.seed,voice=[];w.players[0].cool=[5,6,7,8];
  for(let tick=1;tick<=55;tick++){w.step({x:1,y:1,jump:true,charge:true,offense:true,defense:true});assert.equal(w.controlsEnabled,false);assert.deepEqual(w.players.map(p=>[p.x,p.y,p.z]),initial);assert.deepEqual(w.players[0].cool,[5,6,7,8]);assert.equal(w.projectiles.length,0);voice.push(...w.events.filter(e=>e.type==='introVoice'));}
  assert.notEqual(w.seed,seed);assert.ok(w.players.slice(1).some(p=>p.ai.navigation.state!==1));assert.deepEqual(voice,[{type:'introVoice',name:{0:'WIGGLY_VOCAL',2:'SHRECK_VOCAL',5:'BERTHA_VOCAL',8:'BESSIE_VOCAL'}[character]}]);
  w.step({x:1});assert.equal(w.controlsEnabled,true);assert.equal(w.intro.stage,'settle');assert.deepEqual(w.players[0].cool,[4,5,6,7]);assert.ok(w.players[0].vx>0);assert.ok(w.events.some(e=>e.type==='introVoice'&&e.name===null));
 }
});
test('later rounds skip introductions and accept controls immediately',()=>{for(const roundCount of [1,2,5]){const w=new World({intro:true,roundCount});assert.equal(w.intro.stage,'play');const x=w.players[0].x;w.step({x:1});assert.ok(w.players[0].x>x);assert.ok(!w.events.some(e=>e.type==='introVoice'));}});
