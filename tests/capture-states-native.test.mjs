import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-capture-states.json',import.meta.url)));
test('432 actual manager updates match captures across ordinary motion, forced fall, nuke, expiry and owner removal',()=>{
 for(const c of fixture.cases){
  const w=new World({arena:5,character:5}),owner=w.players[0],target=w.players.find(p=>p.id===0);w.elevators=[];w.rand=()=>0;for(const p of w.players)p.alive=p===owner||p===target;
  Object.assign(owner,{x:-4*Q,y:0,z:0,input:{x:c.ownerX}});Object.assign(target,{x:0,y:0,z:c.z,input:{},motion:{speed:c.path==='normal'&&c.z?10000:0,dir:{x:0,y:0,z:c.path==='normal'&&c.z?Q:0}}});
  const capture=w.capturePlayer(target,owner.slot,c.age);capture.readyTick=-1;
  if(c.path==='fall'||c.path==='fallNuke'){target.falling=true;target.fallKind='edge';}
  if(c.path==='nuke'){for(const p of [owner,target])w.enterNukePlayer(p);}
  if(c.path==='nukePending'){w.nukeObject={x:0,y:0,z:0,amplitude:0x11a9};w.updateNuke();assert.equal(target.captured,capture);}
  for(const [tick,r] of c.steps.entries()){
   w.tick=tick;if(c.path==='fallNuke'&&tick===2){owner.nukeEntryPending=target.nukeEntryPending=true;}if(c.removeOwner&&tick===2)owner.alive=false;if(owner.alive)w.updatePlayer(owner);w.updatePlayer(target);w.updateEffects();
   const actual={position:[target.x,target.y,target.z],speed:target.motion.speed,direction:Object.values(target.motion.dir),velocity:[target.vx,target.vy,target.vz],pending:Object.values(target.pending),captureAge:90-capture.time,capturePresent:w.captures.includes(capture),captureRemoving:!!capture.removePending,captureActive:!!target.captureWarp};
   const {temporary,...expected}=r;assert.deepEqual(actual,expected,JSON.stringify({path:c.path,z:c.z,ownerX:c.ownerX,age:c.age,removeOwner:c.removeOwner,tick}));
  }
 }
});
