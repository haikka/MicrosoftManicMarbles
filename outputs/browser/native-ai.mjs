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
 if(target===null)return {active:false,remaining,angle:null};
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

// 0x40f480: snapshot the nearest arena hazard before any actor control updates.
// Original arena constructors followed immediately by0x40edf0's one-time scan.
// Glass is selected but ignored by0x40f480; elevators are still type-1 here.
export const nativeInitialHazards=arena=>arena===8?[{type:0x8001,position:[0,0],size:[0,0]}]:arena===1?Array.from({length:8},(_,n)=>({type:0x1002,position:[(3-n)*65536,8*65536],size:[0,0]})):[];
export const NATIVE_ARENA_HAZARD_FLAGS={1:6,5:8,8:0};
export function nativeHazardContext(position,flags,objects=[],previous={hazard:0,hazardPosition:[0,0]}){
 const [x,y]=position,B=0x80000;
 const result={previousHazard:previous.hazard,hazard:0x1f0000,hazardPosition:[...previous.hazardPosition]};
 const select=(distance,point)=>{if(distance<result.hazard){result.hazard=Math.max(0,distance);result.hazardPosition=point;}};
 const metric=(dx,dy)=>dx+dy-(Math.min(dx,dy)>>1);
 if(x< -B||x>B||y< -B||y>B){result.hazard=0;result.hazardPosition=[x,y];return result;}
 if(flags&2)select(B-Math.abs(x),[x>0?B:-B,y]);
 if(flags&4)select(B-Math.abs(y),[x,y>0?B:-B]);
 if(flags&8){const px=x<0?-B:B,py=y<0?-B:B;select(metric(Math.abs(x-px),Math.abs(y-py)),[px,py]);}
 if(flags&16){const py=y>0?B:-B;select(metric(Math.abs(x),Math.abs(y-py)),[0,py]);}
 for(const object of objects.slice(0,10)){
  const type=object.type;
  if([0x5001,0x5002,0x5003,0x5004,0x8001].includes(type)){
   const point=position.map((v,n)=>Math.max(object.position[n],Math.min(object.position[n]+object.size[n],v)));
   const dx=Math.abs(x-point[0]),dy=Math.abs(y-point[1]);
   if(type===0x5001||type===0x5004)select(2*(dx+dy)-(Math.min(dx,dy)&~1),point);
   select(metric(dx,dy),point);
  }
  // Native scan checks the early-out even for an ignored object type.
  if(result.hazard<0x8000)break;
 }
 return result;
}

