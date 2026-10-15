import {nativeCos} from './fixed-math.mjs';
import {nativeCameraMatrix} from './camera.mjs';
//0x42ed40 replaces the ordinary controller on blast. Its extra CRT draw
// precedes the priority100 player entry callbacks, affecting their headings.
export function nativeNukeCamera(camera,shake,tick,frameRandom,random){
 const eye=camera.eye.slice(),target=camera.target.slice(),up=camera.up.slice();let remaining=shake.remaining;
 if(remaining){remaining--;const delta=(tick&1)?shake.amplitude:-shake.amplitude;eye[2]+=delta;target[2]+=delta;}
 eye[2]+=frameRandom&0x12665;eye[1]+=Math.trunc(nativeCos(tick<<21)/2);eye[0]+=(random&0x7fff)-0x4000;
 return {camera:{eye,target,up,matrix:nativeCameraMatrix(eye,target,up),dirty:true},shake:{...shake,remaining}};
}
