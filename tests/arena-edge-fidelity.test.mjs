import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeTrapSurface,nativeDoorControl,nativeTiltControl,nativeBumperContact} from '../outputs/browser/arena-surfaces.mjs';
const evidence=JSON.parse(fs.readFileSync(new URL('./fixtures/native-arena-edges.json',import.meta.url)));
test('full trap surface matches 120 native grounded, airborne, lip and forced-fall callbacks',()=>{for(const c of evidence.surfaces){const a=nativeTrapSurface(c.actor,c.angle,c.tilt,c.tick,c.doorState,c.neighborFloor);for(const field of ['position','direction','temporary','pending','angle','doorState','falling'])assert.deepEqual(a[field],c.result[field],`${field}/${JSON.stringify(c.actor.position)}/${c.angle}`);}});
test('Second Chance held-door counter matches 600 native updates including release and re-press',()=>{for(const c of evidence.doorControls){let counter=c.initial,angle=0;for(const f of c.frames){const a=nativeDoorControl(counter,f.held);counter=a.counter;angle+=a.increment;assert.equal(counter,f.counter);assert.equal(angle,f.angle);}}});

test('Second Chance tilt steps and limits match original controller and terrain-prefix execution',()=>{for(const c of evidence.tilts){assert.equal(Math.sign(c.direction)*0x2666,c.increment);assert.equal(nativeTiltControl(c.angle,c.direction),c.result);}});
test('bumper contact matches 24 complete native callbacks including top contacts and jump clearance',()=>{for(const c of evidence.bumpers){const r=nativeBumperContact(c.actor,c.bumper);assert.equal(r.hit,c.hit);assert.equal(r.bumperFlags,c.bumperFlags);for(const field of ['direction','position','pending','floor','speed','velocity'])assert.deepEqual(r[field],c.result[field],`${field}/${c.actor.position[2]}/${c.actor.heading}`);}});

import {World,Q,GRAVITY} from '../outputs/browser/simulation.mjs';
function quiet(arena){const w=new World({arena});w.aiInput=()=>({});return w;}
test('bumper force is pending while reflection is integrated on the contact update',()=>{const w=quiet(1),p=w.players[0];p.x=Q/2;p.y=4*Q;p.vx=18000;w.step({});assert.equal(p.lastImpact.kind,'bumper');assert.equal(p.pending.x,13107);assert.ok(p.vx<0);assert.ok(p.x>Q/2);});
test('a high jump clears a bumper without its launch force or impact sound',()=>{const w=quiet(1),p=w.players[0];p.x=Q/2;p.y=4*Q;p.z=2*Q;w.step({});assert.equal(p.lastImpact,undefined);assert.equal(p.pending.x,0);assert.equal(w.events.some(e=>/^BUMPER/.test(e.name??'')),false);});
test('Trap Door north lip reflects grounded motion instead of letting the marble pass through',()=>{const w=quiet(8),p=w.players[0];w.door.rawAngle=0x300000;p.x=1.5*Q;p.y=Math.round(1.9*Q);p.z=w.floor(p.x,p.y);p.vy=18000;w.step({});assert.ok(p.y<2*Q-p.radius);assert.ok(p.vy<0);});
test('Second Chance tilt takes effect in the next early terrain phase',()=>{const w=quiet(8);w.eliminate(w.players[0]);w.step({x:1});assert.equal(w.tiltAngle,0);assert.equal(w.pendingTilt,1);w.step({x:1});assert.equal(w.tiltAngle,0x2666);assert.equal(w.tilt,0);w.step({});assert.equal(w.tiltAngle,0x4ccc);assert.ok(w.tilt>0);});
test('Second Chance controllers share effect creation order and run after players',()=>{const w=quiet(8);w.eliminate(w.players[1]);w.eliminate(w.players[0]);const p=w.players[0],seen=[];const old=w.updatePlayer.bind(w);w.updatePlayer=a=>{seen.push(w.door.rawAngle);old(a);};w.step({charge:true});assert.deepEqual(seen,[0,0]);assert.equal(p.doorCounter,89);assert.equal(w.door.rawAngle,0x10000);});

import {nativeMul} from '../outputs/browser/fixed-math.mjs';
test('trap surface followed by native integration matches 120 original position/displacement results',()=>{for(const c of evidence.surfaces){const r=nativeTrapSurface(c.actor,c.angle,c.tilt,c.tick,c.doorState,c.neighborFloor),v=r.direction.map((d,n)=>nativeMul(d,c.actor.speed)+r.temporary[n]);v[2]=Math.max(v[2],c.actor.floor-r.position[2]);assert.deepEqual(v,c.result.integratedVelocity);assert.deepEqual(r.position.map((p,n)=>p+v[n]),c.result.integratedPosition);}});
test('crossing from a trap leaf to its rim keeps native displacement until the next surface update',()=>{const w=quiet(8),p=w.players[0];w.door.rawAngle=0x80000;p.x=1.5*Q;p.y=2*Q-100;p.z=w.floor(p.x,p.y);p.vy=18000;const priorZ=p.z;w.step({});assert.ok(p.y>2*Q);assert.ok(p.z<0);assert.ok(p.z<=priorZ+100);});
