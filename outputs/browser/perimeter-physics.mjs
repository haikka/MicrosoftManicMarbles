/* Arena-selected predicates0x439520/0x40c700/0x427ab0 and reflection0x427950. */
const B=0x80000;
export const nativeSurfaceCell=(x,y)=>[Math.max(0,Math.min(17,(x+0x90000)>>16)),Math.max(0,Math.min(17,(y+0x90000)>>16))];
export function nativeBoundaryMask(arena,x,y,r){
 let mask=0;
 if(arena===1){if(x-r<=-B)mask=0x10;else if(x+r>=B)mask=0x20;if(y-r<=-B)mask|=4;else if(y+r>B)mask|=x+r< -0x40000||x-r>0x40000?8:0x80;return mask;}
 if(arena===5){if(x-r< -0x60000||x+r>0x60000){if(y-r< -0x7ffff)mask=0x40;else if(y+r>0x7ffff)mask=0x80;}if(y-r< -0x5ffff||y+r>0x5ffff){if(x-r< -0x7ffff)mask|=0x10;else if(x+r>0x7ffff)mask|=0x20;}if(mask)return mask;}
 if(x-r< -B)mask=1;else if(x+r>B)mask=2;if(y-r< -B)mask|=4;else if(y+r>B)mask|=8;return mask;
}
export function nativeBoundary(actor,arena){
 const position=[...actor.position],direction=[...actor.direction],r=Math.trunc(actor.diameter/2),mask=nativeBoundaryMask(arena,position[0],position[1],r);
 if((mask&15)&&(arena===8||position[2]>=0)){
  if(mask&1){direction[0]=Math.abs(direction[0]);position[0]=Math.max(position[0],-B+r);}else if(mask&2){direction[0]=(-Math.abs(direction[0]))|0;position[0]=Math.min(position[0],B-r);}
  if(mask&4){direction[1]=Math.abs(direction[1]);position[1]=Math.max(position[1],-B+r);}else if(mask&8){direction[1]=(-Math.abs(direction[1]))|0;position[1]=Math.min(position[1],B-r);}
 }
 return {mask,position,direction,speed:actor.speed};
}
export function nativeExteriorCallback(arena,x,y){
 const [cx,cy]=nativeSurfaceCell(x,y);
 if(arena===1)return cx===0||cx===17||cy===17?'drop4':null;
 if(arena===5){if(((cx===0||cx===17)&&(cy<5||cy>12))||((cy===0||cy===17)&&(cx<5||cx>12)))return 'drop0';}
 return null;
}

import {nativeMul} from './fixed-math.mjs';
export function nativeFallActor(state,gravity=-2424){
 const temporary=[...state.temporary];temporary[2]=(temporary[2]+2*gravity)|0;
 const velocity=state.direction.map((v,n)=>(nativeMul(v,state.speed)+temporary[n])|0);
 if(state.solid===false)velocity[0]=velocity[1]=0;
 if(velocity[2]< -99*65536-state.position[2])velocity[2]= -99*65536-state.position[2];
 const position=state.position.map((v,n)=>(v+velocity[n])|0);
 return {position,speed:state.speed,direction:[...state.direction],velocity,temporary,pending:[...state.pending],remove:state.remove||position[2]< -0xa0000};
}
