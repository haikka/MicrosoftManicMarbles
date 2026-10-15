import tables from './tables.mjs';
import {nativeTargetAcquisition} from './target-acquisition.mjs';
import {nativeDistance} from './contact-surfaces.mjs';
import {nativeMul,nativeCos,nativeSin,nativeHeading,nativeNormalize} from './fixed-math.mjs';
/* Original0x419830 enlarge branch. Diameter stays an integer; radius may be .5. */
export function nativeEnlarge(diameter,counter,reset,window,active){
 if(!active)return {diameter,active,meshDiameter:diameter};
 const threshold=reset-window;
 if(counter>threshold)diameter=Math.min(0x15999,diameter+0x5a1);
 else if(counter<threshold){diameter=Math.max(0xe666,diameter-0x5a1);if(diameter===0xe666)active=false;}
 return {diameter,active,meshDiameter:diameter};
}

// Original sprite callback0x4181e0; the collision diameter is NOT the mesh width.
export function nativeFlattenAnimation(state){
 let {phase,closing,active,direction,speed,diameter}=state,meshDiameter=0x11999,solid=closing,hiddenAuxiliary=true;
 direction=[...direction];
 if(!closing){if(phase<0x310000||phase>0x350000)phase=0x310000;else if(phase+0x8000<0x350001)phase+=0x8000;}
 else{phase-=0x8000;if(phase<0x310000){phase=0;closing=false;active=false;direction=[0,0,65536];speed=0x1999;meshDiameter=0xe666;hiddenAuxiliary=false;}}
 return {phase,solid,active,closing,direction,speed,meshDiameter,diameter,hiddenAuxiliary};
}

//0x4322d0 creator metadata+0xd8,0x4353b0+0xc4,0x433500+0xdc.
export const nativeProjectileFrame=(kind,age)=>kind==='spit'?54+age%3:kind==='milk'?49+age%3:55;

//0x416f60: first directional slot wins even if its shield rejects the force.
export function nativeScreamPulse(slot,mask,actors,flags=0,tick=0){
 const aim=nativeTargetAcquisition(slot,mask,actors.map(a=>a?.present?a.position:null),flags);
 const pending=actors.map(a=>[...a.pending]),waves=(tick&3)===0?[aim.angle]:[];
 let target=-1;
 if(aim.found){target=aim.flags&3;const victim=actors[target];
  if(!(victim.blocksScream&&victim.activeDefense)){
   const source=actors[slot].position,position=victim.position,distance=nativeDistance(position[0]-source[0],position[1]-source[1]).distance;
   const force=tables.screamForces[Math.max(0,Math.min(0x100000,distance-65536))>>17];
   pending[target][0]=nativeMul(nativeCos(aim.angle),force);pending[target][1]=nativeMul(nativeSin(aim.angle),force);
  }
 }
 return {flags:aim.flags,pending,waves,target};
}

//0x415290/0x42abe0; input tables0x44c458/0x44c488 scaled by0x4151a0.
export function nativeRollingAnimation(state){
 const {direction,speed,mask,phase,jumpStarted,inputScale=0x20}=state;
 let drift=[...state.drift],heading=nativeDistance(direction[0],direction[1]).angle,bearing=heading,visualSpeed=speed;
 if(mask===0||state.lastMask!==mask)drift=[0,0];
 else{
  const index=({0x400:1,0x800:2,0x100:4,0x500:5,0x900:6,0x200:8,0x600:9,0xa00:10})[mask]??0;
  const dx=[0,-65536,65536,0,0,-46333,46333,0,0,-46333,46333][index],dy=[0,0,0,0,-65536,-46333,-46333,0,65536,46333,46333][index];
  drift=[(drift[0]+nativeMul(dx,inputScale))|0,(drift[1]+nativeMul(dy,inputScale))|0];
  const x=(drift[0]+nativeMul(direction[0],speed))|0,y=(drift[1]+nativeMul(direction[1],speed))|0;
  bearing=nativeHeading(x,y);visualSpeed=nativeNormalize(x,y,0).speed;
 }
 const sector=(((bearing>>16)+15)&0xe0)>>5,base=tables.directionFrames[sector*2],sign=tables.directionFrames[sector*2+1];
 let step=tables.phaseRates[Math.min(15,visualSpeed>>>11)]*(sign<0?-1:1);if(jumpStarted)step=step<0?-0x18000:0x18000;
 let nextPhase=(phase+step)|0;if(nextPhase>=0xc0000)nextPhase-=0xc0000;else if(nextPhase<0)nextPhase+=0xc0000;
 return {base,step:step|0,phase:nextPhase,drift,lastMask:mask,heading};
}

//0x4392b0/0x4235f0/0x423690: spit stays1000 (new equal nodes first),
// milk/bubble/controllers move down to200 after its existing equal nodes.
export function nativeEffectOrder(objects){
 return [...objects].sort((a,b)=>((a.kind==='spit')-(b.kind==='spit'))||((a.kind==='spit')?b.objectId-a.objectId:a.objectId-b.objectId));
}

//0x439140 caches next before invoking the player callback.
export const nativeSpawnDeferred=(slot,lastSlot,following200)=>slot===lastSlot&&!following200;
//0x433d00 /0x435360. These non-solid200 nodes still affect later traversal.
export function nativePassiveEffect(kind,value,targetPresent=true){
 if(kind==='screamWave'){value+=0xa3d;return {value,removePending:value>0x8000,particle:false};}
 value++;return {value,removePending:value>=8||!targetPresent,particle:value<8&&targetPresent};
}
