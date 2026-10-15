import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {nativeSpriteDisplayRect} from '../outputs/browser/camera.mjs';
import {World} from '../outputs/browser/simulation.mjs';
const controls=JSON.parse(fs.readFileSync(new URL('./fixtures/native-player-controls.json',import.meta.url))),raster=JSON.parse(fs.readFileSync(new URL('./fixtures/native-sprite-raster-scale.json',import.meta.url)));
test('64 unhooked native sprite raster bounds verify scale, foot anchor and final row',()=>{
 for(const c of raster.cases){const rect=nativeSpriteDisplayRect(c.quad,c);assert.deepEqual(rect,c.displayBounds);assert.equal(rect[2]*rect[3],c.pixelCount);}
});
test('primary quad, deformation and mesh size match 2041 full native player updates',()=>{
 for(const c of controls.cases){const w=new World({arena:5,character:c.species}),p=w.players[0];w.elevators=[];for(const a of w.players)a.alive=a===p;Object.assign(p,{x:0,y:0,z:c.initialZ});p.cool[0]=c.initialCharge;
  for(const [tick,r] of c.rows.entries()){p.input={...r.input};w.updatePlayer(p);assert.deepEqual(p.visual,{scale:r.visual.scale,scaled:r.visual.scaled,quad:r.visual.quad},JSON.stringify({species:c.species,mode:c.mode,z:c.initialZ,tick}));assert.equal(p.flatten?.meshDiameter??p.meshDiameter,r.visual.meshDiameter);}
 }
});

const forced=JSON.parse(fs.readFileSync(new URL('./fixtures/native-forced-sprite-deformation.json',import.meta.url)));
test('384 original forced fall/nuke updates preserve sprite deformation and sizing order',()=>{
 for(const c of forced.cases){const w=new World({arena:5,character:c.species}),p=w.players[0];Object.assign(p,{x:65536,y:0,z:2*65536,falling:true,fallKind:c.path==='fall'?'edge':'nuke',forcedFloor:-99*65536,animationJump:c.jump,defTime:c.active?1:0,flattenActive:c.active,brakesActive:c.active,enlarging:c.species===2&&c.active,motion:{speed:6000,dir:{x:65536,y:0,z:c.zdir}}});p.cool[2]=c.offense?p.spec.stats_raw[14]-2:0;p.cool[3]=c.active?p.spec.stats_raw[18]-2:0;
  if(c.path==='nuke'){p.nukeSolid=true;p.nukeFrameBase=0;p.motion={speed:0xa147,dir:{x:65536,y:65536,z:0x3333}};p.nukeMotion={position:[p.x,p.y,p.z],speed:0xa147,direction:[65536,65536,0x3333],temporary:[0,0,0],pending:[0,0,0]};}
  for(const [tick,r] of c.steps.entries()){w.updatePlayer(p);assert.deepEqual(p.visual,r.visual,JSON.stringify({species:c.species,path:c.path,jump:c.jump,active:c.active,offense:c.offense,tick}));assert.equal(p.meshDiameter,r.meshDiameter);}
 }
});
