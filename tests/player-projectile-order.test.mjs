import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-player-projectile-order.json',import.meta.url)));
test('108 real manager/player/projectile updates match pre-movement hits, delayed force consumption and stopped hit flight',()=>{
 for(const c of fixture.cases){
  const w=new World({arena:5,character:{spit:0,milk:8,bubble:5}[c.kind]});w.elevators=[];const creator=w.players[0],target=w.players.find(p=>p.id===2);
  for(const p of w.players)p.alive=p===creator||p===target;
  Object.assign(creator,{x:-4*Q,y:0,z:0,input:{}});Object.assign(target,{x:0,y:0,z:0,input:{},motion:{speed:c.targetMoving?3000:0,dir:{x:Q,y:0,z:0}}});
  w.offense(creator);const shot=w.projectiles[0];Object.assign(shot,{x:c.offset,y:0,z:0,dx:Q,dy:0,dz:0,speed:0x5000,pending:[0,0,0],angle:0,removePending:c.marked});
  w.tick=2;w.frameRandom=0;w.updatePlayer(creator);w.updatePlayer(target);w.updateEffects();
  assert.equal(!!target.captured,c.result.captured,JSON.stringify(c));
  assert.deepEqual([target.x,target.y,target.z],c.result.targetPosition,JSON.stringify(c));assert.deepEqual(Object.values(target.pending),c.result.targetPending,JSON.stringify(c));assert.deepEqual([shot.x,shot.y,shot.z],c.result.projectilePosition,JSON.stringify(c));assert.equal(shot.hitTarget??-1,c.result.projectileTarget===1?target.slot:c.result.projectileTarget,JSON.stringify(c));
  if(c.second){w.tick=3;w.updatePlayer(creator);w.updatePlayer(target);w.updateEffects();assert.deepEqual([target.x,target.y,target.z],c.second.targetPosition,JSON.stringify(c));assert.deepEqual(Object.values(target.pending),c.second.targetPending,JSON.stringify(c));if(target.captured)assert.equal(90-target.captured.time,c.second.age);}
 }
});
test('deletion-marked spit remains contact-enabled for later player walks, unlike milk and bubble',()=>{
 for(const kind of ['spit','milk','bubble']){
  const w=new World({arena:5,character:{spit:0,milk:8,bubble:5}[kind]}),[creator,a,b]=w.players;
  for(const p of w.players)Object.assign(p,{x:0,y:0,z:0,pending:{x:0,y:0,z:0}});creator.x=-4*Q;
  w.offense(creator);const shot=w.projectiles[0];Object.assign(shot,{x:0,y:0,z:0});w.projectileContacts(a);w.projectileContacts(b);
  assert.equal(b.lastImpact?.kind===kind,kind==='spit');assert.equal(shot.contactSolid!==false,kind==='spit');
 }
});
test('forced-fall player callbacks do not initiate a new projectile contact walk',()=>{
 const w=new World({arena:5,character:0}),[creator,target]=w.players;w.elevators=[];for(const p of w.players)p.alive=p===creator||p===target;
 Object.assign(creator,{x:-4*Q,y:0,z:0});Object.assign(target,{x:0,y:0,z:0,falling:true,fallKind:'edge',input:{}});w.offense(creator);Object.assign(w.projectiles[0],{x:0,y:0,z:0});w.updatePlayer(target);assert.equal(target.lastImpact,undefined);assert.equal(w.projectiles[0].hit,undefined);
});
