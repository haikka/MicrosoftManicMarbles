import {advanceProjectiles} from './helpers/projectile-step.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativePlatformProjectile} from '../outputs/browser/projectile-physics.mjs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-platform-projectiles.json',import.meta.url)));
test('384 original platform projectile branches: spit stops, bubbles pop, milk reflects by direction priority and loses lock',()=>{for(const c of fixture.cases)assert.deepEqual(nativePlatformProjectile(c.actor,c.platform,c.tick,0x123456,2),c.result,JSON.stringify(c));});
test('milk platform reflection replaces stored impact heading and disables homing',()=>{const w=new World({arena:5,character:8}),p=w.players[0];for(const other of w.players)other.alive=false;p.alive=true;Object.assign(p,{x:Math.round(1.7*Q),y:0,z:0,aim:Math.PI,input:{offense:true},aimTarget:1});p.cool[2]=100;w.elevators=[{x:0,y:0,height:0x24000,kind:0x5001,mode:'raised'}];w.offense(p);w.tick=301;const s=w.projectiles[0];advanceProjectiles(w);assert.equal(s.target,-2);assert.equal(s.angle,0);assert.ok(s.dx>0);assert.equal(w.elevators[0].mode,'lowering');});
