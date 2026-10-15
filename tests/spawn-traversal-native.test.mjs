import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeSpawnDeferred,nativePassiveEffect} from '../outputs/browser/ability-physics.mjs';
import {World,CHARACTERS} from '../outputs/browser/simulation.mjs';
const read=name=>JSON.parse(fs.readFileSync(new URL(`./fixtures/${name}.json`,import.meta.url)));
test('72 original spawning manager traversals verify the cached-next delay',()=>{
 for(const c of read('native-spawn-traversal').cases){assert.equal(nativeSpawnDeferred(c.spawner,3,c.existing200>0),!c.result.first.includes(100));assert.ok(c.result.second.includes(100));}
});
test('50 original scream-wave and milk-attachment callbacks verify retained priority200 lifetimes',()=>{
 for(const c of read('native-passive-effects').cases){let value=c.initial;for(const expected of c.steps){const actual=nativePassiveEffect(c.kind,value,c.targetPresent);assert.deepEqual(actual,expected);value=actual.value;}}
});
test('36 actual player/offense constructor/manager runs match live birth position, normalization and first flight',()=>{
 for(const c of read('native-live-attack-spawn').cases){const w=new World({arena:5});w.elevators=[];w.rand=()=>0;
  // This native fixture supplies a synthetic contact layout, not an arena descriptor.
  for(const p of w.players){const [x,y]=[[-3,-3],[3,3],[3,-3],[-3,3]][p.slot];p.x=x*65536;p.y=y*65536;p.id=c.species[p.slot];p.spec=CHARACTERS.find(s=>s.id===p.id);}
  for(let n=0;n<c.existing200;n++)w.passiveEffects.push({objectId:w.nextObjectId++,type:'screamWave',value:0x51e,readyTick:0});
  w.aiInput=p=>p.slot===c.attacker?{x:1,offense:true}:{};w.step(c.attacker===0?{x:1,offense:true}:{});
  const shot=w.projectiles[0];assert.ok(shot,JSON.stringify(c));assert.deepEqual({age:shot.age,position:[shot.x,shot.y,shot.z],direction:[shot.dx,shot.dy,shot.dz??0],speed:shot.speed,pending:shot.pending},c.result,JSON.stringify(c));
 }
});
