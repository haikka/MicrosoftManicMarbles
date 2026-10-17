import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {verifyNukeScenes} from './helpers/nuke-scenes.mjs';
const f=JSON.parse(fs.readFileSync(new URL('./fixtures/native-nuke-scenes.json',import.meta.url)));
test('complete original neutral-human prefixes and nuke endings match actor/RNG/camera/animation/shadow/mesh state',()=>{assert.deepEqual(f.cases.map(c=>c.arena),[1,5,8]);verifyNukeScenes(f.cases);});
