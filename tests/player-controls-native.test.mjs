import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {World} from '../outputs/browser/simulation.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-player-controls.json',import.meta.url)));
test('576 complete native player updates match four-character motion, charge release, jumps, defenses and counters',()=>{for(const c of fixture.cases){const w=new World({arena:5,character:c.species}),p=w.players[0];w.elevators=[];for(const a of w.players)a.alive=a===p;Object.assign(p,{x:0,y:0,z:c.initialZ});for(const [tick,r] of c.rows.entries()){p.input={offense:false,...r.input};w.updatePlayer(p);const actual={position:[p.x,p.y,p.z],speed:p.motion.speed,direction:Object.values(p.motion.dir),velocity:[p.vx,p.vy,p.vz],pending:Object.values(p.pending),cool:p.cool,diameter:p.radius*2,activeDefense:!!w.nativeActor(p).active,solid:p.flatten?.solid!==false};for(const [key,value] of Object.entries(actual))assert.deepEqual(value,r[key],JSON.stringify({species:c.species,mode:c.mode,initialZ:c.initialZ,tick,input:r.input,key}));}}});
