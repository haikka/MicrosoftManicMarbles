import {GLASS_SHARD_MESHES} from './glass-shards.mjs';
import {nativeMeshProjection} from './camera.mjs';
import {nativePriorityChange} from './draw-order.mjs';
//43b320 copies the parent's visual, then fixes its source to damage frame1.
// Birth retains the parent's previous rectangle until43b1f0 first projects it.
export function nativeGlassShardVisualBirth(position,quad,brightness){
 return {priority:(((((position[1]+0x100000)&0xfffff804)<<7)|0x240)>>>0),flags:0,brightness,sourceOffset:0x14040,quad:quad.map(p=>p.slice())};
}
export function nativeGlassShardVisualStep(shard,cameraMatrix){
 const projected=nativeMeshProjection(GLASS_SHARD_MESHES[shard.mesh],shard.position,shard.rotation,cameraMatrix);
 const depth=((shard.position[1]+0x100000)&0xfffff800)<<7,height=(shard.position[2]+0x100000)>>11;
 return {...shard.visual,priority:(depth|height)>>>0,quad:projected.map(p=>[p[0]>>16,p[1]>>16])};
}
export function nativeGlassShardNode(shard){return {...shard.visual,callback:'0x41a530',strideLog2:8,uv:[[0,0],[31<<16,0],[31<<16,31<<16],[0,31<<16]]};}
export function nativeGlassShardDepthInsert(state,shard){const id=shard.objectId,priority=shard.visual.priority;state.priorities.set(id,priority);const index=state.order.findIndex(other=>state.priorities.get(other)>=priority);state.order.splice(index<0?state.order.length:index,0,id);}
export function nativeGlassShardDepthStep(state,shard){nativePriorityChange(state,shard.objectId,shard.visual.priority);}
// Merge the recovered chip history into an already depth-sorted mixed list.
// Preserve other objects' existing slots until their global history is ported;
// mixing chip-rank and creation-ID comparisons in one comparator creates cycles.
export function mergeGlassShardTies(items){
 for(let start=0;start<items.length;){let end=start+1;while(end<items.length&&items[end].priority===items[start].priority)end++;
  const slots=[];for(let i=start;i<end;i++)if(items[i].chipRank!==undefined)slots.push(i);
  const chips=slots.map(i=>items[i]).sort((a,b)=>a.chipRank-b.chipRank);slots.forEach((slot,i)=>{items[slot]=chips[i];});start=end;
 }return items;
}
