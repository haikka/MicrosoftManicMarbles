import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';
import {nativeIndexedMask,nativeRgbaMask,nativeIndexedSprite} from '../outputs/browser/indexed-effects.mjs';
import {SHADE_PALETTES} from '../outputs/browser/shade-data.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-afterimage-raster.json',import.meta.url)));
const mask=Uint8Array.from({length:4096},(_,i)=>(i%64*3+Math.floor(i/64)*5)%7===0?0:1+(i%64+Math.floor(i/64))%254);
const rawOffset=i=>(239-Math.floor(i/320))*320+i%320;
const background=()=>Uint8Array.from({length:76800},(_,i)=>(rawOffset(i)*37+29)%256);
test('147 native afterimage rasters match every framebuffer byte for shade, zero mask, inherited scale, clipping and flips',()=>{
 assert.equal(fixture.cases.length,147);
 for(const c of fixture.cases){const indices=nativeIndexedMask(background(),mask,c.geometry,c.brightness,SHADE_PALETTES[c.arena].table),raw=Uint8Array.from(indices,(_,i)=>indices[rawOffset(i)]);assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),c.outputSha256,JSON.stringify(c));}
});
test('RGB palette adapter agrees with native indexed output on all arena-palette destination pixels',()=>{
 for(const c of fixture.cases){const shade=SHADE_PALETTES[c.arena],original=background(),expected=nativeIndexedMask(original.slice(),mask,c.geometry,c.brightness,shade.table),rgba=new Uint8ClampedArray(76800*4);for(let i=0;i<original.length;i++)rgba.set([...shade.palette[original[i]],255],i*4);nativeRgbaMask(rgba,mask,c.geometry,c.brightness,shade);for(let i=0;i<expected.length;i++){const color=shade.palette[expected[i]];assert.equal(rgba[i*4],color[0],`red ${c.arena}/${c.brightness}/${i}`);assert.equal(rgba[i*4+1],color[1]);assert.equal(rgba[i*4+2],color[2]);assert.equal(rgba[i*4+3],255);}}
});

test('147 original primary sprite rasters match ordinary source copy with native scale, row orientation, clipping and flips',()=>{
 for(const c of fixture.primaryCases){const indices=nativeIndexedSprite(background(),mask,c.geometry),raw=Uint8Array.from(indices,(_,i)=>indices[rawOffset(i)]);assert.equal(crypto.createHash('sha256').update(raw).digest('hex'),c.outputSha256,JSON.stringify(c));}
});
