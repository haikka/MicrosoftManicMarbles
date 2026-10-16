import {TRAP_ARENA} from './trap-arena-data.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativeMeshBinding} from './mesh-bindings.mjs';
import {nativeCos,nativeSin,nativeMul} from './fixed-math.mjs';
// Original421930 bends the raw inner edges, then rotates the entire door with
// the floor. This is different from adding x*tan(tilt) to a fixed-width floor.
export function nativeTrapDoorVertices(angle){
 const vertices=TRAP_ARENA.doorVertices.map(v=>v.slice()),cos=nativeCos(angle),z=(-2*nativeSin(angle))|0;
 for(const i of [1,2]){vertices[i][0]=2*cos-0x20000;vertices[i][2]=z;}
 for(const i of [4,7]){vertices[i][0]=2*(0x10000-cos);vertices[i][2]=z;}
 return vertices;
}
export function nativeTrapDoorLight(angle,tilt){
 return [Math.max(0x20000,nativeMul(nativeCos(-tilt-angle-0x200000),0x200000)+0x190000),Math.min(0x3c0000,nativeMul(nativeCos(-tilt-0x200000+angle),0x200000)+0x190000)];
}
export function nativeTrapArenaNodes(world){
 const rotation=[0,-world.tiltAngle,0],matrix=world.camera.matrix,floor=nativeMeshProjection(TRAP_ARENA.vertices,TRAP_ARENA.position,rotation,matrix),door=nativeMeshProjection(nativeTrapDoorVertices(world.door.rawAngle),[0,0,0],rotation,matrix);
 const nodes=TRAP_ARENA.nodes.map(n=>({...n,...nativeMeshBinding(floor,n.indices,{kind:'gridQuad',flags:n.flags})}));
 //420f50 hides the four floor cells beneath the hinged panels after binding.
 for(const i of [27,28,35,36])nodes[i].flags=(nodes[i].flags|0x80000000)>>>0;
 //421bc0 inserts left then right; equal-priority new nodes precede old ones.
 return nodes.reverse().concat(TRAP_ARENA.panels.map(n=>({...n,...nativeMeshBinding(door,n.indices,{kind:'directQuad',flags:n.flags})})).reverse());
}
