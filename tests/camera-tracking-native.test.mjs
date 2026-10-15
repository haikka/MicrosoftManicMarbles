import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {nativeTrackCamera} from '../outputs/browser/camera.mjs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-camera-tracking.json',import.meta.url)));
test('1164 successive ordinary camera updates match unhooked native callbacks',()=>{
 for(const [n,c] of fixture.cases.entries()){let state=c.initial;for(const step of c.steps){const result=nativeTrackCamera(state,step.players,step.tick),{dirty,...pose}=result;assert.equal(dirty,step.dirty,`${n} ${step.tick} dirty`);assert.deepEqual(pose,step.result,`${n} ${step.tick}`);state=result;}}
});

test('World camera consumes cached pre-player vertices and refreshes them after movement',()=>{
 const w=new World({arena:8});w.tick=239;for(const p of w.players)p.alive=p.slot<2;Object.assign(w.players[0],{x:Q,y:Q});Object.assign(w.players[1],{x:2*Q,y:2*Q});w.cacheCameraVertices();const oldX=w.players[0].cameraVertex[0];
 const expected=nativeTrackCamera(w.camera,w.players.filter(p=>p.alive).map(p=>({position:p.cameraPosition,projected:p.cameraVertex})),240);w.aiInput=()=>({});w.updatePlayer=p=>{p.x+=2*Q;w.updatePlayerPresentation(p,0);};w.step();assert.deepEqual(w.camera,expected);assert.equal(w.players[0].cameraPosition[0],3*Q);assert.notEqual(w.players[0].cameraVertex[0],oldX);
});
test('native three-player camera can change stored X without refreshing its matrix',()=>{
 const c=fixture.cases.at(-1),step=c.steps[0],r=nativeTrackCamera(c.initial,step.players,step.tick);assert.equal(r.dirty,false);assert.notEqual(r.eye[0],c.initial.eye[0]);assert.deepEqual(r.matrix,c.initial.matrix);
});
