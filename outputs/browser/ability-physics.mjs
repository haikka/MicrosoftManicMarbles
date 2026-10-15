import tables from './tables.mjs';
import {nativeTargetAcquisition} from './target-acquisition.mjs';
import {nativeDistance} from './contact-surfaces.mjs';
import {nativeMul,nativeCos,nativeSin} from './fixed-math.mjs';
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
