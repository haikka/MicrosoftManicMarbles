/* Recovered defensive action selector 0x411230 and charge tracking 0x417310.
   Steering/target/action helpers are translated below. Root routing and action-choice
   policy remain hybrid; this is not the full AI FSM. */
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

import {nativeMul} from './fixed-math.mjs';
import {fixedSqrt} from './contact-surfaces.mjs';
export const nativeAIDistance=(a,b)=>fixedSqrt((nativeMul(a[0]-b[0],a[0]-b[0])+nativeMul(a[1]-b[1],a[1]-b[1]))|0);
export function nativeTargetChoice(slot,mode,live,current,random,distances){
 if(!(live&(1<<slot)))return 0;if(mode===1&&current<0)mode=3;
 let selected=-1;
 if(mode===2){selected=random&3;if(selected===slot)selected=(selected+1)&3;if(!(live&(1<<selected)))mode=3;}
 if(mode===3){selected=-1;for(let n=0;n<4;n++)if(n!==slot&&(live&(1<<n))&&(selected<0||distances[n]<distances[selected]))selected=n;}
 return selected<0?slot:selected;
}
export function nativeSteering(actor,goal,flags=2,tick=0){
 if((flags&8)&&!(flags&1)&&(tick&1))return 0;
 let [gx,gy]=goal;const h=actor.hazard,prior=actor.previousHazard;
 if(h<0x30000&&(flags&0x10)&&actor.skill>2&&h<prior){
  const mx=actor.position[0]-actor.hazardPosition[0],my=actor.position[1]-actor.hazardPosition[1],length=fixedSqrt((nativeMul(mx,mx)+nativeMul(my,my))|0),reciprocal=length<0x100?0:Math.trunc(0x100000000/length),nx=nativeMul(mx,reciprocal),ny=nativeMul(my,reciprocal),magnitude=((prior-h+0x100)*0x100)|0,factor=h<0x101?magnitude:Number(BigInt(magnitude)*65536n/BigInt(h));
  gx=(gx+nativeMul(nx,factor))|0;gy=(gy+nativeMul(ny,factor))|0;
 }
 const dx=(gx-actor.position[0])|0,dy=(gy-actor.position[1])|0;let mask;
 if(dy<0x100&&dy> -0x100)mask=dx>=0?0x800:0x400;
 else{const ratio=Math.trunc(dx*65536/dy);
  if(ratio<0x6800&&ratio> -0x6800)mask=dy<0?0x100:0x200;
  else if(ratio>=0x28001)mask=dy<0?0x400:0x800;
  else if(ratio< -0x28000)mask=dy<0?0x800:0x400;
  else mask=(dy<0?0x100:0x200)|(dx>=0?0x800:0x400);
 }
 if(flags&2){
  const classify=(delta,velocity)=>{const d16=delta>>4,d32=delta>>5;return d16<1?(velocity<d16?2:velocity<d32?1:0):(velocity>d16?2:velocity>d32?1:0);};
  const bx=classify(dx,actor.velocity[0]),by=classify(dy,actor.velocity[1]);
  if(bx){mask&=~0xc00;if(bx===2)mask|=actor.velocity[0]<1?0x800:0x400;}
  if(by){mask&=~0x300;if(by===2)mask|=actor.velocity[1]<1?0x200:0x100;}
 }
 return mask;
}
export const nativeActionReady=cool=>cool.every(c=>c===0);
export function nativeChargeDecision(actor,target,tick,deadline){
 if(!target)return {mask:0,result:-1};
 if(target[2]-(target[3]??0)>0xb333)return {mask:1,result:1};
 const mask=nativeSteering(actor,target,1,tick);return {mask:mask|(tick<deadline?1:0),result:tick<deadline?0:1};
}
export function nativeOffenseDecision(actor,target,remaining,reset,window,tick){
 if(!target||remaining<=reset-window)return {mask:0,result:1};return {mask:nativeSteering(actor,target,1,tick)|4,result:0};
}
export const nativeMaskInput=mask=>({x:(mask&0x800?1:0)-(mask&0x400?1:0),y:(mask&0x200?1:0)-(mask&0x100?1:0),charge:!!(mask&1),jump:!!(mask&2),offense:!!(mask&4),defense:!!(mask&0x20)});

export const nativeChargeStart=(cool,tick,random)=>nativeActionReady(cool)?{state:0x40,deadline:tick+10+(random&15)}:null;

export const nativeOffenseStart=(cool,mask)=>nativeActionReady(cool)?{state:0x8000,mask:mask|4}:null;
