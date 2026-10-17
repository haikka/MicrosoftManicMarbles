import {nativeProject,nativePlayerQuad} from './camera.mjs';
//0x430b30 stores the pre-integration pose;0x430990 reuses the owner's
// transform, restores world position, but leaves its projected vertices stale.
export function nativeAfterimageStep(image,meshDiameter,cameraMatrix){
 const brightness=image.brightness-2;return {...image,brightness,age:image.age+1,removePending:brightness<32,...(image.flags===undefined?{}:{flags:brightness<32?(image.flags|0x80000000)>>>0:image.flags}),projected:nativeProject(image.position,cameraMatrix),quad:nativePlayerQuad(image.position,meshDiameter,cameraMatrix)};
}

export const nativeAfterimagePriority=y=>((((y+0x100000)&0xfffff804)|4)<<7)>>>0;
export const nativeSpritePriority=(y,z,flags=0x3c)=>(((((y+0x100000)&0xfffff800)<<7)|((z+0x110000)>>11)|(flags&0xf00000ff))>>>0);
export function nativeAfterimageBirth(p,objectId,readyTick){return {objectId,owner:p.slot,species:p.id,position:[p.x,p.y,p.z],frame:p.displayFrame??p.frame,flags:((p.visual?.flags??((p.visual?.scaled?64:0)|4|(p.captureWarp?128:0)))|0x100)>>>0,visual:{scale:[...(p.visual?.scale??[0,0])],scaled:!!p.visual?.scaled},quad:p.visual?.quad?.map(point=>[...point])??null,drawPriority:nativeAfterimagePriority(p.y),brightness:64,age:4,readyTick,removePending:false};}
