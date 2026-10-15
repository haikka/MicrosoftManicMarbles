import {nativeMul} from './fixed-math.mjs';
// Camera-only normalization0x41c150/0x41c9d0 uses a different scale from
// velocity normalization. Preserve each fixed multiply and signed truncation.
const cameraDot=(a,b)=>(nativeMul(a[0],b[0])+nativeMul(a[1],b[1])+nativeMul(a[2],b[2]))|0;
function cameraUnit(v){const sum=cameraDot(v,v),length=Math.trunc(Math.sqrt(sum))<<8;if(!length)return v.slice();const inverse=Math.trunc(0x100000000/length);return v.map(x=>nativeMul(x,inverse));}
export function nativeCameraMatrix(eye,target,up){
 const forward=cameraUnit(target.map((v,i)=>(v-eye[i])|0)),dot=cameraDot(up,forward),vertical=cameraUnit(up.map((v,i)=>(v-nativeMul(dot,forward[i]))|0));
 const right=[(nativeMul(forward[1],vertical[2])-nativeMul(forward[2],vertical[1]))|0,(nativeMul(forward[2],vertical[0])-nativeMul(forward[0],vertical[2]))|0,(nativeMul(forward[0],vertical[1])-nativeMul(forward[1],vertical[0]))|0];
 return [right[0],vertical[0],forward[0],0,right[1],vertical[1],forward[1],0,right[2],vertical[2],forward[2],0,-cameraDot(eye,right)|0,-cameraDot(eye,vertical)|0,-cameraDot(eye,forward)|0,65536];
}
export function nativePerspectiveFactor(depth,focal=0x1e00000){
 if(depth>=0x41&&depth<=0x5d0041){const index=(((depth-0x41)&0xfffffe7f)>>7)>>>2;return Math.trunc(focal*65536/(0x1040+index*0x8000))<<6;}
 const denominator=depth<<10;if(!denominator)throw new RangeError('Native projection divides by zero at this depth');return Math.trunc(focal*65536/denominator)<<10;
}
export function nativeProject(point,matrix,focal=0x1e00000){
 const transformed=[0,1,2,3].map(k=>(matrix[12+k]+nativeMul(point[0],matrix[k])+nativeMul(point[1],matrix[4+k])+nativeMul(point[2],matrix[8+k]))|0),factor=nativePerspectiveFactor(transformed[2],focal);
 return [(0xa00000-nativeMul(transformed[0],factor))|0,(0x780000+nativeMul(transformed[1],factor))|0,transformed[2],transformed[3]];
}
//0x42e690 returns the normal scene to this pose after the introductions.
// Up is the persistent vector produced by0x420ba0 at scene construction.
export const NORMAL_CAMERA={eye:[0,0x140000,0x130000],target:[0,0,0],up:[0,-47514,45138]};
export const NORMAL_CAMERA_MATRIX=nativeCameraMatrix(NORMAL_CAMERA.eye,NORMAL_CAMERA.target,NORMAL_CAMERA.up);

// Primary player quad0x419220 (also0x419e90): width is projected mesh
// vertex1 minus vertex0, not the physical collision diameter.
export function nativePlayerQuad(position,meshDiameter=0xe666,matrix=NORMAL_CAMERA_MATRIX){
 const translated=matrix.slice();for(let k=0;k<4;k++)translated[12+k]=(matrix[12+k]+nativeMul(position[0],matrix[k])+nativeMul(position[1],matrix[4+k])+nativeMul(position[2],matrix[8+k]))|0;
 const a=nativeProject([0,0,0],translated),b=nativeProject([meshDiameter,0,0],translated),width=(b[0]-a[0])|0,half=Math.trunc(width/2),left=(a[0]-half)>>16,right=(a[0]+half)>>16,top=(a[1]+width)>>16,bottom=a[1]>>16;
 return [[left,top],[right,top],[right,bottom],[left,bottom]];
}
