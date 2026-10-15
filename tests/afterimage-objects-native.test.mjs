import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {nativeAfterimageBirth,nativeAfterimageStep,nativeSpritePriority} from '../outputs/browser/afterimages.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-afterimage-objects.json',import.meta.url)));
test('64 native ghost births and1088 callbacks preserve copied scales, frame, priority, brightness, quads and shared projection',()=>{
 for(const c of fixture.cases){let image=nativeAfterimageBirth({slot:0,id:0,x:c.position[0],y:c.position[1],z:c.position[2],frame:0,displayFrame:c.frame,visual:{scale:c.scale,scaled:!!(c.flags&64),quad:c.originalQuad}},0,0);assert.deepEqual(image.position,c.birth.position);assert.deepEqual(image.quad,c.birth.quad);assert.equal(image.visual.scaled,!!(c.birth.flags&64));assert.deepEqual(image.visual.scale,c.birth.scale);assert.equal(image.drawPriority,c.birth.drawPriority);assert.equal(image.age,c.birth.age);assert.equal(image.brightness,c.birth.brightness);assert.equal(0x123400+image.frame*100,c.birth.framePointer);for(const r of c.rows){image=nativeAfterimageStep(image,c.diameter,fixture.cameraMatrix);for(const key of ['brightness','age','quad','projected','removePending'])assert.deepEqual(image[key],r[key],key);assert.deepEqual(r.restoredPosition,c.position);assert.equal(r.restoredVertexCount,2);}}
});

test('128 original sprite-depth callbacks preserve quantized Y, Z and retained priority bits',()=>{for(const c of fixture.depthCases)assert.equal(nativeSpritePriority(c.y,c.z,c.flags),c.priority,JSON.stringify(c));});

test('blast sprite reprioritization retains the preceding fall priority bits',async()=>{
 const {World}=await import('../outputs/browser/simulation.mjs'),w=new World({arena:5}),p=w.players[0];p.drawPriority=0x80000064;p.spriteLowPriority=10;p.nukeEntryPending=true;w.updatePlayer(p);assert.equal(p.drawPriority,0x80000064);w.updatePlayer(p);assert.equal(p.drawPriority,nativeSpritePriority(p.y,p.z,0x80000064));
});
