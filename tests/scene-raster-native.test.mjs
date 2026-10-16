import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import {inflateSync} from 'node:zlib';import {nativeSceneRaster} from '../outputs/browser/scene-raster.mjs';import {SHADE_PALETTES} from '../outputs/browser/shade-data.mjs';
const f=JSON.parse(fs.readFileSync(new URL('./fixtures/native-scene-render-frames.json',import.meta.url))),bank=JSON.parse(fs.readFileSync(new URL('./fixtures/native-scene-render-bitmaps.json',import.meta.url))),hash=a=>crypto.createHash('sha256').update(a).digest('hex');
test('browser raster primitives and recovered complete draw list reproduce three original arena framebuffers exactly',()=>{
 for(const c of f.cases){const buffer=new Uint8Array(76800),sources=new Map(),shade=SHADE_PALETTES[c.arena];for(const n of c.drawList){if(n.sourceBitmap&&!sources.has(n.sourceBitmap))sources.set(n.sourceBitmap,inflateSync(Buffer.from(bank.bitmaps[n.sourceBitmap].indicesZlibBase64,'base64')));}
  nativeSceneRaster(buffer,c.drawList,sources,{tick:c.tick,shade});
  const raw=new Uint8Array(76800);for(let y=0;y<240;y++)raw.set(buffer.subarray(y*320,(y+1)*320),(239-y)*320);
  if(hash(raw)!==c.render.indexSha256){const want=inflateSync(Buffer.from(c.expectedRawFramebufferZlibBase64,'base64')),diff=[];let total=0;for(let i=0;i<76800;i++)if(want[i]!==raw[i]){total++;if(diff.length<8)diff.push({x:i%320,y:Math.floor(i/320),want:want[i],got:raw[i]});}assert.fail(JSON.stringify({arena:c.arena,total,diff}));}
 }
});
