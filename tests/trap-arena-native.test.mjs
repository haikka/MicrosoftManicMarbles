import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
import {inflateSync} from 'node:zlib';
import {nativeTrapDoorVertices,nativeTrapDoorLight,nativeTrapArenaNodes} from '../outputs/browser/trap-arena.mjs';
import {TRAP_ARENA} from '../outputs/browser/trap-arena-data.mjs';
import {nativeMeshProjection} from '../outputs/browser/camera.mjs';
import {nativeIndexedQuad} from '../outputs/browser/quad-raster.mjs';
import {World} from '../outputs/browser/simulation.mjs';
import {Renderer} from '../outputs/browser/render.mjs';
import {SHADE_PALETTES} from '../outputs/browser/shade-data.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-trap-arena.json',import.meta.url))),bank=JSON.parse(fs.readFileSync(new URL('./fixtures/native-scene-render-bitmaps.json',import.meta.url))),source=inflateSync(Buffer.from(bank.bitmaps['8/playfield08.bmp'].indicesZlibBase64,'base64')),hash=a=>crypto.createHash('sha256').update(a).digest('hex');
test('144 original Trap Door callbacks match controller boundaries, tilted meshes, quad visibility and lighting metadata',()=>{
 assert.equal(fixture.cases.length,144);
 for(const c of fixture.cases){
  const w=new World({arena:8}),stateNames={1:'opening',2:'open','-1':'closing'};
  Object.assign(w.door,{state:stateNames[c.before.state],rawAngle:c.before.angle,hold:c.before.hold});w.events=[];w.updateDoor();
  assert.deepEqual({state:w.door.state,angle:w.door.rawAngle,hold:w.door.hold},{state:stateNames[c.after.state],angle:c.after.angle,hold:c.after.hold});
  assert.deepEqual(w.events.filter(e=>e.type==='sound').map(e=>e.name),c.soundIds.map(()=> 'CREAK'));
  w.tiltAngle=c.tilt;w.camera.matrix=fixture.cameraMatrices[c.cameraIndex];
  const vertices=nativeTrapDoorVertices(c.after.angle),rotation=[0,-c.tilt,0];
  assert.deepEqual(vertices,c.vertices);
  assert.deepEqual(nativeMeshProjection(vertices,[0,0,0],rotation,w.camera.matrix),c.projected);
  assert.deepEqual(nativeMeshProjection(TRAP_ARENA.vertices,TRAP_ARENA.position,rotation,w.camera.matrix),c.floorProjected);
  const lights=nativeTrapDoorLight(c.after.angle,c.tilt);for(let i=0;i<2;i++)assert.deepEqual(c.nodes[64+i].vertexBrightness,Array(4).fill(lights[i]));
  const nodes=nativeTrapArenaNodes(w);assert.equal(nodes.length,66);
  for(let i=0;i<66;i++){const n=nodes[i],expected=c.nodes[i<64?63-i:129-i];assert.equal(n.flags,expected.flags);if(!(n.flags&0x80000000))assert.deepEqual(n.quad,expected.quad);}
 }
});
test('1800 coupled native scene updates retain Trap Door control state and34 actual arena framebuffers',()=>{
 const scenes=JSON.parse(fs.readFileSync(new URL('./fixtures/native-trap-scene.json',import.meta.url)));let updates=0,samples=0;
 for(const c of scenes.cases){const w=new World({arena:8,character:c.character,seed:c.seed,roundCount:c.roundCount,intro:true,keyboardAssistance:false});
  for(const row of c.rows){const m=row.mask;w.step({x:(m&0x800?1:0)-(m&0x400?1:0),y:(m&0x200?1:0)-(m&0x100?1:0),charge:!!(m&1),jump:!!(m&2),offense:!!(m&4),defense:!!(m&32)});
   const state={opening:1,open:2,closing:-1};assert.deepEqual({tilt:w.tiltAngle,angle:w.door.rawAngle,state:state[w.door.state],hold:w.door.hold},row.trap,`control char${c.character}/tick${row.tick}`);updates++;
   const sample=c.samples.find(s=>s.tick===row.tick);if(!sample)continue;const nodes=nativeTrapArenaNodes(w).sort((a,b)=>a.priority-b.priority),indexed=new Uint8Array(76800);
   for(let i=0;i<nodes.length;i++){const a=nodes[i],b=sample.nodes[i];assert.equal(a.flags,b.flags,`flags char${c.character}/tick${row.tick}/node${i}`);if(!(a.flags&0x80000000))assert.deepEqual(a.quad,b.quad,`quad char${c.character}/tick${row.tick}/node${i}`);}
   for(const n of nodes)if(!(n.flags&0x80000000))nativeIndexedQuad(indexed,source,{...n,offset:n.sourceOffset},{mode:'opaque'});
   const raw=new Uint8Array(76800);for(let y=0;y<240;y++)raw.set(indexed.subarray(y*320,y*320+320),(239-y)*320);assert.equal(hash(raw),sample.indexSha256,`raster char${c.character}/tick${row.tick}`);samples++;
  }
 }assert.equal(updates,1800);assert.equal(samples,34);
});
test('36 original tilted floor/hinged panel rasters match indexed output and actual Renderer RGBA',()=>{
 let samples=0;for(const c of fixture.cases){if(!c.raster)continue;
  const w=new World({arena:8});w.tiltAngle=c.tilt;w.door.rawAngle=c.after.angle;w.camera.matrix=fixture.cameraMatrices[c.cameraIndex];
  const indexed=new Uint8Array(76800),nodes=nativeTrapArenaNodes(w).sort((a,b)=>a.priority-b.priority);
  for(const n of nodes)if(!(n.flags&0x80000000))nativeIndexedQuad(indexed,source,{...n,offset:n.sourceOffset},{mode:'opaque'});
  const raw=new Uint8Array(76800);for(let y=0;y<240;y++)raw.set(indexed.subarray(y*320,y*320+320),(239-y)*320);
  assert.equal(hash(raw),c.raster.indexSha256,`indexed camera${c.cameraIndex}/tilt${c.tilt}/angle${c.after.angle}`);
  const rgba=new Uint8ClampedArray(76800*4),context={setTransform(){},fillRect(){rgba.fill(0);for(let i=3;i<rgba.length;i+=4)rgba[i]=255;},getImageData:()=>({data:rgba}),putImageData(){}},renderer=new Renderer({getContext:()=>context},{});renderer.arenaSources.set(8,source);
  Object.assign(w,{players:[],projectiles:[],effects:[],passiveEffects:[],milkParticles:[],afterimages:[],winnerPresentation:{stage:'rise'}});renderer.actorAuxiliaryItems=()=>[];renderer.render(w);
  const expected=new Uint8Array(76800*4),native=inflateSync(Buffer.from(c.raster.outputZlibBase64,'base64')),palette=SHADE_PALETTES[8].palette;
  for(let y=0;y<240;y++)for(let x=0;x<320;x++){const i=y*320+x,j=((239-y)*320+x)*4;expected.set(palette[native[i]],j);expected[j+3]=255;}
  assert.equal(hash(rgba),hash(expected),`RGBA camera${c.cameraIndex}/tilt${c.tilt}/angle${c.after.angle}`);samples++;
 }assert.equal(samples,36);
});