export const NATIVE_WAYPOINTS={1:[[-393216,327680],[393216,327680],[229376,-196608],[-163840,-393216]],5:[[-393216,-65536],[0,-458752],[393216,0],[0,327680]],8:[[0,-458752],[458752,0],[0,458752],[-458752,0]]};
export const nativePlanarMetric=(a,b)=>{const dx=Math.abs(a[0]-b[0]),dy=Math.abs(a[1]-b[1]);return dx+dy-(Math.min(dx,dy)>>1);};
export function nativePursuitGoal(target){
 const dx=target.position[0]-target.hazardPosition[0],dy=target.position[1]-target.hazardPosition[1],length=fixedSqrt((nativeMul(dx,dx)+nativeMul(dy,dy))|0),reciprocal=length<0x100?0:Math.trunc(0x100000000/length);
 return [(target.position[0]+nativeMul(dx,reciprocal)*2)|0,(target.position[1]+nativeMul(dy,reciprocal)*2)|0];
}
// Skill >= 2 branches of 0x40fa50, including threat/defense and exceptional states.
export function nativeNavigation(context,actor,actors,slot,arena,cool,tick,frameRandom,random,reset=60,window=20){
 if(actor.skill===1)return nativeLowSkillNavigation(context,actor,actors,slot,arena,cool,tick,frameRandom,random);
 const next={...context,goal:[...context.goal],mask:0},points=NATIVE_WAYPOINTS[arena],live=actors.reduce((mask,a,n)=>a?.alive?mask|(1<<n):mask,0),distances=actors.map(a=>nativeAIDistance(actor.position,a.position));
 const choose=mode=>nativeTargetChoice(slot,mode,live,next.target,mode===2?random():0,distances);
 const roam=()=>{next.state=1;next.index=frameRandom&3;next.goal=[...points[next.index]];next.deadline=tick+45+(random()&31);};
 const approach=mode=>{next.state=0x200;next.target=choose(mode);next.deadline=tick+300;};
 const pursue=mode=>{next.state=0x10;next.target=choose(mode);next.deadline=tick+120;};
 const defend=()=>{const choice=nativeDefenseChoice(actor.id,cool,actor.position[2]<=(actor.floor??0),frameRandom);if(choice){next.state=choice.state;next.mask|=choice.mask;if(choice.duration!==null)next.deadline=tick+choice.duration;if(choice.state===0x40000)next.goal=[...points[frameRandom&3]];}};
 const threat=actors.findIndex((a,n)=>n!==slot&&a.alive&&a.charging&&a.chargeTarget===slot);
 if(threat>=0?nativeActionReady(cool)&&distances[threat]<=0x3ffff:actor.skill>=2&&actor.hazard<=0x7fff&&actor.previousHazard>actor.hazard)defend();
 const target=actors[next.target]?.alive?actors[next.target]:null;
 const charge=()=>{const start=nativeChargeStart(cool,tick,frameRandom);if(start){next.state=start.state;next.deadline=start.deadline;next.index=0;}};
 const offense=()=>{const start=nativeOffenseStart(cool,next.mask);if(start){next.state=start.state;next.target=choose(1);next.mask=start.mask;}};
 switch(next.state){
 case 2:
  if(actor.position[2]<=(actor.floor??0)+0x4000&&tick>next.deadline){if((random()&255)>189)approach(3);else offense();}
  else next.mask|=nativeSteering(actor,next.goal,0x12,tick)|2;
  break;
 case 4:
  if(target)next.mask|=nativeSteering(actor,target.position,0x14,tick);
  if(!target||tick>next.deadline){if((random()&255)>239)roam();else defend();}
  break;
 case 0x800:
  if(tick>next.deadline)roam();
  else{if((tick&7)===0)next.mask|=nativeSteering(actor,next.goal,0x12,tick);if(actor.hazard<=0x20000){next.goal=[...actor.position.slice(0,2)];offense();}}
  break;
 case 0x1000:
  if((tick&7)===0)next.mask|=nativeSteering(actor,next.goal,0x12,tick);
  if(tick>next.deadline){if((random()&255)>189)pursue(2);else if(nativeActionReady(cool)){next.state=2;next.deadline=tick+60;next.mask|=2;}}
  break;
 case 0x2000:
  if(cool[3]<(actor.defenseReset??60)-(actor.defenseWindow??20)){if((random()&255)>244)approach(2);else roam();}
  else{next.target=choose(3);if(next.target!==0&&distances[next.target]<0x8000){if((random()&255)>244)approach(2);else roam();}else next.mask|=0x20;}
  break;
 case 0x10000:
  if(actor.speed<0x148||cool[3]<(actor.defenseReset??60)-(actor.defenseWindow??20))roam();else next.mask|=0x20;
  break;
 case 0x40000:
  if(tick<=next.deadline)next.mask|=nativeSteering(actor,next.goal,0x12,tick)|0x20;else roam();
  break;
 case 0x200000:
  // Original root falls through to roaming even when it emitted shield hold.
  if(cool[3]>=(actor.defenseReset??60)-(actor.defenseWindow??20))next.mask|=0x20;else roam();
  roam();
  break;
 case 1:
  if(nativePlanarMetric(actor.position,next.goal)<0x20000){next.index=(next.index+1)&3;next.goal=[...points[next.index]];}
  next.mask|=nativeSteering(actor,next.goal,0x12,tick);
  if(tick>next.deadline){if((random()&255)>219){if((random()&255)>139)roam();else approach(2);}else pursue(3);}
  break;
 case 0x10:
  if(!target){roam();break;}
  {const goal=nativePursuitGoal(target);next.mask|=nativeSteering(actor,goal,0x12,tick);if(tick>next.deadline)roam();else if(nativePlanarMetric(actor.position,goal)<0x30000)charge();}
  break;
 case 0x200:
  if(target)next.mask|=nativeSteering(actor,target.position,0x12,tick);
  if(!target||distances[next.target]<0x38000||tick>next.deadline){if((random()&255)>199)charge();else offense();}
  break;
 case 0x40:
  {const decision=nativeChargeDecision(actor,target?[...target.position,target.floor??0]:null,tick,next.deadline);next.mask|=decision.mask;if(decision.result!==0){if((random()&255)>179)roam();else approach(2);}else next.index=1;}
  break;
 case 0x8000:
  {const decision=nativeOffenseDecision(actor,target?.position??null,cool[2],reset,window,tick);next.mask|=decision.mask;if(decision.result!==0)pursue(3);}
  break;
 default:roam();
 }
 return next;
}

