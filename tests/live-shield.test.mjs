import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-live-shield.json',import.meta.url)));
test('32 actual shield constructor/contact walks: inactive sensor leaves ordinary spit/milk body contacts',()=>{
 for(const c of fixture.cases){
  const w=new World({arena:5,character:c.kind==='milk'?8:0});w.elevators=[];
  for(const p of w.players)p.alive=false;
  const creator=w.players[0],target=w.players.find(p=>p.id===5);
  Object.assign(creator,{alive:true,x:-4*Q,y:0,z:0,input:{offense:true}});creator.cool[2]=100;
  Object.assign(target,{alive:true,x:0,y:0,z:0,radius:0xcf5c/2,defTime:c.active?20:0});
  w.offense(creator);const shot=w.projectiles[0];Object.assign(shot,{x:c.distance,y:0,z:0,dx:-Q,dy:0,dz:0,speed:0x5000,pending:[0,0,0],angle:0x800000,force:23592,target:-1});
  w.tick=2;w.projectileContacts(target);
  assert.equal(target.lastImpact?.kind===c.kind,c.result.hit,JSON.stringify(c));
  assert.deepEqual([target.pending.x,target.pending.y,target.pending.z],c.result.pending,JSON.stringify(c));
  assert.deepEqual([shot.dx,shot.dy,shot.dz].map(Math.sign),c.result.projectileDirection.map(Math.sign),JSON.stringify(c));
  if(c.active)assert.equal(c.result.shieldFlags,0);
 }
});
