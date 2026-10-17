// Original433fd0/433d00 mesh cache, movement and41a6e0 line callback.
import {nativeMul,nativeCos,nativeSin,nativeNormalize} from './fixed-math.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativeProjectilePriority} from './planar-projectiles.mjs';
import {nativeLinePixels} from './line-raster.mjs';
const screamMesh=[[-16384,0,65536,65536],[16384,0,65536,65536],[65536,0,49152,65536],[65536,0,16384,65536],[16384,0,0,65536],[-16384,0,0,65536],[-65536,0,16384,65536],[-65536,0,49152,65536]];
const scaledScreamMesh=scale=>screamMesh.map(([x,y,z,w])=>[nativeMul(x,scale),y,nativeMul(z,scale),w]);
function screamMove(position,direction,speed){const velocity=direction.map(v=>nativeMul(v,speed)),normal=nativeNormalize(...velocity,{x:direction[0],y:direction[1],z:direction[2]});return {position:position.map((v,i)=>(v+velocity[i])|0),direction:Object.values(normal.dir),speed:normal.speed};}
export function nativeScreamVisualBirth(position,angle,frameRandom,matrix){const rotation=[0,0,(angle+0x400000)|0],scale=0x51e;return {...screamMove(position,[nativeCos(angle),nativeSin(angle),0],0x70a3),rotation,scale,color:(frameRandom&31)+160,removePending:false,priority:nativeProjectilePriority(position[1],position[2]),vertices:scaledScreamMesh(scale),projected:nativeMeshProjection(screamMesh,position,rotation,matrix)};}
export function nativeScreamVisualStep(state,matrix,floor){const projected=nativeMeshProjection(state.vertices,state.position,state.rotation,matrix),scale=state.scale+0xa3d,position=[state.position[0],state.position[1],floor],movement=screamMove(position,state.direction,state.speed);return {...state,...movement,projected,scale,color:state.color+2,removePending:scale>0x8000,vertices:scaledScreamMesh(scale),priority:nativeProjectilePriority(movement.position[1],movement.position[2])};}
export function nativeScreamPixels(visual,visit){for(let i=0;i<8;i++){const a=visual.projected[i],b=visual.projected[(i+1)%8];nativeLinePixels([a[0]>>16,a[1]>>16,b[0]>>16,b[1]>>16],d=>visit(d,visual.color&255));}}