// 0x4115c0: the separate controller selected when the original skill field is 1.
export function nativeLowSkillNavigation(context,actor,actors,slot,arena,cool,tick,frameRandom,random){
 const next={...context,goal:[...context.goal],mask:0},live=actors.reduce((mask,a,n)=>a.alive?mask|(1<<n):mask,0),distances=actors.map(a=>nativeAIDistance(actor.position,a.position)),target=actors[next.target]?.alive?actors[next.target]:null;
 const charge=()=>{const start=nativeChargeStart(cool,tick,frameRandom);if(start){next.state=start.state;next.deadline=start.deadline;next.index=0;}};
 const jump=()=>{if(nativeActionReady(cool)){next.state=2;next.deadline=tick+60;next.mask|=2;}};
 const approach=()=>{next.state=0x200;next.target=nativeTargetChoice(slot,2,live,next.target,random(),distances);next.deadline=tick+300;};
 if(next.state===2){
  const landed=actor.position[2]<=(actor.floor??0)+0x4000&&tick>next.deadline;
  if(!landed)next.mask|=nativeSteering(actor,next.goal,0x12,tick)|2;
  if(landed||(frameRandom&15)===0){if((random()&15)===0)jump();else if((tick&31)!==0)approach();else charge();}
 }else if(next.state===0x40){
  const decision=nativeChargeDecision(actor,target?[...target.position,target.floor??0]:null,tick,next.deadline);next.mask|=decision.mask;if(decision.result===0)next.index=1;
  else if((frameRandom&31)===0)charge();else if((random()&31)!==0)approach();else jump();
 }else if(next.state===0x200){
  if(target)next.mask|=nativeSteering(actor,target.position,4,tick);
  if(!target||distances[next.target]<0x38000||tick>next.deadline)charge();
 }else if((frameRandom&31)===0)charge();
 return next;
}

// 0x40efa0 shared once-per-tick CPU-only duel switch. The stored +300 deadline
// is not compared in this branch: the skill change happens on the next sample.
export function nativeDuelControl(context,liveCount,cpuCount,tick){
 const next={...context};let lowerSkill=false;
 if(next.deadline===0){if(liveCount===cpuCount&&liveCount<3)next.deadline=tick+300;}
 else if(!next.marked){next.marked=true;lowerSkill=true;}
 return {context:next,lowerSkill};
}

// Missing-player branch0x40efa0, polled for CPUs by0x425420 even after deletion.
export function nativeDeadCPUInput(context,tick,frameRandom,random){
 const mask=context.mask,next={...context};
 if((tick>>>0)>=(context.deadline>>>0)){
  next.deadline=(tick+(frameRandom&63))>>>0;
  next.mask=[0x500,0x400,0x100,0x900,0x800,0xa00,0x200,0x600][random()&7];
  if(!(frameRandom&0x700))next.mask|=1;
  if(!(frameRandom&0x70000))next.mask|=2;
  if(!(frameRandom&0x700000))next.mask|=4;
 }
 return {mask,context:next};
}

// 0x40efa0 keeps polling a surviving CPU after all other actors are removed.
// It chooses a frame-random waypoint and consumes one CRT random per poll.
export function nativeSoloCPU(context,arena,tick,frameRandom,random){return {...context,state:0x1000,goal:[...NATIVE_WAYPOINTS[arena][frameRandom&3]],deadline:tick+90+(random()&63)};}
