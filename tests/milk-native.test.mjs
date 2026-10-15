import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeProjectileFrame} from '../outputs/browser/ability-physics.mjs';
import {nativeMilkMotion,nativeMilkTracking} from '../outputs/browser/projectile-physics.mjs';
import {nativeBoundaryMask} from '../outputs/browser/perimeter-physics.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-milk-flight.json',import.meta.url)));
test('240 complete native milk callbacks: motion, normalized speed, raw-mesh tracking, vertical target force and arena removal',()=>{
 for(const c of fixture.cases){
  const {frame,...expected}=c.result;assert.equal(frame,nativeProjectileFrame('milk',(c.age??0)+1));const motion=nativeMilkMotion(c.actor),track=nativeMilkTracking(motion,c.angle,c.targetSlot>=0?{position:c.target,pending:c.targetPending}:null,c.tick);
  assert.deepEqual({temporary:[0,0,0],...motion,direction:track.direction,angle:track.angle,remove:!c.held||!!(nativeBoundaryMask(c.arena,...motion.position.slice(0,2),0xe666)&255),targetPending:c.targetSlot>=0?track.targetPending:c.targetPending},expected,JSON.stringify(c));
 }
});
import {World,Q} from '../outputs/browser/simulation.mjs';
const hits=JSON.parse(fs.readFileSync(new URL('./fixtures/native-projectile-hits.json',import.meta.url)));
test('360 original spit/milk/bubble impact callbacks agree with live browser contacts and overwrite pending XY',()=>{
 for(const c of hits.cases){
  const w=new World({arena:5,character:{milk:8,spit:0,bubble:5}[c.kind]}),[creator,target]=w.players;w.elevators=[];
  for(const p of w.players)p.alive=false;creator.alive=target.alive=true;Object.assign(creator,{x:3*Q,y:3*Q,z:0,aim:0,input:{offense:true}});creator.cool[2]=100;Object.assign(target,{x:0,y:0,z:0,radius:0xe666/2,pending:{x:c.pending[0],y:c.pending[1],z:c.pending[2]},falling:true,defTime:0});
  w.offense(creator);const shot=w.projectiles[0];Object.assign(shot,{x:c.position[0],y:c.position[1],z:c.position[2],dx:Q,dy:0,dz:0,speed:0,vz:0,pending:[0,0,0],angle:c.angle,force:c.force,target:-1});creator.alive=c.creatorPresent;w.events=[];w.tick=2;w.projectileContact(shot,target);assert.deepEqual(w.events.filter(e=>e.type==='sound'),c.result.soundIds);
  assert.deepEqual([target.pending.x,target.pending.y,target.pending.z],c.result.pending,JSON.stringify(c));assert.equal(shot.hitTarget===target.slot,c.result.hit,JSON.stringify(c));assert.equal(shot.contactSolid!==false,c.result.solid);assert.equal(!!shot.hit&&shot.kind==='spit',c.result.remove);
 }
});
test('milk tracking applies target gravity quarter only on odd ticks, including held-release final callback',()=>{
 const w=new World({arena:5,character:8}),[creator,target]=w.players;w.elevators=[];for(const p of w.players){p.x=6*Q;p.y=-6*Q;}Object.assign(creator,{x:-4*Q,y:3*Q,z:Q,input:{offense:true},aim:0,aimTarget:target.slot});Object.assign(target,{x:4*Q,y:3*Q,z:0,pending:{x:11,y:22,z:33}});creator.cool[2]=100;w.offense(creator);w.tick=2;w.updateProjectiles();assert.equal(target.pending.z,33);creator.input.offense=false;w.tick=3;w.updateProjectiles();assert.deepEqual(target.pending,{x:11,y:22,z:33-606});assert.equal(w.projectiles.length,1);assert.equal(w.projectiles[0].removePending,true);w.updateProjectiles();assert.equal(w.projectiles.length,0);
});
