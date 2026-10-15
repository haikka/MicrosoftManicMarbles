import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeTargetAcquisition} from '../outputs/browser/target-acquisition.mjs';
import {World,Q} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-target-acquisition.json',import.meta.url)));
test('640 original target acquisitions match heading, strict sectors, slot writes, invalid masks and optional adjacent scan',()=>{for(const c of fixture.cases)assert.deepEqual(nativeTargetAcquisition(c.slot,c.mask,c.positions.map((p,i)=>c.present[i]?p:null),c.flags,!!c.adjacent),c.result,JSON.stringify(c));});
test('directional aim uses first native slot including live falling opponents; neutral keyboard assistance stays untracked',()=>{const w=new World(),[a,b,c,d]=w.players;Object.assign(a,{x:0,y:0});Object.assign(b,{x:4*Q,y:0,falling:true});Object.assign(c,{x:Q,y:0});Object.assign(d,{x:-Q,y:0});w.aimAt(a,{x:1});assert.equal(a.aimTarget,1);w.aimAt(a,{});assert.equal(a.aimTarget,-1);assert.equal(a.aim,0);});
