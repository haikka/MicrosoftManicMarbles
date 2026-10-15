import {nativeCos,nativeSin,nativeMul} from './fixed-math.mjs';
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

// Ordinary scene0x42e1e0, bounds0x42d9e0 and zoom0x42e0c0.
// Inputs are the PREVIOUS player callbacks' stored first projected vertices.
// The first winner handoff shares this one-player branch; subsequent winner,
// intro/nuke cameras and shake use separate callbacks.
export function nativeTrackCamera(state,players,tick){
 const eye=state.eye.slice(),target=state.target.slice(),up=state.up.slice();let dirty=false;
 if(tick>=200&&(players.length>=1&&players.length<=3)){
  const bounds=[0x1400000,0x1400000,null,-65536,-65536,null,0x1400000,0x1400000,null,-65536,-65536,null];
  for(const p of players){const [x,y]=p.projected;if(x<bounds[0]){bounds[0]=x;bounds[1]=p.position[0];}if(x>bounds[3]){bounds[3]=x;bounds[4]=p.position[0];}if(y<bounds[6]){bounds[6]=y;bounds[7]=p.position[1];}if(y>bounds[9]){bounds[9]=y;bounds[10]=p.position[1];}}
  const spanX=(bounds[4]-bounds[1])|0;
  if(spanX<0xb0000){const step=Math.trunc(((Math.trunc(spanX/2)-target[0])+bounds[1])/16);if(step){eye[0]=(eye[0]+step)|0;target[0]=(target[0]+step)|0;dirty=true;}}
  else{const step=-Math.trunc(eye[0]/16);if(step){eye[0]=(eye[0]+step)|0;target[0]=(target[0]+step)|0;}}
  const spanY=(bounds[10]-bounds[7])|0;
  if(spanY<0xb0000){const step=Math.trunc(((Math.trunc(spanY/2)-target[1])+bounds[7])/16);if(step){eye[1]=(eye[1]+step)|0;target[1]=(target[1]+step)|0;dirty=true;}}
  else{const step=-Math.trunc(target[1]/16);if(step){eye[1]=(eye[1]+step)|0;target[1]=(target[1]+step)|0;dirty=true;}}
  if(players.length<=2){const margin=Math.min(0x12c0000-bounds[3],bounds[0],0xdc0000-bounds[9],bounds[6]),step=Math.trunc((0x340000-margin)/64);
   if(step<0){eye[1]=Math.max(0xdc000,(eye[1]+(step>>1))|0);eye[2]=Math.max(0x68000,(eye[2]+step)|0);dirty=true;}
   else if(step>0){eye[1]=Math.min(0x140000,(eye[1]+(step>>1))|0);eye[2]=Math.min(0x130000,(eye[2]+step)|0);dirty=true;}
  }
 }
 if(tick<3&&players.length>0)dirty=true;
 return {eye,target,up,matrix:dirty?nativeCameraMatrix(eye,target,up):state.matrix.slice(),dirty};
}

// Primary sprite deformation0x419220 followed by0x419830. The scalar is
// sampled before end-update normalization. Cleared scale flags retain values.
export function nativePlayerDeformation({speciesFlags,z,floor,vz,jumpStarted,activeDefense,speed,offenseReset,offenseCounter},previous={scale:[0,0],scaled:false}){
 let scale=previous.scale.slice(),scaled=false;
 if(vz!==0&&z>floor+0x666){const x=Math.max(0xe0,Math.min(0x120,(nativeMul(vz,0xcc0000)>>16)+0x100));scale=[x,0x200-x];scaled=true;}
 if(jumpStarted){scale=[0x136,0xca];scaled=true;}
 if((speciesFlags&0x1bc620)===0x20000){if(offenseReset-5<offenseCounter){const x=offenseReset-offenseCounter+0x100;scale=[x,0x200-x];scaled=true;}else scaled=false;}
 if((speciesFlags&0x429da)===0x40&&activeDefense){const x=Math.min(0x50,speed>>7)+0xe6;scale=[x,0x200-x];scaled=true;}
 return {scale,scaled};
}
// Solid raster bounds from0x41a790. Scaling is anchored at the raw rectangle's
// minimumX/minimumY; the final row reversal makes minimumY the displayed foot.
export function nativeSpriteDisplayRect(quad,visual={scale:[0,0],scaled:false}){
 let width=Math.abs(quad[1][0]-quad[0][0]),height=Math.abs(quad[2][1]-quad[1][1]);if(visual.scaled){width=Math.imul(visual.scale[0],width)>>8;height=Math.imul(visual.scale[1],height)>>8;}
 return [Math.min(quad[0][0],quad[1][0]),240-Math.min(quad[1][1],quad[2][1])-height,width,height];
}

// Object rotation0x41d030 and matrix product0x40b230, row-major Rx*Ry*Rz.
const meshIdentity=()=>[65536,0,0,0,0,65536,0,0,0,0,65536,0,0,0,0,65536];
const meshMultiply=(a,b)=>a.map((_,i)=>{const row=i&~3,col=i&3;return (nativeMul(a[row],b[col])+nativeMul(a[row+1],b[col+4])+nativeMul(a[row+2],b[col+8])+nativeMul(a[row+3],b[col+12]))|0;});
export function nativeObjectMatrix(position,rotation){
 const [x,y,z]=rotation,rx=meshIdentity(),ry=meshIdentity(),rz=meshIdentity();
 if(x){rx[5]=rx[10]=nativeCos(x);rx[6]=nativeSin(x);rx[9]=-nativeSin(x);}
 if(y){ry[0]=ry[10]=nativeCos(y);ry[2]=-nativeSin(y);ry[8]=nativeSin(y);}
 if(z){rz[0]=rz[5]=nativeCos(z);rz[1]=nativeSin(z);rz[4]=-nativeSin(z);}
 const matrix=meshMultiply(meshMultiply(rx,ry),rz);matrix.splice(12,3,...position);return matrix;
}
export function nativeMeshProjection(vertices,position,rotation,cameraMatrix){const matrix=meshMultiply(nativeObjectMatrix(position,rotation),cameraMatrix);return vertices.map(v=>nativeProject(v,matrix));}
