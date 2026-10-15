import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativePlayerQuad} from '../outputs/browser/camera.mjs';
import {World} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-sprite-bounds.json',import.meta.url)));
test('512 player sprite rectangles match the complete original projection/bounds callback',()=>{
 for(const c of fixture.cases)assert.deepEqual(nativePlayerQuad(c.position,c.diameter,c.matrix),c.quad);
});
test('visual mesh diameter stays separate from collision diameter through enlarge',()=>{
 const w=new World({character:2}),p=w.players[0];assert.equal(p.meshDiameter,0xe666);assert.notEqual(p.meshDiameter,p.radius*2);w.resizePlayer(p);assert.equal(p.meshDiameter,0xe666);
 p.enlarging=true;p.cool[3]=p.spec.stats_raw[18];w.resizePlayer(p);assert.equal(p.meshDiameter,p.radius*2);
 p.radius=0xe667/2;p.cool[3]=0;w.resizePlayer(p);assert.equal(p.enlarging,false);assert.equal(p.meshDiameter,0xe666);w.resizePlayer(p);assert.equal(p.meshDiameter,0xe666);
});

test('renderer sends the native quad to its raster and ignores collision radius for visual size',async()=>{
 const {Renderer}=await import('../outputs/browser/render.mjs'),calls=[],context={beginPath(){},ellipse(){},fill(){},drawImage(...args){calls.push(args);}},renderer=new Renderer({getContext:()=>context},{char8_0:{}}),world=new World({arena:8}),p=world.players[0];p.slot=1;
 renderer.primarySprite=(actor,w,frame,quad)=>calls.push(quad);const expected=nativePlayerQuad([p.x,p.y,p.z],p.meshDiameter);
 renderer.player(p,world);assert.deepEqual(calls.at(-1),expected);p.radius*=2;renderer.player(p,world);assert.deepEqual(calls.at(-1),expected);
 p.flatten={meshDiameter:0x11999};renderer.player(p,world);assert(calls.at(-1)[1][0]-calls.at(-1)[0][0]>expected[1][0]-expected[0][0]);
});
