/* Recovered defensive action selector 0x411230 and charge tracking 0x417310.
   Navigation/attack policy remains reconstructed; this is not the full AI FSM. */
export function nativeDefenseChoice(id,cool,grounded,random){
 if(cool.some(c=>c!==0))return null;
 const mask={0:1,2:7,5:3,8:3}[id];if((random&mask)===0)return {state:2,mask:2,duration:60};
 if((id===0||id===5)&&!grounded)return null;
 return {state:{0:0x2000,2:0x40000,5:0x200000,8:0x10000}[id],mask:0x20,duration:id===2?60:null};
}
export function nativeChargeTracking(current,target,remaining,reset,window){
 if(window<reset-remaining)return {active:false,remaining:Math.min(remaining,reset-window),angle:current};
 if(target===null)return {active:true,remaining,angle:null};
 const delta=(target-current)|0;let angle=null;
 if(Math.abs(delta)<=0x600000)angle=delta>0x200000?current-0x200000:delta< -0x200000?current+0x200000:target;
 return {active:true,remaining,angle};
}
