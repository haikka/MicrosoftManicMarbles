import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeNormalize,nativeMul} from '../outputs/browser/fixed-math.mjs';
import {World,Q,MAX_SPEED,GRAVITY} from '../outputs/browser/simulation.mjs';
const vectors=JSON.parse(fs.readFileSync(new URL('./fixtures/native-normalization.json',import.meta.url),'utf8'));
const idle={x:0,y:0,charge:false,jump:false,offense:false,defense:false};
function quiet(arena=8){const w=new World({arena,character:0});w.aiInput=()=>({...idle});w.players.forEach((p,i)=>{p.x=(-5+i*3)*Q;p.y=5*Q;p.z=w.floor(p.x,p.y)??0;p.input={...idle};});return w;}
test('translated normalization matches 270 executions of the actual x86 helper',()=>{assert.equal(vectors.length,270);for(const v of vectors)assert.deepEqual(nativeNormalize(...v.input,v.previous),{speed:v.speed,dir:v.dir},String(v.input));});
test('signed fixed multiply preserves arithmetic shifts and low-word wrap',()=>{assert.equal(nativeMul(-1,1),-1);assert.equal(nativeMul(0x7fffffff,0x7fffffff),-65536);});
test('friction reduces the 3D speed scalar and therefore affects airborne velocity',()=>{const w=quiet(),p=w.players[0];p.z=3*Q;p.vx=10000;p.vz=10000;w.normalizeMotion(p);const before=p.motion.speed;w.updatePlayer(p);assert.ok(p.vx<10000);assert.ok(p.vz<10000);assert.equal(p.pending.z,GRAVITY);assert.ok(p.motion.speed<before);});
test('zero normalized speed retains direction but does not drift',()=>{const w=quiet(),p=w.players[0];p.vx=2;p.vz=0;w.normalizeMotion(p);const x=p.x;w.updatePlayer(p);assert.equal(p.x,x);assert.equal(p.vx,0);});
test('speed cap applies to the post-update 3D scalar rather than clipping an impulse before motion',()=>{const w=quiet(),p=w.players[0];p.pending.x=40000;p.pending.z=19005;const x=p.x;w.updatePlayer(p);assert.equal(p.x-x,40000);assert.equal(p.motion.speed,MAX_SPEED);const first=p.vx;w.updatePlayer(p);assert.ok(p.vx<first);assert.ok(p.motion.speed<=MAX_SPEED);});
test('fully raised elevator rims queue the original outward lip impulse',()=>{const w=quiet(5),p=w.players[0],e=w.elevators[1];e.height=e.target=0x24000;e.kind=0x5001;e.mode='raised';p.x=e.x+0xc000;p.y=e.y;p.z=e.height;w.updatePlayer(p);assert.equal(p.pending.x,204);});
test('elevator top callback omits ordinary friction while outside floor retains it',()=>{const w=quiet(5),p=w.players[0],e=w.elevators[1];p.x=e.x;p.y=e.y;p.z=0;p.vx=10000;w.updatePlayer(p);assert.equal(p.vx,9998);p.x=0;p.y=4*Q;p.vx=10000;p.vy=p.vz=0;w.updatePlayer(p);assert.equal(p.vx,9861);});
test('player-phase projectile force precedes capture steering regardless of effect creation order',()=>{for(const olderCapture of [false,true]){const w=quiet(),[a,b,owner]=w.players;a.x=-Q;a.y=b.y=5*Q;b.x=0;owner.input.x=1;if(olderCapture)w.capturePlayer(b,owner.slot);w.offense(a);if(!olderCapture)w.capturePlayer(b,owner.slot);w.tick=3;const shot=w.projectiles[0];shot.x=b.x-0x6000;shot.y=b.y;w.projectileContacts(b);w.updateEffects();assert.equal(b.pending.x,23592+655);}});

test('flatten suppresses planar integration even when capture queued a steering impulse',()=>{const w=quiet(),p=w.players[0];p.pending.x=655;p.pending.z=2621;const x=p.x;w.step({defense:true});assert.equal(p.x,x);assert.equal(p.vx,0);assert.equal(p.vz,2621);});
