/* Typed translations of 0x4227d0 (ordinary trial contacts) and 0x427f10.
   Native x86 regression fixtures: scripts/emulate_contact_surfaces.py. */
import {nativeMul,nativeNormalize,nativeHeading,nativeCos,nativeSin} from './fixed-math.mjs';
export const fixedSqrt=value=>value>=0?(Math.trunc(Math.sqrt(value|0))<<8):0;
export function nativeOrdinaryContact(a,b,angle){
 const va=a.direction.slice(0,2).map(d=>nativeMul(d,a.speed*(a.species===2&&a.diameter>0xe666?2:1))),vb=b.direction.slice(0,2).map(d=>nativeMul(d,b.speed*(b.species===2&&b.diameter>0xe666?2:1)));
 const dx=(va[0]-vb[0])|0,dy=(va[1]-vb[1])|0,speed=fixedSqrt((nativeMul(dx,dx)+nativeMul(dy,dy))|0),relativeAngle=nativeHeading(dx,dy),magnitude=Math.abs(nativeMul(speed,nativeCos(relativeAngle-angle)));
 const ix=nativeMul(nativeCos(angle),magnitude),iy=nativeMul(nativeSin(angle),magnitude);
 function result(actor,x,y){const velocity=[x|0,y|0,actor.velocity?.[2]??0],n=nativeNormalize(...velocity,{x:actor.direction[0],y:actor.direction[1],z:actor.direction[2]});return {velocity,speed:n.speed,direction:[n.dir.x,n.dir.y,n.dir.z]};}
 return {a:result(a,va[0]-ix,va[1]-iy),b:result(b,vb[0]+ix,vb[1]+iy),magnitude};
}
export function nativeSlope(actor,temporary,{sine,cosine,tangent}){
 const direction=[...actor.direction],temp=[...temporary],pending=[0,0,0];let z=actor.position[2];const floor=actor.floor??0;
 if(z<floor)z=floor;
 if(z>floor+0x1999){pending[2]=-2424;return {direction,temporary:temp,pending,z};}
 temp[0]=nativeMul(cosine,temp[0]);
 const numerator=0x10000-nativeMul(direction[1],direction[1]),denominator=nativeMul(tangent,tangent)+0x10000;
 let dx=fixedSqrt(Math.trunc(numerator*65536/denominator)|0);if(direction[0]<0)dx=-dx;
 direction[0]=dx;direction[2]=nativeMul(dx,tangent);
 const enlarged=actor.species===2&&actor.diameter>0xe666;
 temp[0]-=nativeMul(nativeMul(cosine,sine),2424)*(enlarged?2:1);temp[2]+=nativeMul(temp[0],tangent);
 return {direction,temporary:temp,pending,z};
}
export function nativeDistance(x,y){
 const ax=Math.abs(x),ay=Math.abs(y),angle=nativeHeading(x,y);
 if(!y)return {distance:ax,angle:x>=0?0:0x800000};if(!x)return {distance:ay,angle:y>=0?0x400000:0xc00000};
 const component=Math.abs(ax<ay?nativeSin(angle):nativeCos(angle));return {distance:component>0x100?Math.trunc((ax<ay?ay:ax)*65536/component):Math.abs(ax<ay?y:x),angle};
}
