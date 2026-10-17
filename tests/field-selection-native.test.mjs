import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {FieldSelection,FIELD_ARENAS} from '../outputs/browser/field-selection.mjs';
import {FIELD_LAYOUT} from '../outputs/browser/field-selection-data.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('fixtures/native-field-selection.json',import.meta.url)));
test('576 actual field-selection loops match circular navigation, thumbnail placement and arrow lifetime',()=>{for(const c of fixture.cases){const field=new FieldSelection(FIELD_ARENAS[c.initial],c.round);assert.deepEqual(FIELD_LAYOUT.arrows,c.animators);for(const r of c.rows){if([4,8].includes(r.input))field.choose(r.input===4?-1:1);field.advance(r.elapsed);assert.equal(field.index,r.selected);assert.equal(FIELD_ARENAS[field.index],r.arena);assert.equal(`Level ${field.index+1} - game ${field.round}`,r.label);assert.deepEqual(field.arrows.map(a=>[a.flags,a.last,a.frame,+a.registered]),r.arrows,`${c.initial}/${c.period}/${r.elapsed}`);assert.deepEqual(field.positions.map((p,i)=>[...p,...FIELD_LAYOUT.size,+(i===field.index)]),r.thumbnails);}}});
test('field label and source bitmap placement come from original arguments',()=>{for(const c of fixture.cases){assert.deepEqual(c.labelPosition,FIELD_LAYOUT.labelPosition);assert.equal(c.labelColor,FIELD_LAYOUT.labelColor);}assert.deepEqual(FIELD_LAYOUT.size,[128,128]);assert.deepEqual(FIELD_LAYOUT.position,[255,200]);});
