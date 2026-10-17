import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {WinnerSequence} from '../outputs/browser/winner-sequence.mjs';
import {NORMAL_CAMERA,NORMAL_CAMERA_MATRIX} from '../outputs/browser/camera.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-winner-sequence.json',import.meta.url)));
test('original winner/camera updates match rise, placement, animation clock and completion',()=>{
 assert.equal(fixture.cases.length,13);assert.ok(fixture.cases.reduce((n,c)=>n+c.rows.length,0)>4125);
 for(const c of fixture.cases){const sequence=new WinnerSequence({species:c.species,position:c.initialPosition,camera:c.initialCamera??{...NORMAL_CAMERA,matrix:NORMAL_CAMERA_MATRIX},meshDiameter:c.meshDiameter??0xe666,phase:c.initialPhase??0,tick:c.initialTick,handoff:c.mode==='handoff',handoffProjected:c.initialProjected,spriteFlags:c.initialSpriteFlags});
  for(const r of c.rows){assert.equal(sequence.stage,r.stage);sequence.step(r.clock);const actual={stage:sequence.stage,z:sequence.position[2],quad:sequence.quad,phase:sequence.phase,step:sequence.stepSize,camera:{eye:sequence.camera.eye,target:sequence.camera.target,matrix:sequence.camera.matrix},cameraFrozen:sequence.cameraFrozen,lastClock:sequence.lastClock,finished:sequence.finished};const expected={stage:r.nextStage,z:r.z,quad:r.quad,phase:r.phase,step:r.step,camera:r.camera,cameraFrozen:r.cameraFrozen,lastClock:r.lastClock,finished:r.finished};assert.deepEqual(actual,expected,`${c.mode} ${c.species} tick${r.tick}`);assert.equal(sequence.spriteFlags,r.spriteFlags);if(r.visibleRollingFrame!==null)assert.equal(sequence.visibleRollingFrame,r.visibleRollingFrame);if(sequence.bitmapVisible)assert.deepEqual(sequence.screenPosition,r.screenPosition);}
 }
});
