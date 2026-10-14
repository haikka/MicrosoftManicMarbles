/* Translated platform and glass callbacks; see PLATFORM_GLASS_FIDELITY.md. */
import {nativeMul} from './fixed-math.mjs';
import {nativeReflection} from './contact-surfaces.mjs';
const TERRAIN_UNIT=65536,PLATFORM_MAX=0x24000;
export function nativePlatformTop(actor,e){
 const position=[...actor.position],pending=[...(actor.pending??[0,0,0])],result={position,pending,floor:e.height,raise:false};
 if(e.height<position[2]){pending[2]-=2424;return result;}position[2]=e.height;
 if(e.kind===0x5001){const dx=position[0]-e.x,dy=position[1]-e.y;if(dx< -0xb332)pending[0]=Math.trunc((dx+0xb333)/16);else if(dx>=0xb333)pending[0]=Math.trunc((dx-0xb333)/16);else if(dy>=0xb333)pending[1]=Math.trunc((dy-0xb333)/16);else if(dy< -0xb332)pending[1]=Math.trunc((dy+0xb333)/16);}
 result.raise=e.kind===0x5002;return result;
}
export function nativePlatformSide(actor,e,tick){
 const position=[...actor.position],direction=[...actor.direction],result={position,direction,lower:false,hit:false};
 if(e.height<=position[2])return result;const radius=Math.trunc(actor.diameter/2),edge=radius+TERRAIN_UNIT,[x,y]=position,dx=x-e.x,dy=y-e.y;
 if(Math.abs(dx)>edge||Math.abs(dy)>edge)return result;
 if(direction[0]<1&&e.x+TERRAIN_UNIT<=x+radius){direction[0]=Math.abs(direction[0]);position[0]=e.x+edge;}
 else if(direction[0]>=0&&x-radius<=e.x-TERRAIN_UNIT){direction[0]=(-Math.abs(direction[0]))|0;position[0]=e.x-edge;}
 else if(direction[1]>=0&&y-radius<=e.y-TERRAIN_UNIT){direction[1]=(-Math.abs(direction[1]))|0;position[1]=e.y-edge;}
 else if(direction[1]<=0&&y+radius>=e.y+TERRAIN_UNIT){direction[1]=Math.abs(direction[1]);position[1]=e.y+edge;}
 else return result;
 result.hit=true;result.lower=e.kind===0x5001&&tick>300;return result;
}
export function nativePlatformUpdate(e){
 if(e.mode==='raise_finish')return {height:e.height,kind:0x5001,mode:'raised'};
 if(e.mode==='lower_finish')return {height:e.height,kind:0x5002,mode:'lowered'};
 if(e.mode==='rising'){const height=e.height+Math.min(0x4000,PLATFORM_MAX-e.height);return {height,kind:0x5004,mode:height>=PLATFORM_MAX?'raise_finish':'rising'};}
 if(e.mode==='lowering'){const height=e.height-Math.min(0x4000,e.height);return {height,kind:0x5003,mode:height<=0?'lower_finish':'lowering'};}
 return {height:e.height,kind:e.kind,mode:e.mode};
}
export function nativeGlassImpact(actor,glass){
 const position=[...actor.position],direction=[...actor.direction],pending=[...(actor.pending??[0,0,0])],result={position,direction,pending,speed:actor.speed,damage:glass.damage,amplitude:0,wobbleStep:0,shards:0,hit:false};
 if(actor.species>8||position[2]-actor.floor>0xe666||position[2]<0)return result;
 const radius=Math.trunc(actor.diameter/2),extent=radius+0x1999;
 // The represented Bumpers panels face the original north boundary.
 if(position[1]+radius<=glass.y||position[0]+extent<glass.x||glass.x+TERRAIN_UNIT<position[0]-extent)return result;
 position[1]=glass.y-radius;result.hit=true;
 const enlarged=actor.species===2&&actor.diameter>0xe666;
 result.damage+=Math.min(0x8000,actor.speed*(enlarged?2:1)+(enlarged?0x147a:0x28f));result.amplitude=nativeMul(actor.speed,enlarged?0x1c000:0xc000);result.wobbleStep=enlarged?0x1eb8:0x1999;result.shards=(actor.speed>0x2666?1:0)+(actor.speed>0x451e?1:0);
 if(result.damage<0x13334){const reflected=nativeReflection(actor,-glass.normal,0x3333);direction.splice(0,3,...reflected.direction);pending.splice(0,3,...reflected.pending);}
 return result;
}
export function nativeGlassPhase(glass){
 const cap=glass.damage>=0x13334?0xff0000:glass.damage>=0xb334?0x20000:glass.damage>=0x3334?0x10000:0;
 const phase=Math.min(cap,glass.phase+glass.step);return {phase,active:(phase>>16)<glass.frameCount};
}
