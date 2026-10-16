import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {nativePlayerQuad} from '../outputs/browser/camera.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-bubble-sprite-projection.json',import.meta.url)));
test('160 original two-vertex bubble mesh projections and 0x419e90 rectangles match nativePlayerQuad',()=>{assert.equal(fixture.cases.length,160);for(const c of fixture.cases)assert.deepEqual(nativePlayerQuad(c.position,c.diameter,c.matrix),c.quad);});
