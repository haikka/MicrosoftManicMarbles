import {nativeSin} from './fixed-math.mjs';
import {nativeCameraMatrix,nativePlayerQuad,nativeTrackCamera,nativeProject} from './camera.mjs';
export const WINNER_FRAME_COUNTS={0:34,2:22,5:35,8:25};
const winnerClamp=(v,limit)=>Math.max(-limit,Math.min(limit,v));
const winnerCloneCamera=c=>({eye:[...c.eye],target:[...c.target],up:[...c.up],matrix:[...c.matrix]});
// Original0x42dc50; freeze takes effect AFTER the current follow update.
export function nativeWinnerCamera(camera,position){
 const next=winnerCloneCamera(camera),[x,y,z]=position,dx=winnerClamp(x-next.target[0],0x4ccc);
 next.eye[0]+=dx;next.target[0]+=dx;next.target[1]+=winnerClamp(y-next.target[1],0x4ccc);next.eye[1]+=winnerClamp(y-next.eye[1]+0x80000,0x2666);next.target[2]=z+0xe666;
 const minimum=z+0x2e666;next.eye[2]=next.eye[2]<minimum?minimum:next.eye[2]-0x3333;next.matrix=nativeCameraMatrix(next.eye,next.target,next.up);return next;
}
// Original single-winner callbacks. Clock is supplied in integer CRT units;
// the browser adapter samples it at the selected game cadence.
export class WinnerSequence {
 constructor({species,position,camera,meshDiameter=0xe666,phase=0,tick=0,handoff=false,spriteFlags=4,handoffProjected=null}){
  this.handoffProjected=handoffProjected;this.spriteFlags=spriteFlags;this.species=species;this.position=[...position];this.camera=winnerCloneCamera(camera);this.meshDiameter=meshDiameter;this.phase=phase;this.tick=tick;this.handoff=handoff;this.stage='rise';this.quad=null;this.stepSize=0;this.visibleRollingFrame=0;this.animationFrame=-1;this.lastClock=0;this.screenPosition=[256,256];this.freezeRequested=false;this.cameraFrozen=false;this.bitmapVisible=false;this.finished=false;
 }
 roll(){this.phase+=this.stepSize;if(this.phase<0)this.phase+=0xc0000;else if(this.phase>=0xc0000)this.phase-=0xc0000;this.visibleRollingFrame=this.phase>>16;}
 step(clock){
  if(this.finished)return false;this.spriteFlags=0;clock=Math.trunc(clock);const stage=this.stage;
  if(this.handoff){const projected=this.handoffProjected??nativeProject(this.position,this.camera.matrix);this.camera=nativeTrackCamera(this.camera,[{position:this.position,projected}],this.tick);this.handoff=false;}
  else if(!this.cameraFrozen){this.camera=nativeWinnerCamera(this.camera,this.position);if(this.freezeRequested)this.cameraFrozen=true;}
  if(stage==='rise'||stage==='depart'){
   if(stage==='depart'&&this.position[2]>0x190000){this.freezeRequested=true;this.phase=0;this.stepSize=0;this.stage='place';}
   this.position[2]+=0x28f5;this.quad=nativePlayerQuad(this.position,this.meshDiameter,this.camera.matrix);
   if(stage==='rise'&&this.phase>0xc0000)this.phase=0;
   this.stepSize=-65536-Math.trunc(nativeSin(this.tick<<21)/4);this.roll();
   if(stage==='rise'&&this.position[2]>0x140000){this.stage='depart';this.phase=0;}
  }else if(stage==='place'){
   let width=this.quad[1][0]-this.quad[0][0],height=this.quad[1][1]-this.quad[2][1];const dx=Math.sign(132-this.quad[0][0]),dy=Math.sign(52-this.quad[2][1]);this.stepSize=-65536-Math.trunc(nativeSin(this.tick<<21)/4);
   if(width<height)width++;else if(height<width)height++;else if(height<56){width++;height++;}
   else if(height<57){if(!dx&&!dy){this.phase=0;this.lastClock=0;this.stage='animation';this.tick++;return false;}}
   else{width--;height--;}
   const left=this.quad[0][0]+dx,top=this.quad[0][1]+dy;
   //0x416290 stores topY at the fourth corner; primary rectangle raster uses
   // the other three corners. Retain the original write rather than repair it.
   this.quad=[[left,top],[left+width,top],[left+width,top-height],[left,top]];this.roll();
  }else if(stage==='animation'){
   this.bitmapVisible=true;this.screenPosition=[(this.quad[0][0]-28)*65536,(this.quad[0][1]-56)*65536];
   if(clock-this.lastClock>41){if(this.phase>=WINNER_FRAME_COUNTS[this.species])this.stage='hold';else this.animationFrame=this.phase;this.lastClock=clock;this.phase++;}
  }else if(stage==='hold'&&clock-this.lastClock>3000)this.finished=true;
  this.tick++;return this.finished;
 }
}
