import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';
import {nativeBumperProjectile} from '../outputs/browser/arena-surfaces.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-bumper-projectiles.json',import.meta.url)));
test('512 unhooked native bumper/projectile contacts match removal, bubble separation and transient velocity',()=>{for(const c of fixture.cases)assert.deepEqual(nativeBumperProjectile(c.actor,c.bumper),c.result,JSON.stringify(c));});
