import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeEffectOrder} from '../outputs/browser/ability-physics.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-effect-order.json',import.meta.url)));
test('80 native allocation/repriority/manager walks match effect priority and equal-priority insertion',()=>{
 for(const c of fixture.cases)assert.deepEqual(nativeEffectOrder(c.objects).map(o=>o.objectId),c.result);
});
