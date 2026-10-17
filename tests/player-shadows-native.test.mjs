import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import {inflateSync} from 'node:zlib';
import {nativeShadowVertices,nativeShadowQuad} from '../outputs/browser/player-shadows.mjs';
import {nativeIndexedMask,nativeRgbaMask} from '../outputs/browser/indexed-effects.mjs';
import {SHADE_PALETTES} from '../outputs/browser/shade-data.mjs';
import {World} from '../outputs/browser/simulation.mjs';
import {Renderer} from '../outputs/browser/render.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-player-shadows.json',import.meta.url))),bank=JSON.parse(fs.readFileSync(new URL('./fixtures/native-scene-render-bitmaps.json',import.meta.url))).bitmaps,hash=a=>crypto.createHash('sha256').update(a).digest('hex');
function top(raw){const result=new Uint8Array(76800);for(let y=0;y<240;y++)result.set(raw.subarray(y*320,y*320+320),(239-y)*320);return result;}
function rgba(raw,palette){const result=new Uint8ClampedArray(76800*4);for(let i=0;i<76800;i++){result.set(palette[raw[i]],i*4);result[i*4+3]=255;}return result;}
test('512 actual pre-movement shadow meshes and post-movement projections match floor lag, sizing and offsets',()=>{
 assert.equal(fixture.cases.length,512);for(const c of fixture.cases){const vertices=nativeShadowVertices(c.beforePosition[2],c.floor,c.diameter,c.offsets);assert.deepEqual(vertices,c.vertices);assert.deepEqual(nativeShadowQuad(vertices,c.afterPosition,c.meshDiameter,c.cameraMatrix),c.quad);}
});
test('128 actual species shadow masks match native indexed and RGB palette-remap pixels',()=>{
 const sources=new Map(),shade=SHADE_PALETTES[1];for(const [id,name] of [[0,'wiggly'],[2,'shreck'],[5,'burp'],[8,'bessie']])sources.set(id,inflateSync(Buffer.from(bank[`1/${name}.bmp`].indicesZlibBase64,'base64')));
 let count=0;for(const c of fixture.cases){if(!c.raster)continue;const background=top(Uint8Array.from({length:76800},(_,i)=>(i*37+29)%255)),geometry={quad:c.quad,flags:0x100,offset:0,stride:512},indices=background.slice();nativeIndexedMask(indices,sources.get(c.species),geometry,12,shade.table);assert.equal(hash(top(indices)),c.raster.indexSha256);const pixels=rgba(background,shade.palette),expected=rgba(top(inflateSync(Buffer.from(c.raster.outputZlibBase64,'base64'))),shade.palette);nativeRgbaMask(pixels,sources.get(c.species),geometry,12,shade);assert.equal(hash(pixels),hash(expected));pixels.set(rgba(background,shade.palette));const renderer=new Renderer({getContext:()=>({getImageData:()=>({data:pixels}),putImageData(){}})},{});renderer.masks.set(c.species,sources.get(c.species));renderer.shadow({id:c.species,shadow:{quad:c.quad,flags:0x100,brightness:12}},{arena:1});assert.equal(hash(pixels),hash(expected));count++;}assert.equal(count,128);
});
test('six original scene traces retain per-player shadow quad, visibility and depth through complete updates',()=>{
 const scenes=JSON.parse(fs.readFileSync(new URL('./fixtures/native-player-shadow-scenes.json',import.meta.url)));let updates=0,observations=0;
 for(const c of scenes.cases){const w=new World({arena:c.arena,character:c.character,seed:c.seed,roundCount:c.roundCount,intro:true,keyboardAssistance:false});for(const row of c.rows){const m=row.mask;w.step({x:(m&0x800?1:0)-(m&0x400?1:0),y:(m&0x200?1:0)-(m&0x100?1:0),charge:!!(m&1),jump:!!(m&2),offense:!!(m&4),defense:!!(m&32)});for(let slot=0;slot<4;slot++){const n=row.shadows[slot];if(!n){assert.equal(w.players[slot].alive,false);continue;}const {vertices,...shadow}=w.players[slot].shadow;assert.deepEqual(shadow,n,`arena${c.arena}/character${c.character}/tick${row.tick}/slot${slot}`);assert.equal(w.players[slot].drawPriority,row.primaryPriorities[slot],`primary arena${c.arena}/character${c.character}/tick${row.tick}/slot${slot}`);observations++;}updates++;}}
 assert.ok(updates>4000);assert.ok(observations>12000);
});
test('115 arena/chip/shadow scene compositions match actual Renderer output and original raster replay',()=>{
 const scenes=JSON.parse(fs.readFileSync(new URL('./fixtures/native-player-shadow-scenes.json',import.meta.url))),names={0:'wiggly',2:'shreck',5:'burp',8:'bessie'};let samples=0;
 for(const c of scenes.cases){const w=new World({arena:c.arena,character:c.character,seed:c.seed,roundCount:c.roundCount,intro:true,keyboardAssistance:false}),pixels=new Uint8ClampedArray(76800*4),context={setTransform(){},fillRect(x,y,width,height){if(x===0&&y===0&&width===320&&height===240){pixels.fill(0);for(let i=3;i<pixels.length;i+=4)pixels[i]=255;}},fillText(){},getImageData:()=>({data:pixels}),putImageData(){}},renderer=new Renderer({getContext:()=>context},{});renderer.player=()=>{};renderer.arenaSources.set(c.arena,inflateSync(Buffer.from(bank[`${c.arena}/playfield0${c.arena}.bmp`].indicesZlibBase64,'base64')));
 for(const p of w.players)renderer.masks.set(p.id,inflateSync(Buffer.from(bank[`${c.arena}/${names[p.id]}.bmp`].indicesZlibBase64,'base64')));
 for(const row of c.rows){const m=row.mask;w.step({x:(m&0x800?1:0)-(m&0x400?1:0),y:(m&0x200?1:0)-(m&0x100?1:0),charge:!!(m&1),jump:!!(m&2),offense:!!(m&4),defense:!!(m&32)});if(!row.raster)continue;
 const before={projectiles:w.projectiles,effects:w.effects,passiveEffects:w.passiveEffects,milkParticles:w.milkParticles,afterimages:w.afterimages};Object.assign(w,{projectiles:[],effects:[],passiveEffects:[],milkParticles:[],afterimages:[]});renderer.actorAuxiliaryItems=()=>[];renderer.render(w);Object.assign(w,before);const expected=rgba(top(inflateSync(Buffer.from(row.raster.outputZlibBase64,'base64'))),SHADE_PALETTES[c.arena].palette);assert.equal(hash(pixels),hash(expected),`arena${c.arena}/character${c.character}/tick${row.tick}`);samples++;
 }}assert.equal(samples,115);
});
