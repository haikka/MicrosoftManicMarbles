import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-forced-enlarge.json',import.meta.url)));
test('144 actual fall/nuke callbacks continue enlargement with frozen action counters',()=>{
 for(const c of fixture.cases){const w=new World({character:2}),p=w.players[0];Object.assign(p,{x:Q,y:0,z:2*Q,radius:c.diameter/2,enlarging:c.active,defTime:0,falling:true,fallKind:c.path==='fall'?'edge':'nuke'});p.cool[3]=c.counter;
  if(c.path==='nuke'){p.nukeSolid=true;p.nukeFrameBase=0;p.nukeMotion={position:[p.x,p.y,p.z],speed:0xa147,direction:[Q,Q,0x3333],temporary:[0,0,0],pending:[0,0,0]};}
  for(const r of c.steps){w.updatePlayer(p);assert.deepEqual({diameter:p.radius*2,active:p.enlarging,counter:p.cool[3]},r,JSON.stringify(c));}
 }
});
test('eliminated owners cannot supply lingering projectile force or an active bubble capture',()=>{
 for(const id of [0,5,8]){const w=new World({character:id}),[creator,target]=w.players;Object.assign(creator,{x:-4*Q,y:0,z:0});Object.assign(target,{x:0,y:0,z:0});w.offense(creator);const shot=w.projectiles[0];Object.assign(shot,{x:0,y:0,z:0});creator.alive=false;w.projectileContacts(target);assert.deepEqual(target.pending,{x:0,y:0,z:0});assert.equal(target.captured,null);w.updateEffects();assert.equal(w.projectiles.length,0);}
});
