import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {World} from '../outputs/browser/simulation.mjs';import {Renderer} from '../outputs/browser/render.mjs';
const f=JSON.parse(fs.readFileSync(new URL('./fixtures/native-bubble-flight-projection.json',import.meta.url)));
test('216 original bubble flight callbacks preserve native rectangle caching before floor Z is written',()=>{
 let cachedAboveFloor=0;assert.equal(f.cases.length,96);
 for(const c of f.cases){const w=new World({arena:5,character:5});w.elevators=[];w.camera.matrix=c.matrix;const a=c.actor,shot={kind:'bubble',creator:0,owner:0,target:-1,angle:c.angle,age:c.age,radius:0x9999/2,x:a.position[0],y:a.position[1],z:a.position[2],dx:a.direction[0],dy:a.direction[1],dz:a.direction[2],speed:a.speed,pending:[...a.pending],life:61-c.age};w.projectiles=[shot];let cached;
  for(const r of c.steps){w.tick=r.tick;w.frameRandom=r.frameRandom;w.updateProjectiles([shot]);if(r.quad)cached=r.quad;assert.deepEqual([shot.x,shot.y,shot.z],r.position);assert.equal(shot.age,r.age);assert.equal(!!shot.removePending,r.remove);assert.deepEqual(shot.visualQuad,cached,JSON.stringify({position:a.position,tick:r.tick}));if(r.projectedPosition&&r.projectedPosition[2]!==r.position[2])cachedAboveFloor++;}
 }assert.ok(cachedAboveFloor>30,'native fixture exercises projection/floor write ordering');
});
test('flying bubble uses cached native atlas frame55 and sine raster; birth without a rectangle stays invisible',()=>{
 const w=new World({character:5}),renderer=new Renderer({getContext:()=>({})},{}),calls=[];renderer.primarySprite=(...args)=>calls.push(args);const shot={kind:'bubble',creator:0,age:0};renderer.projectile(shot,w);assert.equal(calls.length,0);shot.visualQuad=[[10,20],[30,20],[30,0],[10,0]];renderer.projectile(shot,w);assert.equal(calls.length,1);assert.equal(calls[0][0].id,5);assert.equal(calls[0][2],55);assert.deepEqual(calls[0][3],shot.visualQuad);assert.equal(calls[0][4],true);
});
