/* Original0x4044b0 creation,0x403fa0 bumper and0x4041e0 platform controls. */
export const nativeSecondChanceBindings=(arena,death)=>arena===1?[1-death]:arena===5?(death===0?[4,3]:[2,1]):[death];
export function nativeBumperControl(origin,offset,mask){
 const dx=mask&0x400?-0x2147:mask&0x800?0x2147:0,dy=mask&0x100?-0x2147:mask&0x200?0x2147:0;
 const next=[...offset];if(dx||dy){next[0]=Math.max(-0x30000,Math.min(0x30000,next[0]+dx));next[1]=Math.max(-0x20000,Math.min(0x20000,next[1]+dy));}
 return {offset:next,position:origin.map((v,n)=>v+next[n])};
}
export function nativePlatformControl(context,kinds,charge){
 const counter=Math.max(0,context.counter-1),result={counter,phase:context.phase,commands:[null,null]};
 if(charge&&counter===0){result.counter=16;result.phase=context.phase?0:1;result.commands=kinds.map(k=>result.phase?(k>0x5001&&k<0x5004?'rising':null):k===0x5001||k===0x5004?'lowering':null);}
 return result;
}
