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
  this.world=world;this.hz=hz;this.accumulator=0;this.updates=0;this.done=false;this.elapsed=0;const p=world.players[world.winner];
  this.sequence=new WinnerSequence({species:p.id,position:[p.x,p.y,p.z],camera:world.camera,meshDiameter:p.flatten?.meshDiameter??p.meshDiameter,phase:p.flatten?.phase??p.phase,tick:world.tick+1,handoff:true,spriteFlags:p.visual?.flags??((p.visual?.scaled?64:0)|4|(p.captureWarp?128:0))});this.clockBase=world.tick*1000/hz;world.winnerPresentation=this.sequence;
 }
 get opacity(){return 0;}
 advance(ms,blocked=false){
  if(this.done||blocked)return false;ms=Math.max(0,ms);this.elapsed+=ms;this.accumulator+=ms;const period=1000/this.hz,p=this.world.players[this.world.winner];
  while(this.accumulator+1e-9>=period&&!this.done){const clock=Math.floor(this.clockBase+this.updates*period);this.sequence.step(clock);this.updates++;this.accumulator-=period;this.world.tick=this.sequence.tick-1;this.world.camera=this.sequence.camera;[p.x,p.y,p.z]=this.sequence.position;p.phase=this.sequence.phase;p.frame=this.sequence.visibleRollingFrame;p.meshDiameter=this.sequence.meshDiameter;p.flatten=null;p.chargeHeld=false;p.chargeActive=false;p.animationJump=false;p.flattenActive=false;p.brakesActive=false;p.enlarging=false;p.defTime=p.offTime=0;p.cool.fill(0);if(this.sequence.quad)p.visual={scale:[256,256],scaled:false,quad:this.sequence.quad,flags:this.sequence.spriteFlags};this.done=this.sequence.finished;}
  return this.done;
 }
}
