import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';import {inflateSync} from 'node:zlib';
import {nativeRosterAtlases,nativeBitmapPalette} from '../outputs/browser/roster-palettes.mjs';
import {ROSTER_BITMAPS} from '../outputs/browser/roster-palette-data.mjs';
import {SHADE_PALETTES} from '../outputs/browser/shade-data.mjs';
const fixtures=JSON.parse(fs.readFileSync(new URL('./fixtures/native-roster-palettes.json',import.meta.url))),raw=JSON.parse(fs.readFileSync(new URL('./fixtures/native-roster-sources.json',import.meta.url))),sources=new Map(Object.entries(raw).map(([id,v])=>[+id,inflateSync(Buffer.from(v.indexZlibBase64,'base64'))]));
const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
test('all 48 roster-dependent primary atlases match original 0x41e990 bytes',()=>{
 for(const record of fixtures)for(const arena of [1,5,8]){const actual=nativeRosterAtlases(arena,record.roster,SHADE_PALETTES[arena].palette,sources);for(const c of record.atlases.filter(c=>c.arena===arena))assert.equal(hash(actual.get(c.species)),c.rgbaSha256,`${record.human}/${arena}/${c.species}`);}
});
test('indexed inputs retain original full bitmap rows and exact source-index hashes',()=>{
 for(const [id,indices] of sources){assert.equal(indices.length,ROSTER_BITMAPS[id].width*ROSTER_BITMAPS[id].height);assert.equal(hash(indices),ROSTER_BITMAPS[id].indexSha256);}
});
test('RGB555 cache preserves exact black and first cached near-black nonzero color',()=>{
 const target=Array.from({length:256},(_,i)=>[i,i,i]),source=Array.from({length:256},()=>[0,0,0]);source[1]=[1,0,0];source[2]=[0,0,1];const mapped=nativeBitmapPalette(source,target,new Uint8Array(32768));assert.equal(mapped[0],0);assert.equal(mapped[1],1);assert.equal(mapped[2],1);
});
