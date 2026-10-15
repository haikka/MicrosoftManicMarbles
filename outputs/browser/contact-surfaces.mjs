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
// 0x422d70: direction changes now; the extra force is queued for next update.
export function nativeReflection(actor,angle,factor=0x8000){
 const direction=[...actor.direction],pending=[...(actor.pending??[0,0,0])];
 if(angle===0)direction[0]=Math.abs(direction[0]);
 else if(angle===0x800000)direction[0]=-Math.abs(direction[0]);
 else if(angle===0x400000)direction[1]=Math.abs(direction[1]);
 else if(angle===0xc00000)direction[1]=-Math.abs(direction[1]);
 else{const reflected=angle*2+0x800000-actor.heading,scale=direction[2]<0x290?65536:fixedSqrt((nativeMul(direction[0],direction[0])+nativeMul(direction[1],direction[1]))|0);direction[0]=nativeMul(nativeCos(reflected),scale);direction[1]=nativeMul(nativeSin(reflected),scale);}
 if(factor){const force=factor<0?factor:nativeMul(factor,actor.speed);pending[0]-=nativeMul(force,nativeCos(angle));pending[1]-=nativeMul(force,nativeSin(angle));}
 return {direction,pending,speed:actor.speed,velocity:[...(actor.velocity??[0,0,0])]};
}
export function nativeBodyResponse(a,b,angle){
 const shieldA=(a.flags&0x10)&&(a.active&0x800),shieldB=(b.flags&8)&&(b.active&0x800);
 const unchanged=p=>({direction:[...p.direction],pending:[...(p.pending??[0,0,0])],speed:p.speed,velocity:[...(p.velocity??[0,0,0])]});
 if(shieldA)return {a:unchanged(a),b:nativeReflection(b,angle),reflected:'b'};
 if(shieldB)return {a:nativeReflection(a,angle),b:unchanged(b),reflected:'a'};
 const result=nativeOrdinaryContact(a,b,angle);result.a.pending=[...(a.pending??[0,0,0])];result.b.pending=[...(b.pending??[0,0,0])];return result;
}
// 0x421060, including the original asymmetric left-leaf numerator.
export function nativeTrapHeight(x,doorAngle,tiltAngle){
 const tiltCos=nativeCos(tiltAngle),tiltTan=Math.trunc(nativeSin(tiltAngle)*65536/tiltCos),left=x<0;
 const angle=left?doorAngle-tiltAngle:doorAngle+tiltAngle,cosine=nativeCos(angle);
 const ratio=cosine<0x100?0x1f40000:Math.trunc(nativeSin(left?doorAngle:angle)*65536/cosine);
 return nativeMul(left?-131072:131072,tiltTan)-nativeMul(left?x+131072:131072-x,ratio);
}
// Grounded portion of 0x421240. Pressure mutates the shared angle per player.
export function nativeTrapPressure(actor,temporary,doorAngle,tiltAngle,tick){
 const x=actor.position[0];let contribution=nativeMul(Math.abs(x+131072),(doorAngle>>6)+0x4a3d);
 contribution=tick<180?0:Math.max(0x4ccc,contribution);const angle=doorAngle+contribution;
 const slope=tiltAngle+(x<0?-angle:angle),sine=nativeSin(slope),cosine=nativeCos(slope),tangent=Math.abs(cosine)>0x100?Math.trunc(sine*65536/cosine):0x3e70000;
 return {angle,...nativeSlope(actor,temporary,{sine,cosine,tangent})};
}

//0x421e40 early branches: a solid, unfolding Wiggly kicks the other actor.
// These pending XYZ writes replace the descending/ordinary response entirely.
export function nativeUnfoldContact(a,b,angle){
 if((a.active&0x20)&&(a.flags&8))return {actor:'b',pending:[Math.trunc(nativeCos(angle+0x800000)/32),Math.trunc(nativeSin(angle+0x800000)/32),0x11eb]};
 if((b.active&0x20)&&(b.flags&8))return {actor:'a',pending:[Math.trunc(nativeCos(angle)/32),Math.trunc(nativeSin(angle)/32),0x11eb]};
 return null;
}
