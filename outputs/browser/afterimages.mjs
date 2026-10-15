import {nativeProject,nativePlayerQuad} from './camera.mjs';
//0x430b30 stores the pre-integration pose;0x430990 reuses the owner's
// transform, restores world position, but leaves its projected vertices stale.
export function nativeAfterimageStep(image,meshDiameter,cameraMatrix){
 const brightness=image.brightness-2;return {...image,brightness,age:image.age+1,removePending:brightness<32,projected:nativeProject(image.position,cameraMatrix),quad:nativePlayerQuad(image.position,meshDiameter,cameraMatrix)};
}
