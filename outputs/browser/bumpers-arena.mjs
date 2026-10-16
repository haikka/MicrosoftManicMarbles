import {BUMPERS_ARENA} from './bumpers-arena-data.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativeMeshBinding} from './mesh-bindings.mjs';
import {nativeGlassVertices,nativeGlassVisualStart} from './glass-visuals.mjs';
export function nativeBumpersArenaNodes(world){
 const projected=nativeMeshProjection(BUMPERS_ARENA.vertices,BUMPERS_ARENA.position,[0,0,0],world.camera.matrix),nodes=BUMPERS_ARENA.nodes.map(n=>({...n,quad:nativeMeshBinding(projected,n.indices,{kind:'gridQuad',flags:n.flags}).quad}));
 for(const template of BUMPERS_ARENA.glass){const g=world.glassPanels.find(p=>p.x===template.position[0]&&p.y===template.position[1]);if(!g?.active)continue;const visual=g.visual??nativeGlassVisualStart(),vertices=nativeGlassVertices(g.normal,visual),quad=nativeMeshProjection(vertices,[g.x,g.y,0],[0,0,0],world.camera.matrix).map(p=>[p[0]>>16,p[1]>>16]);nodes.push({...template,flags:template.flags&0x7fffffff,quad,brightness:visual.brightness,sourceOffset:template.sourceOffset+(g.phase>>16)*32});}
 return nodes;
}
