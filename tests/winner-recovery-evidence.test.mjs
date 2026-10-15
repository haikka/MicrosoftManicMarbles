import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
const read=name=>JSON.parse(fs.readFileSync(new URL(`./fixtures/${name}.json`,import.meta.url))),animations=read('native-winner-animation'),sequences=read('native-winner-sequence'),palettes=read('native-winner-palette');
test('independent native winner runs decode the same116 frames as the media recovery',()=>{
 assert.equal(animations.animations.reduce((n,a)=>n+a.frame_count,0),116);
 for(const c of sequences.cases){const a=animations.animations.find(a=>a.species===c.species),rows=c.rows.filter(r=>r.stage==='animation');assert.equal(rows.at(-1).animationIndex,a.frame_count+1);assert.equal(rows.at(-1).nextStage,'hold');
  for(const r of rows){const index=Math.min(r.animationIndex-1,a.frame_count-1);assert.equal(r.decoded_sha256,a.frames[index].indexed_sha256,`${c.species} tick${r.tick}`);}
  assert.equal(c.rows.at(-1).finished,true);if(c.scenario!=='edge'){assert.equal(c.rows.filter(r=>r.stage==='rise').length,126);assert.equal(c.rows.filter(r=>r.stage==='depart').length,32);}
 }
});
test('native DirectDraw palette update uses only128 source entries at the requested base',()=>{
 for(const c of palettes.cases){const a=animations.animations.find(a=>a.species===c.species);assert.equal(c.setEntries.start,c.base);assert.equal(c.setEntries.count,128);assert.deepEqual(c.setEntries.rgb,a.source_palette_rgb.slice(0,128));}
 for(const c of sequences.cases)assert.deepEqual(c.paletteCalls.map(c=>[c.start,c.count]),[[0,128]]);
});
test('native RLE parsing consumes each original stream and preserves the final frame at EOB',()=>{
 for(const a of animations.animations){assert.equal(a.frames[0].stream_start,0);assert.equal(a.frames.length,a.bmp_height/112);assert.equal(a.frames.at(-1).stream_end,a.stream_size);assert.equal(a.frames.at(-1).returned_null,true);for(let i=1;i<a.frames.length;i++)assert.equal(a.frames[i].stream_start,a.frames[i-1].stream_end);assert(a.display_test.full_buffer_match);}
});
