import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import {nativeIndexedWarp,nativeRgbaWarp} from '../outputs/browser/indexed-effects.mjs';
const f=JSON.parse(fs.readFileSync(new URL('./fixtures/native-capture-warp-raster.json',import.meta.url))),source=Uint8Array.from({length:4096},(_,i)=>{const x=i%64,y=i>>6;return (x*3+y*5)%7===0?0:1+(x+y)%254;}),background=Uint8Array.from({length:76800},(_,i)=>(i*37+29)%256),flip=a=>Uint8Array.from({length:76800},(_,i)=>a[(239-Math.floor(i/320))*320+i%320]);
const hash=a=>crypto.createHash('sha256').update(a).digest('hex');
test('96 original wavy sprite rasters match scale, clipping, flip, phase and full framebuffer hashes',()=>{
 assert.equal(hash(source),f.sourceSha256);assert.equal(hash(background),f.backgroundSha256);assert.equal(f.cases.length,96);
 for(const c of f.cases){const actual=flip(background);nativeIndexedWarp(actual,source,c.geometry,c.tick);assert.equal(hash(flip(actual)),c.outputSha256,JSON.stringify(c));}
});
test('RGBA warp preserves the sampled indexed result, including transparent pixels',()=>{
 const rgbaSource=Uint8ClampedArray.from({length:source.length*4},(_,i)=>i%4===3?(source[i>>2]?255:0):source[i>>2]);
 for(const c of f.cases){const top=flip(background),rgba=Uint8ClampedArray.from({length:76800*4},(_,i)=>i%4===3?255:top[i>>2]);nativeRgbaWarp(rgba,rgbaSource,c.geometry,c.tick);assert.equal(hash(flip(Uint8Array.from(top,(_,i)=>rgba[i*4]))),c.outputSha256);}
});
