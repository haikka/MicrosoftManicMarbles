import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-forced-action-flags.json',import.meta.url)));
test('54 native forced fall/nuke callbacks preserve action flags, charge target and cooldowns',()=>{
 for(const c of fixture.cases){const w=new World(),p=w.players[0];Object.assign(p,{x:Q,y:0,z:Q,chargeHeld:!!(c.flags&0x40),chargeActive:!!(c.flags&0x80),aimTarget:c.flags&3,animationJump:!!(c.flags&0x100),milkActive:!!(c.flags&0x400)});p.cool=[12,23,34,45];
  if(c.path==='nuke')p.nukeEntryPending=true;else{p.falling=true;p.fallKind='edge';}
  for(const r of c.steps){w.updatePlayer(p);assert.equal(p.chargeHeld,!!(r.flags&0x40));assert.equal(p.chargeActive,!!(r.flags&0x80));assert.equal(p.aimTarget,r.flags&3);assert.equal(p.animationJump,!!(r.flags&0x100));assert.equal(p.milkActive,!!(r.flags&0x400));assert.deepEqual(p.cool,r.cool);}
 }
});
test('an unguided charge stops advertising a charge threat after its release update',()=>{
 const w=new World({arena:5}),p=w.players[0];w.elevators=[];for(const a of w.players)a.alive=a===p;
 p.input={x:1,charge:true};w.updatePlayer(p);p.input={x:1};w.updatePlayer(p);assert.equal(p.chargeActive,true);p.input={};w.updatePlayer(p);assert.equal(p.chargeActive,false);assert.ok(p.cool[0]>0);
});
