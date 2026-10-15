/* Original 0x421240 trap surface and 0x404420 Second Chance door control.
   See ARENA_EDGE_FIDELITY.md for fixture scope and remaining scheduling limits. */
import {nativeMul,nativeCos,nativeSin,nativeHeading} from './fixed-math.mjs';
import {nativeTrapPressure,nativeReflection,nativeDistance} from './contact-surfaces.mjs';
const SURFACE_UNIT=65536;
export function nativeTrapSurface(actor,doorAngle,tiltAngle,tick,doorState,neighborFloor=0){
 const position=[...actor.position],direction=[...actor.direction],temporary=[...(actor.temporary??[0,0,0])],pending=[...(actor.pending??[0,0,0])],radius=Math.trunc(actor.diameter/2),floor=actor.floor;
 let result={position,direction,temporary,pending,angle:doorAngle,doorState,falling:false},[x,y,z]=position;
 const gap=4*(SURFACE_UNIT-nativeCos(doorAngle));
 if(x-radius> -gap&&x+radius<gap&&z< -0x17fff){direction[0]=direction[1]=0;result.falling=true;return result;}
 if(z<=floor+0x1999){
  if(doorState===-1)result.doorState=1;
  const slope=nativeTrapPressure(actor,temporary,doorAngle,tiltAngle,tick);
  result.angle=slope.angle;position[2]=slope.z;direction.splice(0,3,...slope.direction);temporary.splice(0,3,...slope.temporary);for(let n=0;n<3;n++)pending[n]+=slope.pending[n];
  if(position[2]>=0)return result;
  const north=y+radius>=0x20001&&direction[1]>0,south=y-radius<=-0x20001&&direction[1]<0;
  if(!north&&!south)return result;
  if(radius<=neighborFloor-floor){position[1]=north?0x20000-radius:radius-0x20000;direction[1]=-direction[1];return result;}
  const planar=nativeMul(north?direction[1]:-direction[1],actor.speed),fraction=Math.trunc(-floor*SURFACE_UNIT/radius),push=nativeMul(planar,fraction),vertical=nativeMul(planar,SURFACE_UNIT-fraction);
  pending[1]+=north?-push:push;pending[2]+=north?vertical:Math.trunc(vertical/4);return result;
 }
 if(direction[0]<1){if(x>0x20000-radius)position[0]=0x20000-radius;}else if(x< -0x20000-radius)position[0]=-0x20000-radius;
 if(direction[1]<1){if(y>0x20000-radius)position[1]=0x20000-radius;}else if(y< -0x20000-radius)position[1]=-0x20000-radius;
 pending[2]-=2424;return result;
}
export function nativeDoorControl(counter,held){
 if(!held)return {counter,increment:0};counter=counter===0?90:counter-1;return {counter,increment:counter>0?0x10000:0};
}
export function nativeTiltControl(angle,direction){return Math.max(-0xa0000,Math.min(0xa0000,angle+Math.sign(direction)*0x2666));}

export function nativeBumperContact(actor,bumper){
 const position=[...actor.position],pending=[...(actor.pending??[0,0,0])],direction=[...actor.direction],radius=Math.trunc(actor.diameter/2)+Math.trunc(bumper.diameter/2),dx=position[0]-bumper.x,dy=position[1]-bumper.y,{distance,angle}=nativeDistance(dx,dy);
 const result={hit:false,position,pending,direction,speed:actor.speed,velocity:[...(actor.velocity??[0,0,0])],floor:actor.floor,bumperFlags:0};
 if(position[2]>0x13333||distance>radius)return result;result.hit=true;
 if(position[2]>SURFACE_UNIT){result.floor=SURFACE_UNIT;pending[2]=0x4ccc;direction[0]=(-Math.trunc(nativeCos(angle)/8))|0;direction[1]=(-Math.trunc(nativeSin(angle)/8))|0;result.bumperFlags=2;return result;}
 const inward=nativeHeading(-dx,-dy),separation=radius+0x28f;
 position[0]=bumper.x-nativeMul(nativeCos(inward),separation);position[1]=bumper.y-nativeMul(nativeSin(inward),separation);
 const reflected=nativeReflection(actor,inward+0x800000,bumper.force);direction.splice(0,3,...reflected.direction);pending.splice(0,3,...reflected.pending);result.bumperFlags=1;return result;
}

//0x439d30: bumpers consume spit/milk; bubbles are repositioned without
// changing normalized direction or scalar speed. Velocity writes are transient.
export function nativeBumperProjectile(actor,bumper){
 const position=[...actor.position],velocity=[...(actor.velocity??[0,0,0])],radius=Math.trunc(actor.diameter/2)+Math.trunc(bumper.diameter/2),dx=position[0]-bumper.x,dy=position[1]-bumper.y;
 const result={hit:false,position,velocity,remove:false};
 if(Math.abs(dx)>radius||Math.abs(dy)>radius||position[2]>0x13333||nativeDistance(dx,dy).distance>radius)return result;
 result.hit=true;
 if([0x102,0x1bc,0x1c0].includes(actor.species)){result.remove=true;return result;}
 const angle=nativeHeading(-dx,-dy);position[0]=bumper.x-nativeMul(nativeCos(angle),radius+0x28f);position[1]=bumper.y-nativeMul(nativeSin(angle),radius+0x28f);
 velocity[0]=nativeMul(nativeCos(angle+0x800000),0x4000);velocity[1]=nativeMul(nativeSin(angle+0x800000),0x4000);return result;
}
