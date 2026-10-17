// Original434ff0 birth and434de0 callbacks. These non-solid droplets retain
// their birth depth key and inherited milk frame/UV flags through their lifetime.
import {nativeCos,nativeSin,nativeMul,nativeNormalize} from './fixed-math.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativeMeshBinding} from './mesh-bindings.mjs';
const milkParticleMesh=[[0,0,0,65536],[0x4ccc,0,0,65536]];
export function nativeMilkParticleStep(state,frameRandom,matrix){
 const age=state.age+1,scaleX=(frameRandom&63)+(86-age)*2,projected=nativeMeshProjection(milkParticleMesh,state.position,[0,0,0],matrix),velocity=state.direction.map((v,i)=>(nativeMul(v,state.speed)+state.pending[i]+(i===2?-2424:0))|0),motion=nativeNormalize(...velocity,{x:state.direction[0],y:state.direction[1],z:state.direction[2]});
 return {...state,age,removePending:age>10,position:state.position.map((v,i)=>(v+velocity[i])|0),direction:Object.values(motion.dir),speed:motion.speed,pending:[0,0,0],projected,quad:nativeMeshBinding(projected,[0,1],{kind:'billboard'}).quad,scale:[scaleX,512-scaleX]};
}
export function nativeMilkParticleBirth(position,angle,frameRandom,matrix,{flags=0,sourceOffset=0}={}){
 const directionAngle=angle+0x750000+(frameRandom&0x1fffff),state={position:[position[0]-0x7333,position[1],position[2]],age:0,removePending:false,priority:((((position[1]+0x100000)&0xfffff804)<<7)|0x220)>>>0,speed:0x12b0,direction:[nativeCos(directionAngle),nativeSin(directionAngle),0],pending:[0,0,(frameRandom&0x3fff)+0xf5c],flags:(flags|64)>>>0,sourceOffset};
 return nativeMilkParticleStep(state,frameRandom,matrix);
}
