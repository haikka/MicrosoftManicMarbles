import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import {inflateSync} from 'node:zlib';
import {AFTERIMAGE_FRAME_OFFSETS} from '../outputs/browser/shade-data.mjs';
import {nativeRgbaSprite} from '../outputs/browser/indexed-effects.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-primary-real-sprites.json',import.meta.url)));
const atlases=Object.fromEntries(Object.entries(fixture.atlases).map(([key,value])=>[key,inflateSync(Buffer.from(value.rgbaZlibBase64,'base64'))]));
test('138 actual original sprite rasters match complete RGBA framebuffers for12 loaded atlases and rolling/action frames',()=>{
 assert.equal(fixture.cases.length,138);for(const c of fixture.cases){assert.equal(AFTERIMAGE_FRAME_OFFSETS[c.species][c.frame],c.geometry.offset);const rgba=new Uint8ClampedArray(76800*4);for(let i=3;i<rgba.length;i+=4)rgba[i]=255;nativeRgbaSprite(rgba,atlases[`${c.arena}_${c.species}`],c.geometry);assert.equal(crypto.createHash('sha256').update(rgba).digest('hex'),c.outputRgbaSha256,`${c.arena}/${c.species}/${c.frame}`);}
});

test('distributed atlas PNG hashes and decoded RGBA manifest match original loader outputs',()=>{
 const manifest=JSON.parse(fs.readFileSync(new URL('../outputs/browser/assets/afterimage-manifest.json',import.meta.url)));
 assert.equal(manifest.atlases.length,12);for(const atlas of manifest.atlases){const key=`${atlas.arena}_${atlas.species}`;assert.equal(atlas.rgbaSha256,fixture.atlases[key].rgbaSha256);const bytes=fs.readFileSync(new URL(`../outputs/browser/assets/level${atlas.arena}/atlas${atlas.species}.png`,import.meta.url));assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),atlas.pngSha256);}
});
