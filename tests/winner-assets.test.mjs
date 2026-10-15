import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';
const assets=JSON.parse(fs.readFileSync(new URL('./fixtures/winner-browser-assets.json',import.meta.url)));
test('all twelve original winner sheets are present with verified dimensions and arena palette variants',()=>{
 assert.equal(assets.length,12);for(const a of assets){const data=fs.readFileSync(new URL(`../outputs/browser/assets/winner/level${a.arena}/char${a.species}.png`,import.meta.url));assert.equal(crypto.createHash('sha256').update(data).digest('hex'),a.png_sha256);assert.equal(data.readUInt32BE(16),8*112);assert.equal(data.readUInt32BE(20),Math.ceil(a.frames/8)*112);}
 const pete=assets.filter(a=>a.species===8);assert.equal(new Set(pete.map(a=>a.png_sha256)).size,3);assert.deepEqual(pete.map(a=>a.palette255),[[0,0,0],[248,240,248],[248,240,240]]);
});
