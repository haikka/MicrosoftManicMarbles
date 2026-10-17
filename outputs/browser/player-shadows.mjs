import {nativeMeshProjection} from './camera.mjs';
//416a70 runs after input but before animation, terrain, contacts and movement.
export function nativeShadowVertices(z,floor,diameter,offsets=[0,0]){
 const shrink=Math.min(0x4000,(z-floor)>>4),half=Math.trunc(diameter/2),low=shrink-half,high=half-shrink,leftZ=offsets[1]+floor-z,rightZ=offsets[0]+floor-z;
 return [[low,low,leftZ,65536],[high,low,rightZ,65536],[high,high,rightZ,65536],[low,high,leftZ,65536]];
}
//419220 uses the pre-movement raw plane and the post-movement transform.
export function nativeShadowQuad(vertices,position,meshDiameter,cameraMatrix){
 const p=nativeMeshProjection([[0,0,0,65536],[meshDiameter,0,0,65536],...vertices],position,[0,0,0],cameraMatrix),width=(p[1][0]-p[0][0])|0,half=Math.trunc(width/2),left=p[2],right=p[3];
 return [[left[0]>>16,(left[1]-half)>>16],[right[0]>>16,(right[1]-half)>>16],[right[0]>>16,right[1]>>16],[left[0]>>16,left[1]>>16]];
}
