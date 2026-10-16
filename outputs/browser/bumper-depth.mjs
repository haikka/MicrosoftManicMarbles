import {BUMPER_FACES} from './bumper-geometry-data.mjs';
import {nativePriorityChange} from './draw-order.mjs';
const bumperFacePriority=(y,face)=>((((y+face.priorityOffset+0x100000)&0xfffff804)<<7)|0x226)>>>0;
export function nativeBumperDepthStart(y){const priorities=new Map(BUMPER_FACES.map(f=>[f.face,bumperFacePriority(y,f)])),order=BUMPER_FACES.map(f=>f.face).reverse().sort((a,b)=>priorities.get(a)-priorities.get(b));return{priorities,order};}
export function nativeBumperDepthStep(state,y){for(const face of BUMPER_FACES)nativePriorityChange(state,face.face,bumperFacePriority(y,face));}
