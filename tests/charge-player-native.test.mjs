import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {World} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-charge-player.json',import.meta.url)));
test('192 complete native tracked-charge updates use the stored pre-contact heading',()=>{
 for(const c of fixture.cases){const w=new World({arena:5}),[p,target]=w.players;w.elevators=[];for(const a of w.players)a.alive=a===p||a===target;
  Object.assign(p,{x:0,y:0,z:0,heading:c.previous,input:{},aimTarget:target.slot,motion:{speed:c.speed,dir:{x:c.direction[0],y:c.direction[1],z:c.direction[2]}}});Object.assign(target,{x:c.target[0],y:c.target[1],z:c.target[2]});p.cool[0]=c.remaining;w.tick=1;w.updatePlayer(p);
  const {temporary,...expected}=c.result;assert.deepEqual({position:[p.x,p.y,p.z],speed:p.motion.speed,direction:Object.values(p.motion.dir),velocity:[p.vx,p.vy,p.vz],pending:Object.values(p.pending),remaining:p.cool[0],charging:p.chargeActive,heading:p.heading},expected,JSON.stringify(c));
 }
});
