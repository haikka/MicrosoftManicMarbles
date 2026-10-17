import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import {inflateSync} from 'node:zlib';
import {nativeGlassShardBirth,nativeGlassShardStep} from '../outputs/browser/glass-shards.mjs';
import {nativeGlassShardVisualBirth,nativeGlassShardVisualStep,nativeGlassShardNode,mergeGlassShardTies} from '../outputs/browser/glass-shard-render.mjs';
import {nativeIndexedQuad} from '../outputs/browser/quad-raster.mjs';import {SHADE_PALETTES} from '../outputs/browser/shade-data.mjs';import {GLASS_SHADE_TAIL} from '../outputs/browser/glass-shade-data.mjs';import {Renderer} from '../outputs/browser/render.mjs';
import {World} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-glass-shard-render.json',import.meta.url))),bank=JSON.parse(fs.readFileSync(new URL('./fixtures/native-scene-render-bitmaps.json',import.meta.url))),source=inflateSync(Buffer.from(bank.bitmaps['1/playfield01.bmp'].indicesZlibBase64,'base64')),shade=SHADE_PALETTES[1],table=Uint8Array.from([...shade.table,...GLASS_SHADE_TAIL]),hash=a=>crypto.createHash('sha256').update(a).digest('hex');
test('equal-depth chips retain recovered history without cycling around an interleaved afterimage or changing its slot',()=>{
 const items=[{priority:99,objectId:120},{priority:100,objectId:111,chipRank:1},{priority:100,objectId:110},{priority:100,objectId:109,chipRank:0},{priority:101,objectId:108}];
 assert.deepEqual(mergeGlassShardTies(items).map(i=>i.objectId),[120,109,110,111,108]);assert.deepEqual(items.map(i=>i.priority),[99,100,100,100,101]);
});
test('32 original glass-chip births and544 flight callbacks retain inherited quad/source/brightness and depth',()=>{
 let updates=0;assert.equal(fixture.cases.length,32);for(const c of fixture.cases){let seed=c.seed;const random=Array.from({length:3},()=>{seed=(Math.imul(seed,214013)+2531011)>>>0;return(seed>>>16)&32767;});assert.equal(seed,c.afterSeed);let s=nativeGlassShardBirth(c.parent,c.normal,c.frameRandom,random);s.visual=nativeGlassShardVisualBirth(s.position,c.parentQuad,c.brightness);
 const core=({position,velocity,rotation,spin,removePending,visual})=>({position,velocity,rotation,spin,removePending,visual});assert.deepEqual(core(s),c.birth);
 for(const row of c.rows){s=nativeGlassShardStep(s);s.visual=nativeGlassShardVisualStep(s,fixture.cameraMatrix);assert.deepEqual(core(s),row.state);updates++;}
 }assert.equal(updates,544);
});
test('1800 original coupled Bumpers updates preserve every chip position, birth rectangle, source, brightness and depth',()=>{
 const scenes=JSON.parse(fs.readFileSync(new URL('./fixtures/native-glass-shard-scenes.json',import.meta.url)));let observations=0,samples=0;
 for(const c of scenes.cases){const w=new World({arena:1,character:c.character,seed:c.seed,roundCount:c.roundCount,intro:true,keyboardAssistance:false}),rgba=new Uint8ClampedArray(76800*4),context={setTransform(){},fillRect(){rgba.fill(0);for(let i=3;i<rgba.length;i+=4)rgba[i]=255;},getImageData:()=>({data:rgba}),putImageData(){}},renderer=new Renderer({getContext:()=>context},{});renderer.arenaSources.set(1,source);
 for(const row of c.rows){const m=row.mask;w.step({x:(m&0x800?1:0)-(m&0x400?1:0),y:(m&0x200?1:0)-(m&0x100?1:0),charge:!!(m&1),jump:!!(m&2),offense:!!(m&4),defense:!!(m&32)});assert.deepEqual([...w.glassShards].reverse().map(s=>({position:s.position,removePending:s.removePending,visual:s.visual})),row.shards,`char${c.character}/tick${row.tick}`);observations+=row.shards.length;
 if(row.raster){const before={players:w.players,projectiles:w.projectiles,effects:w.effects,passiveEffects:w.passiveEffects,milkParticles:w.milkParticles,afterimages:w.afterimages,winnerPresentation:w.winnerPresentation};Object.assign(w,{players:[],projectiles:[],effects:[],passiveEffects:[],milkParticles:[],afterimages:[],winnerPresentation:{stage:'rise'}});renderer.actorAuxiliaryItems=()=>[];renderer.render(w);Object.assign(w,before);const raw=inflateSync(Buffer.from(row.raster.outputZlibBase64,'base64')),expected=new Uint8Array(76800*4);for(let y=0;y<240;y++)for(let x=0;x<320;x++){const i=y*320+x,j=((239-y)*320+x)*4;expected.set(shade.palette[raw[i]],j);expected[j+3]=255;}assert.equal(hash(rgba),hash(expected),`arena+chips char${c.character}/tick${row.tick}`);samples++;}
 }}assert.equal(observations,657);assert.ok(samples>=45);
});
test('256 original chip destination-mask rasters match indexed output and actual arena Renderer over palette colors',()=>{
 const background=Uint8Array.from({length:76800},(_,i)=>(i*37+29)%255);let rasters=0;
 for(const c of fixture.cases)for(const [state,raster] of [[c.birth,c.birthRaster],...c.rows.filter(r=>r.raster).map(r=>[r.state,r.raster])]){
  const node=nativeGlassShardNode(state);assert.deepEqual(node.uv,fixture.uv);const indexed=new Uint8Array(76800);for(let y=0;y<240;y++)indexed.set(background.subarray(y*320,y*320+320),(239-y)*320);nativeIndexedQuad(indexed,source,{...node,offset:node.sourceOffset},{mode:'mask',brightness:node.brightness,table});const bottom=new Uint8Array(76800);for(let y=0;y<240;y++)bottom.set(indexed.subarray(y*320,y*320+320),(239-y)*320);assert.equal(hash(bottom),raster.indexSha256);
  const rgba=new Uint8ClampedArray(76800*4);for(let y=0;y<240;y++)for(let x=0;x<320;x++){const i=y*320+x,j=((239-y)*320+x)*4;rgba.set(shade.palette[background[i]],j);rgba[j+3]=255;}
  const renderer=new Renderer({getContext:()=>({getImageData:()=>({data:rgba}),putImageData(){}})},{});renderer.arenaSources.set(1,source);renderer.arenaQuads([node],{arena:1});const expected=new Uint8Array(rgba.length),raw=inflateSync(Buffer.from(raster.outputZlibBase64,'base64'));for(let y=0;y<240;y++)for(let x=0;x<320;x++){const i=y*320+x,j=((239-y)*320+x)*4;expected.set(shade.palette[raw[i]],j);expected[j+3]=255;}assert.equal(hash(rgba),hash(expected));rasters++;
 }assert.equal(rasters,256);
});
