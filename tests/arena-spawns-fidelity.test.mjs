import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {World,CHARACTER_IDS} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-arena-spawns.json',import.meta.url)));
test('all three arena starting layouts match original player constructor writes for every selected character',()=>{
 for(const c of fixture.arenas)for(const character of CHARACTER_IDS){const w=new World({arena:c.arena,character});for(const [slot,p] of w.players.entries()){const native=c.players[slot];assert.deepEqual([p.x,p.y,p.z],native.position,`arena${c.arena} character${character} slot${slot}`);assert.equal(p.radius*2,native.diameter);assert.equal(p.meshDiameter,native.meshDiameter);assert.equal(p.heading,native.heading);assert.equal(p.chargeAngle,native.chargeAngle);}}
});
