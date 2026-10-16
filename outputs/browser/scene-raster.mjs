import {nativeIndexedQuad} from './quad-raster.mjs';
import {nativeIndexedSprite,nativeIndexedMask,nativeIndexedWarp} from './indexed-effects.mjs';
// Compose recovered native draw nodes into a top-origin indexed framebuffer.
// Node ordering, geometry and bitmap bindings must be supplied by the caller.
export function nativeSceneRaster(buffer,nodes,sources,{tick,shade}){
 for(const node of nodes){
  if(node.flags&0x80000000)continue;
  const source=sources.get(node.sourceBitmap);if(!source)throw new Error(`Missing native bitmap: ${node.sourceBitmap}`);
  const mode={'0x41a440':'transparent','0x41a500':'opaque','0x43a570':'opaque','0x41a530':'mask'}[node.callback];
  if(mode){nativeIndexedQuad(buffer,source,{quad:node.quad,uv:node.uv,strideLog2:node.strideLog2,offset:node.sourceOffset},{mode,brightness:node.brightness,table:shade.table});continue;}
  if(node.callback!=='0x41a6c0')throw new Error(`Unsupported native raster callback: ${node.callback}`);
  const geometry={quad:node.quad,scale:node.scale,flags:node.flags,scaled:!!(node.flags&64),uvMax:node.uv[1][0],offset:node.sourceOffset,stride:1<<node.strideLog2};
  if(node.flags&0x100)nativeIndexedMask(buffer,source,geometry,node.brightness,shade.table);
  else if(node.flags&0x80)nativeIndexedWarp(buffer,source,geometry,tick);
  else nativeIndexedSprite(buffer,source,geometry);
 }
 return buffer;
}
