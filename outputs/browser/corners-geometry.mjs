import {CORNERS_GEOMETRY} from './corners-geometry-data.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativeMeshBinding} from './mesh-bindings.mjs';
// Original4270e0/40c8f0 floor and40d1a0/40d370 platform geometry.
export function nativeCornersNodes(world){
 const result=[];
 for(let objectIndex=0;objectIndex<CORNERS_GEOMETRY.length;objectIndex++){
  const object=CORNERS_GEOMETRY[objectIndex],platform=objectIndex?world.elevators.find(p=>p.x===object.position[0]&&p.y===object.position[1]):null;
  if(objectIndex&&!platform)throw Error('Missing native 4 Corners platform state');
  const vertices=object.vertices.map((v,i)=>objectIndex&&i<4?[v[0],v[1],platform.height,v[3]]:v),projected=nativeMeshProjection(vertices,object.position,[0,0,0],world.camera.matrix);
  for(const template of object.nodes){
   const node={...template,uv:template.uv.map(p=>p.slice())};
   if(!objectIndex)node.quad=nativeMeshBinding(projected,template.indices,{kind:'gridQuad',flags:template.flags,quad:template.quad}).quad;
   else{
    const face=template.indices[0]===0&&template.indices[1]===1?0:template.indices[0]===2?1:template.indices[0]===3?2:3;
    const geometry=nativeMeshBinding(projected,template.indices,{kind:'indexedQuad',flags:template.flags&0x7fffffff,quad:template.quad});Object.assign(node,geometry);
    if((platform.height<1&&face!==0)||node.quad[1][0]<node.quad[0][0])node.flags=(node.flags|0x80000000)>>>0;
    if(face!==0){const v=Math.trunc(platform.height*65536/0x24000)<<6;node.uv[2][1]=v;node.uv[3][1]=v;}
   }
   result.push(node);
  }
 }
 const byId=new Map(result.map(n=>[n.address,n]));return world.cornersDepth.order.map(id=>({...byId.get(id),priority:world.cornersDepth.priorities.get(id)}));
}
