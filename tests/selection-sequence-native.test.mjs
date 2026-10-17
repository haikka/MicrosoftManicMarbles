import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {SelectionSequence} from '../outputs/browser/selection-sequence.mjs';
import {SELECTION_ANIMATIONS} from '../outputs/browser/selection-animation-data.mjs';
const load=name=>JSON.parse(fs.readFileSync(new URL(`fixtures/${name}.json`,import.meta.url)));
test('all19 original selection constructors preserve both portrait sets and highlight parameters',()=>{const fixture=load('native-selection-construction');assert.deepEqual(SELECTION_ANIMATIONS,fixture.animators);const sequence=new SelectionSequence();assert.deepEqual(sequence.nodes.map(n=>({name:n.name,count:n.count,flags:n.flags,period:n.period,columns:n.columns,size:[n.width,n.height]})),fixture.animators.map(({position,...n})=>n));});
test('1600 actual selection ambient blocks and30400 sprite observations match RNG, flags, visibility and clocks',()=>{for(const c of load('native-selection-animation').cases){const sequence=new SelectionSequence(c.seed);for(const row of c.rows){sequence.step(row.elapsed,100000+row.elapsed);assert.equal(sequence.seed,row.rng);assert.deepEqual(sequence.nodes.map(n=>[n.flags,n.last,n.frame,+n.visible]),row.nodes,`${c.seed}/${c.period}/${row.elapsed}`);}}});
test('biography dispatch advances existing sprites without selection ambient RNG/restart decisions',()=>{const sequence=new SelectionSequence();sequence.advance(0);const seed=sequence.seed,frame=sequence.nodes[2].frame;sequence.advance(64,true);assert.equal(sequence.seed,seed);assert.notEqual(sequence.nodes[2].frame,frame);});
