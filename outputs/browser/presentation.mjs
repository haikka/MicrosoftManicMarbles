import {nativeSpritePriority,nativeAfterimageBirth} from './afterimages.mjs';
import {nativePlayerDeformation} from './camera.mjs';
import {WinnerSequence} from './winner-sequence.mjs';
// Draw/nuke hold/fade remains browser timing; ordinary wins use WinnerOutro.
export class RoundOutro {
 constructor(){this.elapsed=0;this.hold=1200;this.fade=350;this.done=false;}
 get opacity(){return Math.max(0,Math.min(1,(this.elapsed-this.hold)/this.fade));}
 advance(ms,blocked=false){if(this.done||blocked)return false;this.elapsed+=Math.max(0,ms);if(this.elapsed>=this.hold+this.fade){this.done=true;return true;}return false;}
}

// Original single-winner player/camera sequence. Pause/focus clock ownership
// remains a browser adaptation; native clock gates and integer states are kept.
export class WinnerOutro {
 constructor(world,hz=36){
  this.world=world;this.hz=hz;this.accumulator=0;this.updates=0;this.done=false;this.elapsed=0;this.events=[];const p=world.players[world.winner];
  this.sequence=new WinnerSequence({species:p.id,position:[p.x,p.y,p.z],camera:world.camera,meshDiameter:p.flatten?.meshDiameter??p.meshDiameter,phase:p.flatten?.phase??p.phase,tick:world.tick+1,handoff:true,handoffProjected:p.cameraVertex,spriteFlags:p.visual?.flags??((p.visual?.scaled?64:0)|4|(p.captureWarp?128:0))});this.clockBase=world.tick*1000/hz;world.winnerPresentation=this.sequence;
 }
 get opacity(){return 0;}
 drainEvents(){return this.events.splice(0);}
 advance(ms,blocked=false,human={}){
  if(this.done||blocked)return false;ms=Math.max(0,ms);this.elapsed+=ms;this.accumulator+=ms;const period=1000/this.hz,p=this.world.players[this.world.winner];
  while(this.accumulator+1e-9>=period&&!this.done){
   const world=this.world,stage=this.sequence.stage,oldPosition=[p.x,p.y,p.z],previousFrame=p.displayFrame??p.frame,previousFlags=p.visual?.flags??((p.visual?.scaled?64:0)|4|(p.captureWarp?128:0)),previousVisual=p.visual,previousPriority=p.drawPriority;
   world.beginWinnerFrame?.(typeof human==='function'?human():human);
   const clock=Math.floor(this.clockBase+this.updates*period);this.sequence.step(clock);this.updates++;this.accumulator-=period;world.tick=this.sequence.tick-1;world.camera=this.sequence.camera;
   [p.x,p.y,p.z]=this.sequence.position;p.phase=this.sequence.phase;p.frame=this.sequence.visibleRollingFrame;p.displayFrame=p.frame;p.meshDiameter=this.sequence.meshDiameter;p.flatten=null;p.chargeHeld=false;p.chargeActive=false;p.animationJump=false;p.flattenActive=false;p.brakesActive=false;p.enlarging=false;p.defTime=p.offTime=0;p.cool.fill(0);
   let projectedVisual=null;
   if(world.beginWinnerFrame){
    if(stage==='rise'||stage==='depart')projectedVisual=nativePlayerDeformation({speciesFlags:p.spec.stats_raw[0],z:p.z,floor:p.forcedFloor??p.surfaceFloor??0,vz:p.vz,jumpStarted:false,activeDefense:false,speed:p.motion.speed,offenseReset:p.spec.stats_raw[14],offenseCounter:0},stage==='rise'?{scale:[256,256],scaled:false}:previousVisual);
    if(stage==='rise')p.drawPriority=nativeSpritePriority(oldPosition[1],oldPosition[2],p.drawPriority??0x3c);else if(stage==='depart')p.drawPriority=nativeSpritePriority(p.y,p.z,p.drawPriority??0x3c);else p.drawPriority=0x10000000;
    if((stage==='rise'||stage==='depart')&&(world.tick&3)===0){
     const visual={...projectedVisual,scaled:false},deferred=!world.hasFollowing200();
     const copy={...p,displayFrame:previousFrame,visual:{...visual,quad:this.sequence.quad,flags:(previousFlags&~64)>>>0}};world.afterimages.push(nativeAfterimageBirth(copy,world.nextObjectId++,world.tick+(deferred?1:0)));
    }
    if(stage==='rise'&&this.sequence.stage==='depart')for(const actor of world.players)if(!actor.alive)actor.secondObjectId=null;
   }
   if(this.sequence.quad)p.visual={scale:projectedVisual?.scale??previousVisual?.scale??[256,256],scaled:false,quad:this.sequence.quad,flags:this.sequence.spriteFlags};
   if(stage==='rise'||stage==='depart'){world.updateActorAuxiliaries?.(p,stage==='depart'?previousPriority:p.drawPriority);if(p.chargeVisual)p.chargeVisual.flags=(p.chargeVisual.flags|0x80000000)>>>0;if(stage==='depart'&&this.sequence.stage==='place'&&p.berthaOverlay)p.berthaOverlay.flags=(p.berthaOverlay.flags|0x80000000)>>>0;}
   world.endWinnerFrame?.();this.events.push(...(world.events??[]));this.done=this.sequence.finished;
  }
  return this.done;
 }
}
