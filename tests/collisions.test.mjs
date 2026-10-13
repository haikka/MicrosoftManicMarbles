import test from 'node:test';
import assert from 'node:assert/strict';
import {World,Q,MAX_SPEED} from '../outputs/browser/simulation.mjs';
const idle={x:0,y:0,charge:false,jump:false,offense:false,defense:false};
function fixture(arena=8){const w=new World({arena});w.aiInput=()=>({...idle});w.players.forEach((p,i)=>{p.x=(-5+i*3)*Q;p.y=5*Q;p.z=w.floor(p.x,p.y)??0;});return w;}
test('incoming impulse cannot move a player farther than the planar speed cap in one tick',()=>{const w=fixture(),p=w.players[0];p.x=p.y=-3*Q;p.vx=MAX_SPEED*3;const x=p.x;w.step(idle);assert.ok(p.x-x<=MAX_SPEED+1);});
test('solid wall correction preserves velocity already pointing inward',()=>{const w=fixture(),p=w.players[0];p.x=8*Q-p.radius+5000;p.vx=-10000;w.boundary(p);assert.equal(p.vx,-10000);assert.equal(p.x,8*Q-p.radius);});
test('a marble shoved against a solid wall stays inside after the collision phase',()=>{const w=fixture(),[a,b]=w.players;const limit=8*Q-a.radius;a.x=limit-100;a.y=3*Q;a.vx=0;b.x=a.x-Q/2;b.y=a.y;b.vx=10000;w.step(idle);assert.ok(a.x<=8*Q-a.radius);assert.ok(b.x<=8*Q-b.radius);});
test('head-on equal-size impact transfers normal momentum without adding energy',()=>{const w=fixture(),[a,b]=w.players;a.x=a.y=0;b.x=Q/2;b.y=0;a.vx=10000;a.vy=3000;b.vx=0;b.vy=3000;w.collide(a,b);assert.equal(a.vx,0);assert.equal(b.vx,10000);assert.equal(a.vy,3000);assert.equal(b.vy,3000);});
test('separating or co-moving overlaps do not create a fresh launch',()=>{for(const velocities of [[-10000,10000],[5000,5000]]){const w=fixture(),[a,b]=w.players;a.x=a.y=0;b.x=Q/2;b.y=0;[a.vx,b.vx]=velocities;w.collide(a,b);assert.deepEqual([a.vx,b.vx],velocities);}});
test('three-marble contacts remain finite and bounded through full stepping',()=>{const w=fixture();for(const [i,p] of w.players.entries()){p.x=(i-1)*Q/3;p.y=3*Q;p.vx=i%2?MAX_SPEED:-MAX_SPEED;}for(let i=0;i<30;i++){w.step(idle);for(const p of w.players)assert.ok(Math.hypot(p.vx,p.vy)<=MAX_SPEED+2);}});
test('open Bumpers edges remain open while protected back wall stays solid',()=>{const w=fixture(1),p=w.players[0];p.x=9*Q;p.vx=1000;w.boundary(p);assert.equal(p.x,9*Q);p.x=0;p.y=-9*Q;p.vy=-10000;w.boundary(p);assert.equal(p.y,-8*Q+p.radius);assert.ok(p.vy>0);});
test('glancing collisions transfer only the normal component',()=>{const w=fixture(),[a,b]=w.players;a.x=a.y=0;b.x=Q/2;b.y=Q/2;a.vx=10000;a.vy=-8000;b.vx=b.vy=0;w.collide(a,b);assert.ok(Math.hypot(b.vx,b.vy)<1500);assert.ok(Math.abs((a.vx-a.vy)-18000)<3);});
test('flattened and airborne marbles can intentionally avoid a normal bump',()=>{for(const airborne of [false,true]){const w=fixture(),[a,b]=w.players;a.x=a.y=0;b.x=Q/2;b.y=0;a.vx=10000;if(airborne)b.z=3*Q;else a.defTime=20;w.collide(a,b);assert.equal(a.vx,10000);assert.equal(b.vx,0);}});
