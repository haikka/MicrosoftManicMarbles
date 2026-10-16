import {CORNERS_GEOMETRY,CORNERS_INITIAL_ORDER} from './corners-geometry-data.mjs';
import {nativePriorityChange} from './draw-order.mjs';
export function nativeCornersDepthStart(){return{order:CORNERS_INITIAL_ORDER.map(n=>n.address),priorities:new Map(CORNERS_INITIAL_ORDER.map(n=>[n.address,n.priority]))};}
export function nativeCornersDepthStep(state,elevators){
 const floor=CORNERS_GEOMETRY[0];for(const offset of [0xcf8,0xd70,0x10b8,0x1130])nativePriorityChange(state,floor.address+offset,0x40001e0);
 for(const object of CORNERS_GEOMETRY.slice(1)){
  const p=elevators.find(e=>e.x===object.position[0]&&e.y===object.position[1]);if(!p)continue; // Isolated physics fixtures can omit arena objects.
  for(const node of [...object.nodes].sort((a,b)=>a.address-b.address)){const face=(node.address-object.address-0x54)/0x78,offset=[0,0,0x20000,0][face];nativePriorityChange(state,node.address,(((((p.y+offset+0xf0000)&0xfffff800)<<7)|((p.height+0x100000)>>11)))>>>0);}
 }
}
