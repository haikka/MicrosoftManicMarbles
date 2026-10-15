/* Native projectile0x4322d0/0x4330c0/0x4353b0 motion and milk tracking.
   Collision dispatch is deliberately outside these two stages. */
import {nativeMul,nativeNormalize,nativeHeading,nativeCos,nativeSin} from './fixed-math.mjs';
export function nativeProjectileMotion(actor){
 const velocity=actor.direction.map((v,n)=>(nativeMul(v,actor.speed)+(actor.pending?.[n]??0))|0);
 const motion=nativeNormalize(...velocity,{x:actor.direction[0],y:actor.direction[1],z:actor.direction[2]});
 return {position:actor.position.map((v,n)=>(v+velocity[n])|0),direction:[motion.dir.x,motion.dir.y,motion.dir.z],speed:motion.speed,velocity,pending:[0,0,0]};
}
export const nativeMilkMotion=nativeProjectileMotion;
export function nativeMilkTracking(actor,angle,target,tick){
 const direction=[...actor.direction],pending=[...(target?.pending??[0,0,0])];
 if(target&&(tick&1)){
  // 0x4355e2 reads transform+4: the first RAW mesh vertex (-.45,+.45).
  const next=nativeHeading(target.position[0]-(actor.position[0]-0x7333),target.position[1]-(actor.position[1]+0x7333));
  if(Math.abs(angle-next)<=0x2a0000)angle=next;
  direction[0]=nativeCos(angle);direction[1]=nativeSin(angle);
  if(target.position[2]<actor.position[2])pending[2]-=606;
  else if(target.position[2]>actor.position[2])pending[2]+=606;
 }
 return {angle,direction,targetPending:pending};
}

import {nativePlatformSide} from './platform-glass.mjs';
export function nativePlatformProjectile(actor,e,tick,angle,target){
 const position=[...actor.position],direction=[...actor.direction],result={position,direction,angle,target,remove:false,lower:false};
 if(e.height<=position[2])return result;
 const edge=65536+Math.trunc(actor.diameter/2);
 if(Math.abs(position[0]-e.x)>edge||Math.abs(position[1]-e.y)>edge)return result;
 if(actor.species===0x102){direction[0]=direction[1]=0;return result;}
 if(actor.species===0x1be||actor.species===0x1c0){result.remove=true;return result;}
 if(actor.species!==0x1bc)return result;
 const side=nativePlatformSide(actor,e,tick);
 if(side.hit){result.position=side.position;result.direction=side.direction;result.lower=side.lower;result.target=-2;result.angle=nativeHeading(side.direction[0],side.direction[1]);}
 return result;
}
