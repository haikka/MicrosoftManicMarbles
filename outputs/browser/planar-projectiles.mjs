import {nativeMeshProjection} from './camera.mjs';
import {nativeMeshBinding} from './mesh-bindings.mjs';
// Actual raw meshes at 0x44e1b8 (spit) and 0x44e2b8 (milk).
const projectilePlane=[[-29491,29491,0,65536],[29491,29491,0,65536],[29491,-29491,0,65536],[-29491,-29491,0,65536]];
export const nativeProjectilePriority=(y,z)=>((((y+0x100000)&0xfffff800)<<7)|((z+0x100000)>>11))>>>0;
export function nativePlanarProjectileVisual(position,rotation,matrix,previous={flags:0,quad:[[0,0],[0,0],[0,0],[0,0]]}){
 return nativeMeshBinding(nativeMeshProjection(projectilePlane,position,[0,0,rotation],matrix),[0,1,2,3],{kind:'directQuad',...previous});
}
