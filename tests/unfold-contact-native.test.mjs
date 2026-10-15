import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {nativeUnfoldContact} from '../outputs/browser/contact-surfaces.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-unfold-contacts.json',import.meta.url)));
test('192 unhooked native unfold contacts replace victim XYZ pending force with original priority and signed division',()=>{
 for(const c of fixture.cases){const result=nativeUnfoldContact(...c.actors,c.angle),pending=c.actors.map(a=>[...a.pending]);pending[result.actor==='a'?0:1]=result.pending;assert.deepEqual(pending,c.pending,`${c.mode}/${c.angle}`);}
});
