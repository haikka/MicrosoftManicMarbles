import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeRollingAnimation} from '../outputs/browser/ability-physics.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-rolling-animation.json',import.meta.url)));
test('640 original rolling selectors/phase steps match held-input history, quantized heading, jump-start and arena scaling',()=>{
 for(const c of fixture.cases)assert.deepEqual(nativeRollingAnimation(c),c.result,JSON.stringify(c));
});
