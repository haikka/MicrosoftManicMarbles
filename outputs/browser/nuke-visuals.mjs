// Original436640 constructor,436290 flight binding and435f50 rays/icon.
import {NUKE_GEOMETRY} from './nuke-geometry-data.mjs';
import {nativeSin,nativeCos,nativeMul} from './fixed-math.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativeMeshBinding} from './mesh-bindings.mjs';
import {nativeLinePixels} from './line-raster.mjs';
import {nativeQuadPixels} from './quad-raster.mjs';
import {nativeMaskPixels} from './indexed-effects.mjs';
export function nativeNukeVisualStart(){return {vertices:NUKE_GEOMETRY.vertices.map(p=>p.slice()),projected:Array.from({length:35},()=>[0,0,0,0]),nodes:Array.from({length:33},(_,i)=>({priority:i<32?0xa0000000:0x10000000,flags:0,sourceOffset:i<32?i:0x140e0,quad:[[0,0],[0,0],[0,0],[0,0]]}))};}
export function nativeNukeVisualStep(state,tick,matrix,previous=nativeNukeVisualStart()){
 const dx=nativeMul(nativeSin(tick<<18),state.amplitude),vertices=NUKE_GEOMETRY.vertices.map(p=>p.slice());
 for(let i=0;i<16;i++)vertices[i]=[nativeMul(nativeCos(i*0x100000),0xe666-dx*5),nativeMul(nativeSin(i*0x100000),0xe666-dx*5),dx*5,65536];
 const projected=nativeMeshProjection(vertices,[state.x,state.y,state.z],[0,0,0],matrix);
 const nodes=previous.nodes.map((node,i)=>{const next={...node,...nativeMeshBinding(projected,i<32?NUKE_GEOMETRY.indices[i]:[33,34],{kind:i<32?'indexedQuad':'billboard',flags:node.flags,quad:node.quad})};if(i<32&&next.quad[0][0]<next.quad[1][0])next.flags=(next.flags|0x80000000)>>>0;return next;});
 return {vertices,projected,nodes};
}
export function nativeNukePixels(visual,arena,playfield,visit,part='all'){
 if(part==='all'){nativeNukePixels(visual,arena,playfield,visit,'icon');nativeNukePixels(visual,arena,playfield,visit,'body');return;}
 const colors=NUKE_GEOMETRY.colors[arena];
 if(part!=='icon')for(let i=31;i>=0;i--){const n=visual.nodes[i];if(n.flags&0x80000000)continue;nativeQuadPixels({quad:n.quad,uv:[[0,0],[65536,0],[65536,65536],[0,65536]],strideLog2:0,offset:i},(d,index)=>{const value=colors[index]??0;if(value)visit(d,value);});}
 if(part==='body')return;
 const icon=visual.nodes[32];if(icon.flags&0x80000000)return;
 for(let i=0;i<16;i+=2)nativeLinePixels([visual.projected[i][0]>>16,visual.projected[i][1]>>16,visual.projected[33][0]>>16,visual.projected[33][1]>>16],d=>visit(d,233));
 const width=Math.abs(icon.quad[1][0]-icon.quad[0][0]);
 nativeMaskPixels({quad:icon.quad.map(([x,y])=>[x,y-width]),uvMax:31<<16,stride:256,flags:icon.flags,offset:icon.sourceOffset},(d,index)=>{const value=playfield[index]??0;if(value)visit(d,value);});
}
