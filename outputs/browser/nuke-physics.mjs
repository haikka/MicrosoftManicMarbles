/* Native nuke flight0x436290, blast entry0x4160d0, actor0x415fc0 and
   end-controller0x436030/0x436010 plus list delay0x439140. */
import {nativeHeading,nativeCos,nativeSin,nativeMul} from './fixed-math.mjs';
export function nativeNukeEntry(position,random){const angle=nativeHeading(position[0],position[1]),component=nativeCos(angle);return {speed:0xa147,direction:[component,component,0x3333+(random&0x1fff)],floor:-99*65536};}
export function nativeNukeActor(state,gravity=-2424){
 const velocity=state.direction.map((v,n)=>nativeMul(v,state.speed)+state.temporary[n]);
 if(state.solid===false)velocity[0]=velocity[1]=0;
 if(velocity[2]< -99*65536-state.position[2])velocity[2]= -99*65536-state.position[2];
 return {position:state.position.map((v,n)=>(v+velocity[n])|0),speed:state.speed,direction:[...state.direction],velocity,temporary:[...state.temporary],pending:[state.pending[0],state.pending[1],(state.pending[2]+gravity)|0]};
}
export function nativeNukeFlight(state,tick){const dx=nativeMul(nativeSin(tick<<18),state.amplitude),dz=Math.abs(dx)-0xe14;return {state:{...state,x:(state.x+dx)|0,z:(state.z+dz)|0,amplitude:dx===0?state.amplitude-Math.trunc(state.amplitude/4):state.amplitude},velocity:[dx,dz]};}
export function nativeNukeEnd(context){
 const next={...context};if(next.finished)return next;
 if(next.delay>0)next.delay--;else if(next.closing)next.finished=true;else if(next.phase<11)next.phase++;else{next.closing=true;next.delay=90;}
 return next;
}
