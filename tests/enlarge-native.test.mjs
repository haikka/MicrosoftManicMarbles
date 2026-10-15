import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeEnlarge} from '../outputs/browser/ability-physics.mjs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-enlarge.json',import.meta.url)));
test('60 original enlarge-animation callbacks match odd diameters, growth/shrink limits, equality hold and active flag',()=>{for(const c of fixture.cases)assert.deepEqual(nativeEnlarge(c.diameter,c.counter,c.reset,c.window,c.active),c.result);});
test('live enlargement preserves exact odd diameter and runs after player contacts',()=>{const w=new World({arena:8,character:2}),p=w.players[0];w.aiInput=()=>({});for(const a of w.players){a.x=5*Q;a.y=-5*Q;}p.x=-5*Q;const diameter=p.radius*2,seen=[],collide=w.collide.bind(w);w.collide=(a,b)=>{if(a===p)seen.push(p.radius*2);return collide(a,b);};w.step({defense:true});assert.ok(seen.every(d=>d===diameter));assert.equal(p.radius*2,diameter+0x5a1);assert.ok(Number.isInteger(p.radius*2));assert.equal(p.radius%1,.5);});
test('released enlargement holds size at reset-window and stays active through shrink to baseline',()=>{const w=new World({arena:8,character:2}),p=w.players[0];w.aiInput=()=>({});for(const a of w.players){a.x=6*Q;a.y=-6*Q;}p.x=-6*Q;w.step({defense:true});const d=p.radius*2;w.step({});assert.equal(p.radius*2,d);assert.equal(p.enlarging,true);w.step({});assert.equal(p.radius*2,0xe666);assert.equal(p.enlarging,false);});
