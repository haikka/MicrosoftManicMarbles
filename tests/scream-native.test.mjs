import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeScreamPulse} from '../outputs/browser/ability-physics.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-scream.json',import.meta.url)));
test('640 original scream pulses match directional priority, absent/airborne targets, shield rejection and distance lookup',()=>{
 for(const c of fixture.cases){const {target,...actual}=nativeScreamPulse(c.slot,c.mask,c.actors,c.flags,c.tick);assert.deepEqual(actual,c.result,JSON.stringify(c));}
});
import {World} from '../outputs/browser/simulation.mjs';
test('320 directional pulse cases also match live World pending forces',()=>{
 const inputs={0x800:[1,0],0xa00:[1,1],0x200:[0,1],0x600:[-1,1],0x400:[-1,0],0x500:[-1,-1],0x100:[0,-1],0x900:[1,-1]};
 for(const c of fixture.cases){if(!inputs[c.mask])continue;const w=new World({character:2});w.tick=c.tick;
  for(const [slot,a] of c.actors.entries()){const p=w.players[slot];Object.assign(p,{x:a.position[0],y:a.position[1],z:a.position[2],alive:a.present,defTime:a.activeDefense?10:0,pending:{x:a.pending[0],y:a.pending[1],z:a.pending[2]}});p.spec={...p.spec,stats_raw:[...p.spec.stats_raw]};p.spec.stats_raw[0]=a.blocksScream?0x10:0;}
  const source=w.players[c.slot];source.input={x:inputs[c.mask][0],y:inputs[c.mask][1]};source.screamFlags=c.flags;w.scream(source);
  assert.deepEqual(w.players.map(p=>Object.values(p.pending)),c.result.pending,JSON.stringify(c));
 }
});
