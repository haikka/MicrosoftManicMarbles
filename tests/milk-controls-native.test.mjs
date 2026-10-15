import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {World} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-milk-controls.json',import.meta.url)));
test('1080 native milk control updates preserve launch gates, held expiry and full cooldown on release',()=>{
 for(const c of fixture.cases){
  const w=new World({arena:5,character:8}),p=w.players[0];w.elevators=[];for(const other of w.players)other.alive=other===p;
  Object.assign(p,{x:0,y:0,z:0});const starts=[];const offense=w.offense.bind(w);w.offense=a=>{starts.push(w.tick);return offense(a);};
  for(const r of c.rows){
   w.tick=r.tick;p.input={x:0,y:0,offense:r.held};w.updatePlayer(p);
   // Keep this control-window probe stationary and clear of arena edges;
   // separate native fixtures exercise real milk flight and impacts.
   for(const shot of w.projectiles)Object.assign(shot,{x:0,y:0,z:0x4ccc,dx:0,dy:0,dz:0,speed:0,pending:[0,0,0]});
   w.updateProjectiles();assert.equal(p.cool[2],r.counter,`${c.mode}/${r.tick} counter`);
   assert.equal(starts.includes(r.tick),r.started,`${c.mode}/${r.tick} launch`);
   assert.equal(w.projectiles.some(s=>s.kind==='milk'&&!s.removePending&&s.contactSolid!==false),r.active,`${c.mode}/${r.tick} active milk`);
  }
  assert.deepEqual(starts,c.launches,c.mode);
 }
});
