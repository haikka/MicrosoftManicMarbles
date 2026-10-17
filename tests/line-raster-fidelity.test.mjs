import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {nativeLinePixels} from '../outputs/browser/line-raster.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-line-raster.json',import.meta.url)));
test('647 original clipped line rasters, including negative diagonal quirk',()=>{for(const c of fixture.cases){const actual=new Set();nativeLinePixels(c.endpoints,d=>actual.add(d));assert.deepEqual([...actual].sort((a,b)=>a-b),c.destinations.sort((a,b)=>a-b),JSON.stringify(c.endpoints));}});
