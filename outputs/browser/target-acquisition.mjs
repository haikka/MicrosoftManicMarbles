/* Original0x416c90 and sector table0x44c418. Slot priority, strict edges. */
import {nativeHeading} from './fixed-math.mjs';
export function nativeTargetAcquisition(slot,mask,actors,flags=0,adjacent=false){
 const sector=({0x800:0,0xa00:1,0x200:2,0x600:3,0x400:4,0x500:5,0x100:6,0x900:7})[mask&0xf00];
 const bearings=actors.map((p,i)=>{if(!p||i===slot)return -65536;let a=nativeHeading(p[0]-actors[slot][0],p[1]-actors[slot][1]);return a>0xf00000?a-0x1000000:a;});
 if(sector===undefined)return {found:false,angle:-65536,flags};
 const inside=(a,s)=>a!==-65536&&s*0x200000-0x100000<a&&a<s*0x200000+0x100000;
 let target=bearings.findIndex(a=>inside(a,sector));
 if(target<0&&adjacent)target=bearings.findIndex(a=>inside(a,(sector+1)&7)||inside(a,(sector+7)&7));
 if(target>=0)return {found:true,angle:bearings[target],flags:((flags&~3)|target)>>>0};
 for(let i=0;i<4;i++)if(bearings[i]===-65536)flags=(flags&~3)|i;
 return {found:false,angle:sector*0x200000,flags:flags>>>0};
}
