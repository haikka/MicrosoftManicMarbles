import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeBodyResponse,nativeTrapHeight,nativeTrapPressure} from '../outputs/browser/contact-surfaces.mjs';
import {World,Q,CHARACTERS} from '../outputs/browser/simulation.mjs';
const evidence=JSON.parse(fs.readFileSync(new URL('./fixtures/native-shield-trap.json',import.meta.url)));
test('shield and ordinary responses match 72 original x86 executions in both operand orders',()=>{for(const c of evidence.contacts){const r=nativeBodyResponse(...c.actors,c.angle);for(let n=0;n<2;n++)for(const field of ['direction','speed','velocity','pending'])assert.deepEqual(r[n?'b':'a'][field],c.results[n][field],`${c.angle}/${n}/${field}`);}});
test('trap-leaf height matches 96 original x86 evaluations including tilt asymmetry',()=>{for(const c of evidence.floors)assert.equal(nativeTrapHeight(c.x,c.angle,c.tilt),c.height,JSON.stringify(c));});
test('player callback order matches the original insertion/reprioritization and list walker',()=>{const w=new World({arena:8}),pairs=[];w.aiInput=()=>({});w.collide=(a,b)=>pairs.push([a.slot,b.slot]);w.step({});assert.deepEqual(pairs,evidence.list.callbackPairs);assert.deepEqual(w.players.map(p=>p.slot),evidence.list.order);});

test('grounded trap pressure and slope match 48 original callbacks',()=>{for(const c of evidence.surfaces){const r=nativeTrapPressure(c.actor,c.actor.temporary,c.angle,0,c.tick);assert.equal(r.angle,c.newAngle);for(const field of ['direction','temporary','pending'])assert.deepEqual(r[field],c.result[field],`${c.angle}/${c.tick}/${field}`);}});
test('rotating leaves give a descending floor rather than deleting floor at a guessed gap',()=>{const w=new World({arena:8});w.door.rawAngle=0x180000;assert.ok(w.floor(0,0)<-Q);assert.equal(w.floor(3*Q,0),0);});
test('door preserves original opening overshoot instead of clamping to 0x380000',()=>{const w=new World({arena:8});w.door.rawAngle=0x370000;w.updateDoor();assert.equal(w.door.rawAngle,0x3a0000);assert.equal(w.door.state,'open');});

test('integrated separation and shield dispatch match 16 complete native player pair callbacks',()=>{for(const c of evidence.fullPairs){const w=new World({arena:8});const actors=w.players.slice(0,2);for(let n=0;n<2;n++){const p=actors[n],a=c.actors[n];Object.assign(p,{id:a.species,spec:CHARACTERS.find(s=>s.id===a.species),x:a.position[0],y:a.position[1],z:a.position[2],defTime:a.active?20:0,heading:a.heading,vx:0,vy:0,vz:0,pending:{x:100,y:-200,z:300},motion:{speed:a.speed,dir:{x:a.direction[0],y:a.direction[1],z:a.direction[2]}}});}w.collide(...actors);for(let n=0;n<2;n++){const p=actors[n],r=c.results[n];assert.deepEqual([p.x,p.y,p.z],r.position);assert.deepEqual([p.motion.dir.x,p.motion.dir.y,p.motion.dir.z],r.direction);assert.equal(p.motion.speed,r.speed);assert.deepEqual([p.vx,p.vy,p.vz],r.velocity);assert.deepEqual(Object.values(p.pending),r.pending);}}});
