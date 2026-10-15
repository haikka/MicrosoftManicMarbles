import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {nativeGlassShardBirth,nativeGlassShardStep,GLASS_SHARD_MESHES} from '../outputs/browser/glass-shards.mjs';
import {nativeMeshProjection,NORMAL_CAMERA_MATRIX} from '../outputs/browser/camera.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-glass-shards.json',import.meta.url)));
test('64 original glass-chip births preserve three CRT draws, mesh choice, flight, rotation and native vertex projection',()=>{
 assert.equal(fixture.cases.length,64);for(const c of fixture.cases){let seed=c.seed;const random=Array.from({length:3},()=>{seed=(Math.imul(seed,214013)+2531011)>>>0;return(seed>>>16)&32767;});assert.equal(seed,c.afterSeed);let state=nativeGlassShardBirth(c.parent,c.normal,c.frameRandom,random);assert.deepEqual(GLASS_SHARD_MESHES[state.mesh],c.mesh);const core=s=>({position:s.position,velocity:s.velocity,rotation:s.rotation,spin:s.spin,removePending:s.removePending});assert.deepEqual(core(state),c.birth);for(const r of c.rows){state=nativeGlassShardStep(state);assert.deepEqual(core(state),r.state);assert.deepEqual(nativeMeshProjection(GLASS_SHARD_MESHES[state.mesh],state.position,state.rotation,NORMAL_CAMERA_MATRIX),r.projected);}}
});
