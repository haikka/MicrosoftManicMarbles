// Original4306b0 planar charge marker and419780 Bertha overhead animation.
import {nativeCos,nativeSin,nativeMul} from './fixed-math.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativeMeshBinding} from './mesh-bindings.mjs';
export function nativeChargeVertices(angle,scale){const u=nativeMul(nativeCos(angle-0x400000),scale),v=nativeMul(nativeSin(angle-0x400000),scale);return [[-(u+v),u-v,0,65536],[u-v,v+u,0,65536],[u+v,v-u,0,65536],[v-u,-(v+u),0,65536]];}
export function nativeChargeVisual(position,vertices,matrix,previous={flags:0,quad:[[0,0],[0,0],[0,0],[0,0]]}){const projected=nativeMeshProjection(vertices,position,[0,0,0],matrix);return {vertices,projected,...nativeMeshBinding(projected,[0,1,2,3],{kind:'directQuad',...previous})};}
export function nativeBerthaOverlay(primaryQuad,phase){const step=0x7ae1,next=phase+step,offset=nativeMul(primaryQuad[1][0]-primaryQuad[0][0],0xa492);if(next>0x35ffff)phase-=0x50000;phase+=step;return {quad:primaryQuad.map(([x,y])=>[x,y+offset]),phase,frame:phase>>16};}
// Recover this actor-local equal-key history without imposing a non-transitive
// comparator on other objects' existing global draw slots.
export function mergeActorAuxiliaryTies(items){for(let start=0;start<items.length;){let end=start+1;while(end<items.length&&items[end].priority===items[start].priority)end++;const groups=new Map();for(let i=start;i<end;i++){const pair=items[i].actorPair;if(!pair)continue;const slots=groups.get(pair.slot)??[];slots.push(i);groups.set(pair.slot,slots);}for(const slots of groups.values()){const nodes=slots.map(i=>items[i]).sort((a,b)=>a.actorPair.rank-b.actorPair.rank);slots.forEach((slot,i)=>items[slot]=nodes[i]);}start=end;}return items;}
