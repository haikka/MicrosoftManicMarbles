import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {nativeProjectileFrame} from '../outputs/browser/ability-physics.mjs';
import {nativeProjectileMotion} from '../outputs/browser/projectile-physics.mjs';
import {nativeBoundaryMask} from '../outputs/browser/perimeter-physics.mjs';
import {nativeHeading,nativeSin,nativeCos} from '../outputs/browser/fixed-math.mjs';
const fixture=JSON.parse(fs.readFileSync(new URL('./fixtures/native-projectile-flight.json',import.meta.url)));
test('951 original spit/bubble updates match full 3D normalization, pending gravity, homing, bounds, floor-following and lifetime',()=>{
 for(const c of fixture.cases){let state={...structuredClone(c.actor),temporary:[0,0,0],velocity:[0,0,0],frame:c.kind==='spit'?54:55,age:c.age,angle:c.angle,remove:false};
  for(const step of c.steps){state.age++;
   if(c.kind==='bubble'&&state.age>=61)state.remove=true;
   else{
    if(c.kind==='bubble'){
     if(!(step.tick&7)&&c.tracking){const next=nativeHeading(c.target[0]-state.position[0],c.target[1]-state.position[1]);if(Math.abs(state.angle-next)<=0x2a0000)state.angle=next;state.direction[0]=nativeCos(state.angle);state.direction[1]=nativeSin(state.angle);}
     state.speed=0x2852+(step.frameRandom&8191);
    }
    state.frame=nativeProjectileFrame(c.kind,state.age);state={...state,...nativeProjectileMotion(state)};state.remove=!!nativeBoundaryMask(8,...state.position.slice(0,2),c.kind==='spit'?0x7333:0x9999);
    if(c.kind==='spit'){state.pending[2]-=1212;state.remove||=state.position[2]<0;}else state.position[2]=0;
   }
   assert.deepEqual(state,step.result,JSON.stringify({kind:c.kind,actor:c.actor,step}));
  }
 }
});
