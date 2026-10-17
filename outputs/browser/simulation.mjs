import {nativePriorityChange} from './draw-order.mjs';
import {nativeChargeVertices,nativeChargeVisual,nativeBerthaOverlay} from './actor-auxiliaries.mjs';
import {nativeMilkParticleBirth,nativeMilkParticleStep} from './milk-particles.mjs';
import {nativeScreamVisualBirth,nativeScreamVisualStep} from './scream-visuals.mjs';
import {nativeNukeVisualStart,nativeNukeVisualStep} from './nuke-visuals.mjs';
import {nativePlanarProjectileVisual,nativeProjectilePriority} from './planar-projectiles.mjs';
import {nativeShadowVertices,nativeShadowQuad} from './player-shadows.mjs';
import {nativeGlassShardVisualBirth,nativeGlassShardVisualStep,nativeGlassShardDepthInsert,nativeGlassShardDepthStep} from './glass-shard-render.mjs';
import {nativeGlassVisualStart,nativeGlassVisualStep,nativeGlassQuad} from './glass-visuals.mjs';
import {nativeBumperDepthStart,nativeBumperDepthStep} from './bumper-depth.mjs';
import {nativeBumperVisualStart,nativeBumperVisualStep} from './bumper-visuals.mjs';
import {nativeCornersDepthStart,nativeCornersDepthStep} from './corners-depth.mjs';
/* Browser behavioral reconstruction. See FIDELITY.md for provenance and departures.
   Spatial state uses signed 16.16 integers; selected math/contact/AI helpers
   are native-backed translations. The whole x86 engine is not ported. */
import tables from './tables.mjs';
import {nativeAfterimageStep,nativeAfterimageBirth,nativeSpritePriority} from './afterimages.mjs';
import {nativeGlassShardBirth,nativeGlassShardStep} from './glass-shards.mjs';
import {nativeNukeCamera} from './nuke-camera.mjs';
import {nativeIntroStart,nativeIntroCamera} from './intro-camera.mjs';
import {NORMAL_CAMERA,NORMAL_CAMERA_MATRIX,nativeProject,nativeTrackCamera,nativePlayerQuad,nativePlayerDeformation} from './camera.mjs';
import {nativeNukeEntry,nativeNukeActor,nativeNukeFlight,nativeNukeEnd} from './nuke-physics.mjs';
import {nativeEnlarge,nativeFlattenAnimation,nativeScreamPulse,nativeRollingAnimation,nativeEffectOrder,nativeSpawnDeferred,nativePassiveEffect,nativeProjectileFrame} from './ability-physics.mjs';
import {nativeSecondChanceBindings,nativeBumperControl,nativePlatformControl} from './second-chance.mjs';
import {nativeTargetAcquisition} from './target-acquisition.mjs';
import {nativeProjectileMotion,nativeMilkTracking,nativePlatformProjectile} from './projectile-physics.mjs';
import {nativeBoundary,nativeExteriorCallback,nativeFallActor,nativeBoundaryMask} from './perimeter-physics.mjs';
import {nativePlatformTop,nativePlatformSide,nativePlatformUpdate,nativeGlassImpact,nativeGlassPhase} from './platform-glass.mjs';
import {nativeTrapSurface,nativeDoorControl,nativeTiltControl,nativeBumperContact,nativeBumperProjectile} from './arena-surfaces.mjs';
import {nativeUnfoldContact,nativeBodyResponse,nativeTrapHeight,nativeSlope,nativeDistance} from './contact-surfaces.mjs';
import {nativeDefenseChoice,nativeChargeTracking,nativeSteering,nativeAIDistance,nativeTargetChoice,nativeActionReady,nativeChargeDecision,nativeOffenseDecision,nativeMaskInput,nativeChargeStart,nativeOffenseStart,nativeHazardContext,nativeInitialHazards,nativeDeadCPUInput,nativeSoloCPU,NATIVE_ARENA_HAZARD_FLAGS,nativeNavigation,NATIVE_WAYPOINTS,nativeDuelControl} from './native-ai.mjs';
import {nativeHeading,nativeCos,nativeSin,radiansToTurn,turnToRadians,nativeNormalize,nativeMul} from './fixed-math.mjs';
export const Q=65536, GRAVITY=-2424, MAX_SPEED=0x7333;
export const CHARACTER_IDS=[0,2,5,8];
export const CHARACTERS=tables.characters;
export const ARENAS={1:'Bumpers',5:'4 Corners',8:'Trap Door'};
// Native arena descriptors0x44fa10/0x44ac70/0x44cc98, consumed by0x41df30.
export const ARENA_SPAWNS={1:[[-3,-6],[3,-6],[3,6],[-3,6]],5:[[-6,0],[0,-6],[6,0],[0,6]],8:[[-6,-6],[6,-6],[6,6],[-6,6]]};
export const ABILITIES={0:['Yarnish spit','Flatten'],2:['Sonic scream','Enlarge'],5:['Bubble burp','Bubble shield'],8:['Milk squirt','Brakes']};
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export const fixed=v=>Math.round(v*Q);
export const mul=(a,b)=>Math.floor(a*b/Q);
const hypot=(x,y)=>Math.round(Math.hypot(x,y));
const blank=()=>({x:0,y:0,charge:false,jump:false,offense:false,defense:false});
const stat=p=>p.spec.stats_raw;
function norm(x,y){const d=hypot(x,y);return d?[Math.round(x*Q/d),Math.round(y*Q/d)]:[Q,0];}
export class World {
 constructor({arena=1,character=0,seed=1996,difficulty='normal',intro=false,roundCount=0,keyboardAssistance=true}={}){
  this.keyboardAssistance=keyboardAssistance;this.arena=Number(arena);this.aiHazardObjects=nativeInitialHazards(this.arena);this.seed=seed>>>0;this.difficulty=difficulty;this.tick=0;this.frameRandom=0;this.aiDuel={deadline:0,marked:false};this.nextObjectId=0;this.events=[];this.projectiles=[];this.glassShards=[];this.glassShardDepth={order:[],priorities:new Map()};this.afterimages=[];this.captures=[];this.passiveEffects=[];this.milkParticles=[];this.effects=[];this.winner=null;this.finished=false;this.nuke=false;this.cameraShake={remaining:0,amplitude:0};this.nukeObject=null;this.tilt=0;this.tiltAngle=0;this.pendingTilt=0;this.deaths=[];this.door={angle:0,rawAngle:0,state:'opening',hold:0};this.glass=Array(8).fill(0);this.glassPanels=Array.from({length:8},(_,n)=>({x:(n-4)*Q,y:8*Q,normal:0x400000,damage:0,phase:0,step:0x4000,frameCount:4,active:true,visual:nativeGlassVisualStart()}));this.bumpers=[{x:0,y:fixed(-4)},{x:0,y:fixed(4)}];
  for(const b of this.bumpers){b.visual=nativeBumperVisualStart();b.depth=nativeBumperDepthStart(b.y);}
  this.elevators=[[0,0],[5,5],[-5,5],[-5,-5],[5,-5]].map(([x,y])=>({x:fixed(x),y:fixed(y),height:0,target:0x24000,kind:-1,mode:'rising'}));
  if(this.arena===5)this.cornersDepth=nativeCornersDepthStart();
  const ids=[character,...CHARACTER_IDS.filter(id=>id!==character)],spawn=ARENA_SPAWNS[this.arena];
  this.players=ids.map((id,slot)=>({slot,id,spec:CHARACTERS.find(c=>c.id===id),x:fixed(spawn[slot][0]),y:fixed(spawn[slot][1]),z:0,meshDiameter:0xe666,vx:0,vy:0,vz:0,alive:true,falling:false,radius:Math.round((0xe666-0x170a)/2),aim:slot%2?Math.PI:0,aimTarget:-1,heading:0,doorCounter:90,secondObjectId:null,chargeHeld:false,chargeActive:false,chargeAngle:0,motionCapped:true,cool:[0,0,0,0],defTime:0,offTime:0,enlarging:false,flattenActive:false,brakesActive:false,prev:blank(),input:blank(),phase:0,frame:0,deadCPU:{mask:0,deadline:30},ai:{state:'seek',until:0,target:-1,skill:4},captured:null,captureWarp:false,pending:{x:0,y:0,z:0},motion:{speed:0,dir:{x:0,y:0,z:0}},motionVelocity:{x:0,y:0,z:0},second:-1}));
  for(const p of this.players){p.z=this.floor(p.x,p.y)??0;p.chargeShadowDepth={order:['shadow','charge'],priorities:new Map([['shadow',58],['charge',0xc800200]])};p.chargeVisual={flags:0x80000000,quad:[[0,0],[0,0],[0,0],[0,0]],priority:0xc800200};if(p.id===5)p.berthaOverlay={phase:49*Q,frame:48,flags:4,quad:[[0,0],[0,0],[0,0],[0,0]],scale:[0,0],priority:0xc800200};p.shadow={flags:0x100,brightness:12,priority:58,quad:[[0,0],[0,0],[0,0],[0,0]],vertices:nativeShadowVertices(0,0,0xe666)};}
  this.camera={eye:[...NORMAL_CAMERA.eye],target:[...NORMAL_CAMERA.target],up:[...NORMAL_CAMERA.up],matrix:[...NORMAL_CAMERA_MATRIX],dirty:false};this.intro=intro?nativeIntroStart(1,roundCount):null;if(this.intro)this.camera=this.intro.camera;this.controlsEnabled=this.intro?.stage!=='tour';this.cacheCameraVertices();
  if(this.difficulty==='normal'){const initialRandom=this.rand();
   for(const p of this.players){const index=initialRandom&3;p.ai.navigation={state:1,index,target:0,goal:[...NATIVE_WAYPOINTS[this.arena][index]],deadline:45+(this.rand()&31)};}
  }
 }
 rand(){this.seed=(Math.imul(this.seed,214013)+2531011)>>>0;return (this.seed>>>16)&32767;}
 event(sound){this.events.push({type:'sound',name:sound});}
 floor(x,y,radius=0){
  if(this.arena===1&&nativeExteriorCallback(1,x,y))return 0;
  if(this.arena===1)return Math.max(0,Math.abs(x)-4*Q);
  if(this.arena===5){for(const e of this.elevators)if(x>=e.x-Q&&x<e.x+Q&&y>=e.y-Q&&y<e.y+Q)return e.height;return 0;}
  const tiltAngle=this.tiltAngle;
  if(x>=-2*Q&&x<2*Q&&y>=-2*Q&&y<2*Q)return nativeTrapHeight(x,this.door.rawAngle,tiltAngle);
  return nativeMul(x,Math.trunc(nativeSin(tiltAngle)*Q/nativeCos(tiltAngle)));
 }
 // Native low target-handle bits survive independently of acquisition flag0x20000.
 aimAt(p,input,action='charge'){
  if(input.x||input.y){const mask=(input.x>0?0x800:input.x<0?0x400:0)|(input.y>0?0x200:input.y<0?0x100:0),result=nativeTargetAcquisition(p.slot,mask,this.players.map(t=>t.alive?[t.x,t.y]:null),p.aimHandle??0);p.aimHandle=result.flags&3;p.aimFound=result.found;if(action==='charge')p.aimLocked=result.found;else if((p.id===5||p.id===8)&&result.found)p.aimLocked=true;p.aimTarget=result.found||action!=='charge'&&p.aimTarget>=0?p.aimHandle:-1;p.aimRaw=result.angle;p.aim=turnToRadians(result.angle);}
  else if(p.slot!==0||!this.keyboardAssistance){p.aimFound=false;if(action==='charge'){p.aimTarget=-1;p.aimLocked=false;}p.aimRaw=action==='offense'&&p.id===8?0:-65536;p.aim=turnToRadians(p.aimRaw);}
  else if(!p.chargeHeld){p.aimFound=false;if(action==='charge')p.aimLocked=false;p.aimTarget=-1;const target=this.nearest(p);if(target){p.aimRaw=nativeHeading(target.x-p.x,target.y-p.y);p.aim=turnToRadians(p.aimRaw);}}
 }
 nearest(p){return this.players.filter(t=>t!==p&&t.alive&&!t.falling).sort((a,b)=>hypot(a.x-p.x,a.y-p.y)-hypot(b.x-p.x,b.y-p.y))[0];}
 updateAIHazards(){
  // Native0x40efa0 samples all live actors when the first CPU is polled.
  // This pre-input batch still precedes the separately scheduled actor pass.
  for(const p of this.players)if(p.alive)p.ai.hazard=nativeHazardContext([p.x,p.y],NATIVE_ARENA_HAZARD_FLAGS[this.arena],this.aiHazardObjects,p.ai.hazard??{hazard:0,hazardPosition:[0,0]});
  if(this.difficulty==='normal'){const live=this.players.filter(p=>p.alive),cpuCount=live.filter(p=>p.slot!==0).length;
   if(cpuCount){const result=nativeDuelControl(this.aiDuel,live.length,cpuCount,this.tick);this.aiDuel=result.context;if(result.lowerSkill)for(const p of live)p.ai.skill=1;}
  }
 }
 aiActor(p){return {id:p.id,speed:p.motion.speed,floor:p.forcedFloor??p.surfaceFloor??this.floor(p.x,p.y,p.radius)??-3*Q,defenseReset:stat(p)[18],defenseWindow:stat(p)[19],position:[p.x,p.y,p.z],velocity:[p.vx,p.vy],skill:p.ai.skill,...(p.ai.hazard??{hazardPosition:[p.x,p.y],hazard:0x1f0000,previousHazard:0x1f0000})};}
 aiTarget(p){const live=this.players.reduce((mask,t)=>t.alive?mask|(1<<t.slot):mask,0),distances=this.players.map(t=>nativeAIDistance([p.x,p.y],[t.x,t.y]));return nativeTargetChoice(p.slot,3,live,p.ai.target,0,distances);}
 aiInput(p){return this.difficulty==='normal'?this.nativeAIInput(p):this.legacyAIInput(p);}
 nativeAIInput(p){
  const i=blank(),a=p.ai;if(!this.players.some(t=>t!==p&&t.alive)){a.navigation=nativeSoloCPU(a.navigation,this.arena,this.tick,this.frameRandom,()=>this.rand());return i;}
  const actor=this.aiActor(p);
   const actors=this.players.map(t=>({position:[t.x,t.y,t.z],floor:t.forcedFloor??t.surfaceFloor??this.floor(t.x,t.y)??-3*Q,hazardPosition:t.ai.hazard?.hazardPosition??[0,0],alive:t.alive,charging:t.chargeActive,chargeTarget:t.aimHandle??Math.max(0,t.aimTarget)}));
   a.navigation=nativeNavigation(a.navigation,actor,actors,p.slot,this.arena,p.cool,this.tick,this.frameRandom,()=>this.rand(),stat(p)[14],stat(p)[15]);
   Object.assign(i,nativeMaskInput(a.navigation.mask));a.state=({1:'roam',2:'jump',4:'defensive-approach',16:'pursuit',512:'approach',64:'charge',2048:'escape',4096:'timed-goal',8192:'flatten',32768:'offense',65536:'brakes',262144:'enlarge',2097152:'shield'})[a.navigation.state];a.target=a.navigation.target;a.until=a.navigation.deadline;
  return i;
 }
 legacyAIInput(p){
  const i=blank(),a=p.ai,others=this.players.filter(t=>t!==p&&t.alive);if(!others.length)return i;
  const current=others.find(t=>t.slot===a.target),lostActionTarget=!current&&(a.state==='charge'||a.offenseActive||p.offTime>0||(p.id===8&&p.prev.offense));
  if(!current||(this.tick>=a.until&&a.state!=='charge'&&!a.offenseActive)){a.target=this.aiTarget(p);a.until=this.tick+45+(this.rand()&31);a.state='seek';a.offenseActive=false;}
  const target=this.players[a.target];let dx=target.x-p.x,dy=target.y-p.y,d=nativeAIDistance([p.x,p.y],[target.x,target.y]);
  const edge=Math.max(Math.abs(p.x),Math.abs(p.y));
  if(edge>fixed(6.4)||p.falling){a.state='avoid';dx=-p.x-p.vx*16;dy=-p.y-p.vy*16;}
  else if(this.arena===8&&this.door.angle>.25&&Math.abs(p.x)<fixed(2.8)&&Math.abs(p.y)<fixed(2.8)){a.state='avoid';dx=(p.x>=0?1:-1)*4*Q;dy=p.y;}
  else if(a.state==='avoid'){a.state='seek';}
  const actor=this.aiActor(p),goal=[p.x+dx,p.y+dy],steeringMask=nativeSteering(actor,goal,0x12,this.tick),steering=nativeMaskInput(steeringMask);i.x=steering.x;i.y=steering.y;
  const ready=nativeActionReady(p.cool),chance=this.difficulty==='easy'?120:this.difficulty==='hard'?35:65;
  const targetPosition=target?.alive?[target.x,target.y,target.z,this.floor(target.x,target.y)??-3*Q]:null;
  const applyMask=mask=>Object.assign(i,nativeMaskInput(mask));
  if(a.chargeExit){applyMask(0);a.chargeExit=false;}
  else if(lostActionTarget)applyMask(0);
  else if(a.state==='charge'){
   const result=nativeChargeDecision(actor,targetPosition,this.tick,a.release);applyMask(result.mask);if(result.result!==0){a.state='seek';a.until=this.tick+30;a.chargeExit=!!(result.mask&1);}
  }else if(a.offenseActive||p.offTime>0||(p.id===8&&p.prev.offense)){
   const result=nativeOffenseDecision(actor,targetPosition,p.cool[2],stat(p)[14],stat(p)[15],this.tick);applyMask(result.mask);a.offenseActive=result.result===0;
  }else if(a.state==='seek'&&ready&&d>2*Q&&d<6*Q&&this.rand()%chance===0){
   a.state='charge';a.release=nativeChargeStart(p.cool,this.tick,this.frameRandom).deadline;
  }else if(a.state!=='avoid'&&ready&&d<6*Q&&this.rand()%(this.difficulty==='easy'?14:5)===0){a.offenseActive=true;applyMask(nativeOffenseStart(p.cool,steeringMask).mask);}
  if(a.state==='avoid')i.charge=false;
  i.defense=p.defTime>0;
  if(ready&&!i.charge&&!i.offense)i.jump=(d<1.5*Q||a.state==='avoid')&&this.rand()%50===0;
  this.applyAIDefense(p,i);
  return i;
 }
 applyAIDefense(p,i){const a=p.ai;
  const attacker=this.players.find(t=>t!==p&&t.alive&&t.chargeActive&&t.aimTarget===p.slot);
  if(attacker&&nativeDistance(attacker.x-p.x,attacker.y-p.y).distance<=4*Q){const choice=nativeDefenseChoice(p.id,p.cool,p.z<=(this.floor(p.x,p.y)??0),this.frameRandom);if(choice){a.nativeDefense={...choice,started:this.tick,until:choice.duration===null?null:this.tick+choice.duration};a.offenseActive=false;a.state='seek';i.charge=i.offense=i.jump=false;}}
  if(a.nativeDefense){const action=a.nativeDefense,ground=this.floor(p.x,p.y)??0;
   const expired=this.tick>action.started&&(action.mask===2?(this.tick>action.until&&p.z<=ground+Q/4):p.id===2?this.tick>action.until:(p.cool[3]>0&&p.cool[3]<stat(p)[18]-stat(p)[19])||(p.id===8&&p.motion.speed<0x148));
   if(expired)a.nativeDefense=null;else if(action.mask===2)i.jump=true;else i.defense=true;
  }
 }
 step(human=blank()){
  if(this.finished)return;this.tick++;this.frameRandom=this.rand();this.events=[];
  this.effects=this.effects.filter(e=>--e.life>0);
  this.updateAIHazards();
  for(const p of this.players){if(p.slot===0)p.input={...blank(),...human};else if(p.alive)p.input=this.aiInput(p);else{const result=nativeDeadCPUInput(p.deadCPU,this.tick,this.frameRandom,()=>this.rand());p.deadCPU=result.context;p.input=nativeMaskInput(result.mask);}}
  if(this.nuke){const result=nativeNukeCamera(this.camera,this.cameraShake,this.tick,this.frameRandom,this.rand());this.camera=result.camera;this.cameraShake=result.shake;}
  else if(this.intro&&this.intro.stage!=='play'){this.intro=nativeIntroCamera(this.intro,this.players);this.camera=this.intro.camera;this.controlsEnabled=this.intro.stage!=='tour';for(const v of this.intro.voices)this.events.push({type:'introVoice',name:v.action==='start'?{0:'WIGGLY_VOCAL',2:'SHRECK_VOCAL',5:'BERTHA_VOCAL',8:'BESSIE_VOCAL'}[v.species]:null});}
  else if(!this.nuke&&this.players.filter(p=>p.alive).length>=2)this.camera=nativeTrackCamera(this.camera,this.players.filter(p=>p.alive).map(p=>({position:p.cameraPosition,projected:p.cameraVertex})),this.tick);
  this.updateArena();
  const actors=this.players.filter(p=>p.alive),lastSlot=actors.at(-1)?.slot;
  for(const p of actors){this.spawnDeferred=nativeSpawnDeferred(p.slot,lastSlot,this.hasFollowing200());this.updatePlayer(p);}
  this.spawnDeferred=false;
  this.updateSceneEffects();
  if(this.tick===3900){this.nukeObject={x:0,y:this.arena===8?4*Q:0,z:10*Q,amplitude:0x11a9,visual:nativeNukeVisualStart()};this.events.push({type:'soundLoop',name:'TICK',on:true});}
  this.updateNuke();
  this.cacheCameraVertices(true);this.updateAfterimages();
  const alive=this.players.filter(p=>p.alive);if(!this.nuke&&(alive.length===0||(alive.length===1&&!alive[0].falling))){this.finished=true;this.winner=alive.length?alive[0].slot:-1;this.events.push({type:'roundEnd',winner:this.winner});}
 }
 updateSceneEffects(){
  this.updateEffects();
  this.updateMilkParticles();
  this.updateGlassShards();
  if(this.arena===8)this.updateDoor();
  if(this.arena===5){this.updateElevators();nativeCornersDepthStep(this.cornersDepth,this.elevators);}
  if(this.arena===1){this.updateGlass();for(const b of this.bumpers){b.visual??=nativeBumperVisualStart();b.depth??=nativeBumperDepthStart(b.y);if(b.visual.stage==='idle')nativeBumperDepthStep(b.depth,b.y);b.visual=nativeBumperVisualStep(b.visual,this.tick);}}
 }
 beginWinnerFrame(human=blank()){
  this.tick++;this.frameRandom=this.rand();this.events=[];this.effects=this.effects.filter(e=>--e.life>0);this.updateAIHazards();
  for(const p of this.players){if(p.slot===0)p.input={...blank(),...human};else if(p.alive)p.input=this.aiInput(p);else{const result=nativeDeadCPUInput(p.deadCPU,this.tick,this.frameRandom,()=>this.rand());p.deadCPU=result.context;p.input=nativeMaskInput(result.mask);}}
 }
 endWinnerFrame(){this.updateArena();this.updateSceneEffects();this.updateAfterimages();}
 cacheCameraVertices(preserveProjection=false){for(const p of this.players)if(p.alive){p.cameraPosition=[p.x,p.y,p.z];if(!preserveProjection||!p.cameraVertex)p.cameraVertex=nativeProject(p.cameraPosition,this.camera.matrix);}}
 updateNuke(){const n=this.nukeObject;if(!n)return;
  if(this.nuke){n.visual=null;this.nukeEnding=nativeNukeEnd(this.nukeEnding);if(this.nukeEnding.finished&&!this.finished){this.finished=true;this.winner=-1;this.events.push({type:'roundEnd',winner:-1});}return;}
  // Original436290 binds the old position, including the final impact frame.
  n.visual=nativeNukeVisualStep(n,this.tick,this.camera.matrix,n.visual);
  // Native impact tests the current position before its flight movement.
  if(n.z-2*Q>(this.floor(0,0)??0)){Object.assign(n,nativeNukeFlight(n,this.tick).state);return;}
  this.events.push({type:'soundLoop',name:'TICK',on:false});
  if(this.players.filter(p=>p.alive).length<2){this.nukeObject=null;return;}
  this.nuke=true;this.cameraShake={remaining:30,amplitude:0x3ae1};this.nukeEnding={phase:0,delay:0,closing:false,finished:false};this.event('BOOM');Object.assign(n,nativeNukeFlight(n,this.tick).state);n.removePending=true;
  // Original nuke entry keeps existing capture controllers in the list.
  for(const p of this.players)if(p.alive)p.nukeEntryPending=true;
 }
 enterNukePlayer(p){const entry=nativeNukeEntry([p.x,p.y,p.z],this.rand());p.nukeSolid=p.flatten?.solid!==false;p.nukeMotion={position:[p.x,p.y,p.z],speed:entry.speed,direction:entry.direction,temporary:p.fallMotion?[...p.fallMotion.temporary]:[p.lastTemporary?.x??0,p.lastTemporary?.y??0,p.lastTemporary?.z??0],pending:[p.pending.x,p.pending.y,p.pending.z]};p.forcedFloor=entry.floor;p.nukeFrameBase=p.rollFrameBase??(p.frame-Math.floor(p.phase/Q));p.phase=p.flatten?.phase??p.phase;p.meshDiameter=p.flatten?.meshDiameter??p.meshDiameter;p.flatten=null;p.motion={speed:entry.speed,dir:{x:entry.direction[0],y:entry.direction[1],z:entry.direction[2]}};p.motionCapped=false;p.falling=true;p.fallKind='nuke';p.lastImpact={tick:this.tick,kind:'nuke'};}

 updateArena(){
  if(this.arena===8&&this.pendingTilt){this.tiltAngle=nativeTiltControl(this.tiltAngle,this.pendingTilt);this.tilt=nativeSin(this.tiltAngle)/nativeCos(this.tiltAngle);this.pendingTilt=0;}
 }
 updateElevators(){for(const e of [...this.elevators].reverse()){Object.assign(e,nativePlatformUpdate(e));e.target=['rising','raise_finish','raised'].includes(e.mode)?0x24000:0;}}
 updateAfterimages(){this.afterimages=this.afterimages.filter(a=>!a.removePending);for(const image of [...this.afterimages].reverse()){if(image.readyTick>this.tick)continue;const p=this.players[image.owner];Object.assign(image,nativeAfterimageStep(image,p.flatten?.meshDiameter??p.meshDiameter,this.camera.matrix));if(p.alive)p.cameraVertex=image.projected;}}
 updateGlassShards(){for(const s of this.glassShards)if(s.removePending){this.glassShardDepth.order=this.glassShardDepth.order.filter(id=>id!==s.objectId);this.glassShardDepth.priorities.delete(s.objectId);}this.glassShards=this.glassShards.filter(s=>!s.removePending);for(const shard of [...this.glassShards].reverse())if(shard.readyTick<=this.tick){Object.assign(shard,nativeGlassShardStep(shard));shard.visual=nativeGlassShardVisualStep(shard,this.camera.matrix);nativeGlassShardDepthStep(this.glassShardDepth,shard);}}
 updateGlass(){for(let n=7;n>=0;n--){const g=this.glassPanels[n];if(!g.active)continue;g.visual=nativeGlassVisualStep(g.visual??nativeGlassVisualStart());const previous=g.phase>>16;Object.assign(g,nativeGlassPhase(g));if(!g.active)this.event('YIKES');else if((g.phase>>16)!==previous&&[1,2].includes(g.phase>>16))this.event('GLASS');g.visualQuad=nativeGlassQuad(g,this.camera.matrix);}}

 updateDoor(){const d=this.door,max=0x380000;
  if(d.state==='opening'){if(d.rawAngle>0x1c0000)d.rawAngle+=0x30000;if(d.rawAngle>max)d.state='open';}
  else if(d.state==='open'){if(++d.hold>120){d.state='closing';d.hold=0;this.event('CREAK');}}
  else{d.rawAngle=Math.max(0,d.rawAngle-0x20000);if(d.rawAngle===0)d.state='opening';}
  d.angle=clamp(d.rawAngle/max,0,1);
 }
 secondChance(p){
  if(p.second<0)return;const i=p.input;
  const bindings=nativeSecondChanceBindings(this.arena,p.second);
  if(!p.secondInitialized){p.secondInitialized=true;if(this.arena===1){const b=this.bumpers[bindings[0]];p.bumperControl={origin:[b.x,b.y],offset:[0,0]};return;}if(this.arena===5){p.platformControl={counter:16,phase:0};return;}if(this.arena===8&&p.second===1){p.doorCounter=90;return;}}
  if(this.arena===1){const b=this.bumpers[bindings[0]],mask=(i.x<0?0x400:i.x>0?0x800:0)|(i.y<0?0x100:i.y>0?0x200:0),result=nativeBumperControl(p.bumperControl.origin,p.bumperControl.offset,mask);p.bumperControl.offset=result.offset;[b.x,b.y]=result.position;}
  if(this.arena===5){const result=nativePlatformControl(p.platformControl,bindings.map(n=>this.elevators[n].kind),i.charge);p.platformControl={counter:result.counter,phase:result.phase};result.commands.forEach((mode,n)=>{if(mode){this.elevators[bindings[n]].mode=mode;if(n===0)this.event(mode==='rising'?'ELEVUP':'ELEVDOWN');}});}

  if(this.arena===8){if(p.second===0){if(i.x)this.pendingTilt=-i.x;}else{const control=nativeDoorControl(p.doorCounter,i.charge);p.doorCounter=control.counter;this.door.rawAngle+=control.increment;if(i.charge&&!p.prev.charge)this.event('DOOR');}}
  p.prev={...i};
 }
 updateFlattenAnimation(p){if(p.flatten){this.syncMotion(p);const r=nativeFlattenAnimation({phase:p.flatten.phase,closing:p.flatten.closing,active:p.defTime>0,direction:[p.motion.dir.x,p.motion.dir.y,p.motion.dir.z],speed:p.motion.speed,diameter:Math.round(p.radius*2)});p.motion.dir={x:r.direction[0],y:r.direction[1],z:r.direction[2]};p.motion.speed=r.speed;p.frame=r.phase>>16;if(r.hiddenAuxiliary)Object.assign(p.flatten,{phase:r.phase,solid:r.solid,meshDiameter:r.meshDiameter});else{p.flatten=null;p.flattenActive=false;p.phase=0;p.defTime=0;}}}
 closeFlatten(p){p.drawPriority=0x3c;p.spriteLowPriority=0x3c;p.flattenActive=false;if(p.flatten){p.flatten.closing=true;p.flatten.solid=true;}}
 beginFall(p){p.fallMotion={position:[p.x,p.y,p.z],speed:p.motion.speed,direction:[p.motion.dir.x,p.motion.dir.y,p.motion.dir.z],temporary:[p.lastTemporary?.x??0,p.lastTemporary?.y??0,p.lastTemporary?.z??0],pending:[p.pending.x,p.pending.y,p.pending.z],remove:false};}
 updatePlayer(p){
  if(p.pendingRemoval){this.eliminate(p);return;}
  if(p.nukeEntryPending){p.nukeEntryPending=false;this.enterNukePlayer(p);return;}
  if(p.falling&&p.fallKind!=='nuke'){const auxiliaryPriority=p.drawPriority;if(!p.fallMotion){this.syncMotion(p);this.beginFall(p);}p.forcedFloor=-99*Q;p.fallMotion.position=[p.x,p.y,p.z];p.fallMotion.speed=p.motion.speed;p.fallMotion.direction=[p.motion.dir.x,p.motion.dir.y,p.motion.dir.z];p.fallMotion.pending=[p.pending.x,p.pending.y,p.pending.z];p.fallMotion=nativeFallActor({...p.fallMotion,solid:this.contactSolid(p)});[p.x,p.y,p.z]=p.fallMotion.position;[p.vx,p.vy,p.vz]=p.fallMotion.velocity;p.pendingRemoval=p.fallMotion.remove;p.motionVelocity={x:p.vx,y:p.vy,z:p.vz};p.drawPriority=p.y>=8*Q?0x80000000:100;p.shadow.flags=(p.shadow.flags|0x80000000)>>>0;this.updatePlayerPresentation(p,p.forcedFloor,auxiliaryPriority);this.resizePlayer(p);return;}
  if(p.fallKind==='nuke'&&p.nukeMotion){p.nukeMotion.pending=[p.pending.x,p.pending.y,p.pending.z];p.nukeMotion=nativeNukeActor({...p.nukeMotion,solid:this.contactSolid(p)});[p.x,p.y,p.z]=p.nukeMotion.position;[p.vx,p.vy,p.vz]=p.nukeMotion.velocity;[p.pending.x,p.pending.y,p.pending.z]=p.nukeMotion.pending;this.updatePlayerPresentation(p,p.forcedFloor);this.resizePlayer(p);p.drawPriority=nativeSpritePriority(p.y,p.z,p.drawPriority??p.spriteLowPriority??0x3c);p.shadow.flags=(p.shadow.flags|0x80000000)>>>0;p.chargeVisual.flags=(p.chargeVisual.flags|0x80000000)>>>0;if(p.berthaOverlay)p.berthaOverlay.priority=(p.drawPriority+1)>>>0;p.phase=(p.phase+0x16666)|0;if(p.phase>=12*Q)p.phase-=12*Q;else if(p.phase<0)p.phase+=12*Q;p.frame=p.nukeFrameBase+Math.floor(p.phase/Q);p.displayFrame=p.frame;return;}
  p.animationJump=false;this.syncMotion(p);const i=p.input,s=stat(p),previousDefTime=p.defTime,impulse=p.pending;p.pending={x:0,y:0,z:0};let ground=this.floor(p.x,p.y,p.radius);const inputFloor=p.forcedFloor??p.surfaceFloor??ground,grounded=inputFloor!==null&&p.z<=inputFloor+0x3333;p.surfaceFloor=ground;let defenseStarted=false;
  if(this.controlsEnabled){p.chargeActive=false;for(let j=0;j<4;j++)p.cool[j]=Math.max(0,p.cool[j]-1);p.defTime=Math.max(0,p.defTime-1);p.offTime=Math.max(0,p.offTime-1);
   if(!i.charge){if(i.x*p.vx<s[3])impulse.x+=i.x*s[2];if(i.y*p.vy<s[3])impulse.y+=i.y*s[2];}
   if(previousDefTime>0&&p.defTime===0){if(p.id===0)this.closeFlatten(p);if(p.id===5){p.radius=0xe666/2;p.cool[2]=Math.min(p.cool[2],s[14]-s[15]);}}
   if(i.charge&&p.cool[0]===0){this.aimAt(p,i);p.chargeAngle=p.aimRaw??radiansToTurn(p.aim);p.chargeHeld=true;p.chargeVisual.vertices=nativeChargeVertices(p.chargeAngle,0xb333+(p.aimFound?Math.trunc(nativeCos(this.tick<<21)/8):0));p.chargeVisual.flags&=0x7fffffff;}
   if(!i.charge&&p.prev.charge&&p.cool[0]===0){p.chargeHeld=false;p.motion.speed=s[5];p.motion.dir.x=nativeCos(p.chargeAngle);p.motion.dir.y=nativeSin(p.chargeAngle);p.cool[0]=s[6];p.chargeActive=true;this.event('CHARGE');}
   else if(p.cool[0]>0&&!(p.prev.charge&&!i.charge)){if(s[6]-p.cool[0]>s[7])p.aimLocked=false;if((this.tick&1)===0&&(p.aimLocked??p.aimTarget>=0)&&s[6]-p.cool[0]<=s[7])this.afterimages.push(nativeAfterimageBirth(p,this.nextObjectId++,this.tick+(this.spawnDeferred?1:0)));const target=this.players[p.aimHandle??(p.aimTarget>=0?p.aimTarget:0)],bearing=target?.alive&&target!==p?nativeHeading(target.x-p.x,target.y-p.y):null,current=p.heading,tracking=nativeChargeTracking(current,bearing,p.cool[0],s[6],s[7]);p.chargeActive=tracking.active;p.cool[0]=tracking.remaining;if(bearing!==null&&tracking.active){p.motion.speed=s[5];if(tracking.angle!==null){p.motion.dir.x=nativeCos(tracking.angle);p.motion.dir.y=nativeSin(tracking.angle);}}}
   if(p.prev.jump&&!i.jump){p.cool[1]=Math.min(p.cool[1],s[10]-s[11]);if(p.cool[1]<s[10]-10&&p.motion.dir.z>0)p.motion.dir.z=0;}
   if(i.jump&&!p.prev.jump&&p.cool[1]===0&&grounded){impulse.z+=s[9];p.cool[1]=s[10];p.animationJump=true;this.event('JUMP');}
   if(p.prev.offense&&!i.offense){if(p.id!==8)p.cool[2]=Math.min(p.cool[2],s[14]-s[15]);p.offTime=0;if(p.id===8)p.milkActive=false;}
   if(i.offense&&!p.prev.offense&&p.cool[2]===0){this.aimAt(p,i,'offense');if(this.offense(p)!==false)p.cool[2]=s[14];}
   if(p.id===8&&i.offense&&p.cool[2]>0&&p.cool[2]<s[14]-s[15])p.milkActive=false;
   if(p.id===2&&p.cool[2]>0&&p.cool[2]>=s[14]-s[15]&&i.offense){this.aimAt(p,i,'offense');this.scream(p);}
   if(p.prev.defense&&!i.defense){p.defTime=0;if(p.id===0)this.closeFlatten(p);if(p.id===5)p.radius=0xe666/2;if(p.id===5)p.cool[2]=Math.min(p.cool[2],s[14]-s[15]);if(p.id===0||p.id===2)p.cool[3]=Math.min(p.cool[3],s[18]-s[19]);if(p.id===8){p.brakesActive=false;p.cool[1]=Math.min(p.cool[1],s[10]-s[11]);}}
   if(i.defense&&!p.prev.defense&&p.cool[3]===0){defenseStarted=true;p.cool[3]=s[18];p.defTime=s[19];if(p.id===0){p.drawPriority=10;p.spriteLowPriority=10;p.flattenActive=true;p.flatten={phase:0,closing:false,solid:true,meshDiameter:0xe666};impulse.x=impulse.y=0;p.motion.dir.x=p.motion.dir.y=0;}if(p.id===2){p.enlarging=true;p.motion.speed-=Math.trunc(p.motion.speed/4);}if(p.id===8)p.brakesActive=true;this.event({0:'FLATTEN',2:'BIG',5:'SHIELD',8:'BRAKES'}[p.id]);}
   if(p.id===0&&i.defense&&p.cool[3]>0&&!p.flatten?.closing){p.motion.dir.x=p.motion.dir.y=0;p.flattenActive=true;if(p.cool[3]===s[18]-s[19])this.closeFlatten(p);}
  }
  p.shadow.vertices=nativeShadowVertices(p.z,inputFloor??0,Math.round(p.radius*2));
  p.drawPriority=nativeSpritePriority(p.y,p.z,p.drawPriority??p.spriteLowPriority??0x3c);p.shadow.priority=(p.drawPriority-1)>>>0;
  const previousFlatten=!!p.flatten;this.animate(p);this.updateFlattenAnimation(p);
  if(p.id===0){if(p.flatten)p.shadow.flags=(p.shadow.flags|0x80000000)>>>0;else if(previousFlatten)p.shadow.flags&=0x7fffffff;}
  const flatten=p.id===0&&p.defTime>0;
  const platform=this.arena===5?this.elevators.find(e=>p.x>=e.x-Q&&p.x<e.x+Q&&p.y>=e.y-Q&&p.y<e.y+Q):null;
  if(flatten){p.motion.dir.x=p.motion.dir.y=0;}
  else if(this.controlsEnabled){
   // Brakes write next-update impulses; they do not scale today's motion directly.
   if(p.id===8&&i.defense&&p.cool[3]>0&&(defenseStarted||((s[18]-p.cool[3])&1)===0)){p.pending.x-=Math.trunc(p.vx/2);p.pending.y-=Math.trunc(p.vy/2);if(!defenseStarted){p.brakesActive=p.cool[3]>=s[18]-s[19]&&p.motion.speed>0;if(!p.brakesActive)p.cool[1]=Math.min(p.cool[1],s[10]-s[11]);}}

  }
  const exterior=nativeExteriorCallback(this.arena,p.x,p.y);this.applyBoundary(p);
  const coefficients=this.surfaceCoefficients(p),doorCell=this.arena===8&&p.x>=-2*Q&&p.x<2*Q&&p.y>=-2*Q&&p.y<2*Q;
  if(exterior){if(p.z<(exterior==='drop4'?4*Q:1)){p.falling=true;p.fallKind='edge';this.event('FALLING');}else p.pending.z+=GRAVITY;}
  else if(platform){const result=nativePlatformTop(this.nativeActor(p),platform);[p.x,p.y,p.z]=result.position;[p.pending.x,p.pending.y,p.pending.z]=result.pending;ground=result.floor;if(result.raise){platform.mode='rising';this.event('ELEVUP');}}
  else if(doorCell){
   const state={opening:1,open:2,closing:-1},result=nativeTrapSurface({...this.nativeActor(p),temporary:[impulse.x,impulse.y,impulse.z]},this.door.rawAngle,this.tiltAngle,this.tick,state[this.door.state]);
   this.door.rawAngle=result.angle;this.door.state=result.doorState===1?'opening':result.doorState===2?'open':'closing';
   [p.x,p.y,p.z]=result.position;p.motion.dir={x:result.direction[0],y:result.direction[1],z:result.direction[2]};[impulse.x,impulse.y,impulse.z]=result.temporary;[p.pending.x,p.pending.y,p.pending.z]=result.pending;
   if(result.falling){p.drawPriority=100;p.falling=true;p.fallKind='trap';this.event('FALLING');}
  }else if(coefficients){
   if(this.arena===8)p.motion.speed=Math.max(0,p.motion.speed-s[4]);
   const result=nativeSlope({...this.nativeActor(p),floor:ground},[impulse.x,impulse.y,impulse.z],coefficients);
   p.motion.dir={x:result.direction[0],y:result.direction[1],z:result.direction[2]};[impulse.x,impulse.y,impulse.z]=result.temporary;p.pending.z+=result.pending[2];p.z=result.z;
  }else{if(!platform)p.motion.speed-=s[4];if(ground===null||p.z>ground)p.pending.z+=GRAVITY;else p.z=ground;}
  // A floor callback can select next update's fall handler; the current normal
  // callback still runs421d10 contacts while its solid flag remains set.
  // Retain+0x1ac across movement; opponents/AI read the preceding dispatched floor.
  p.surfaceFloor=ground;
  // 0x421d10 walks only later list nodes and calls their callback(other, current).
  for(const other of this.players)if(other.slot>p.slot)this.collide(other,p);
  this.projectileContacts(p);
  if(this.arena===5&&this.contactSolid(p))for(const e of [...this.elevators].reverse())if(e.kind!==0x5002&&e.kind!==-1){const result=nativePlatformSide(this.nativeActor(p),e,this.tick);if(!result.hit)continue;[p.x,p.y,p.z]=result.position;p.motion.dir={x:result.direction[0],y:result.direction[1],z:result.direction[2]};if(result.lower){e.mode='lowering';this.event('ELEVDOWN');}}
  if(this.arena===1)for(let n=7;n>=0;n--)this.glassContact(p,n);
  if(this.arena===1&&this.contactSolid(p))for(const bumper of this.bumpers){
   const result=nativeBumperContact(this.nativeActor(p),{...bumper,diameter:2*Q,force:-13107});if(!result.hit)continue;bumper.visual??=nativeBumperVisualStart();bumper.visual.flags|=result.bumperFlags;
   p.x=result.position[0];p.y=result.position[1];ground=result.floor;p.motion.dir={x:result.direction[0],y:result.direction[1],z:result.direction[2]};[p.pending.x,p.pending.y,p.pending.z]=result.pending;if(result.bumperFlags===1)this.event((this.frameRandom&1)?'BUMPER1':'BUMPER2');p.lastImpact={tick:this.tick,kind:'bumper'};
  }

  p.lastTemporary={...impulse};p.motion.speed=Math.max(0,p.motion.speed);
  p.vx=nativeMul(p.motion.dir.x,p.motion.speed)+impulse.x;
  p.vy=nativeMul(p.motion.dir.y,p.motion.speed)+impulse.y;
  p.vz=nativeMul(p.motion.dir.z,p.motion.speed)+impulse.z;
  if(p.flatten?.solid===false)p.vx=p.vy=0;
  // 0x4155b0 clamps downward displacement to the current floor before movement.
  if(ground!==null&&p.vz<ground-p.z)p.vz=ground-p.z;
  p.surfaceFloor=ground;p.x+=p.vx;p.y+=p.vy;p.z+=p.vz;
  this.updatePlayerPresentation(p,ground??0);this.resizePlayer(p);this.normalizeMotion(p);if(this.controlsEnabled)p.prev={...i};if(p.falling)this.beginFall(p);
 }
 updatePlayerPresentation(p,floor,auxiliaryPriority=p.drawPriority){p.shadow.quad=nativeShadowQuad(p.shadow.vertices,[p.x,p.y,p.z],p.flatten?.meshDiameter??p.meshDiameter,this.camera.matrix);p.displayFrame=p.id===5&&p.defTime>0?55:p.frame;p.cameraVertex=nativeProject([p.x,p.y,p.z],this.camera.matrix);p.visual={...nativePlayerDeformation({speciesFlags:stat(p)[0],z:p.z,floor,vz:p.vz,jumpStarted:p.animationJump,activeDefense:!!(this.nativeActor(p).active&0x800),speed:Math.max(0,p.motion.speed),offenseReset:stat(p)[14],offenseCounter:p.cool[2]},p.visual),quad:nativePlayerQuad([p.x,p.y,p.z],p.flatten?.meshDiameter??p.meshDiameter,this.camera.matrix)};this.updateActorAuxiliaries(p,auxiliaryPriority);}
 updateActorAuxiliaries(p,priority=p.drawPriority){if(p.chargeHeld&&p.chargeVisual.vertices)Object.assign(p.chargeVisual,nativeChargeVisual([p.x,p.y,p.z],p.chargeVisual.vertices,this.camera.matrix,p.chargeVisual),{priority:(priority-1)>>>0});else p.chargeVisual.flags=(p.chargeVisual.flags|0x80000000)>>>0;if(p.berthaOverlay&&!p.animationJump)Object.assign(p.berthaOverlay,nativeBerthaOverlay(p.visual.quad,p.berthaOverlay.phase),{priority:(priority+1)>>>0});nativePriorityChange(p.chargeShadowDepth,'shadow',p.shadow.priority);nativePriorityChange(p.chargeShadowDepth,'charge',p.chargeVisual.priority);}
 resizePlayer(p){if(p.id!==2)return;const s=stat(p),result=nativeEnlarge(Math.round(p.radius*2),p.cool[3],s[18],s[19],p.enlarging);if(p.enlarging)p.meshDiameter=result.meshDiameter;p.radius=result.diameter/2;p.enlarging=result.active;}
 glassContact(p,n){if(!this.contactSolid(p))return;const g=this.glassPanels[n];if(!g.active)return;this.syncMotion(p);const result=nativeGlassImpact(this.nativeActor(p),g);if(!result.hit)return;[p.x,p.y,p.z]=result.position;p.motion.dir={x:result.direction[0],y:result.direction[1],z:result.direction[2]};[p.pending.x,p.pending.y,p.pending.z]=result.pending;g.damage=result.damage;g.visual??=nativeGlassVisualStart();g.visual.amplitude=result.amplitude;g.visual.wobbleStep=result.wobbleStep;this.glass[n]=g.damage;for(let count=0;count<result.shards;count++){const shard=nativeGlassShardBirth([g.x,g.y,0],g.normal,this.frameRandom,[this.rand(),this.rand(),this.rand()]);shard.visual=nativeGlassShardVisualBirth(shard.position,g.visualQuad??[[0,0],[0,0],[0,0],[0,0]],g.visual.brightness);Object.assign(shard,{objectId:this.nextObjectId++,readyTick:this.tick+(this.spawnDeferred?1:0)});nativeGlassShardDepthInsert(this.glassShardDepth,shard);this.glassShards.push(shard);}p.lastImpact={tick:this.tick,kind:'glass'};}
 normalizeMotion(p,cap=true){p.motion=nativeNormalize(p.vx,p.vy,p.vz,p.motion.dir);p.motionCapped=cap;if(cap)p.motion.speed=Math.min(MAX_SPEED,p.motion.speed);p.motionVelocity={x:p.vx,y:p.vy,z:p.vz};}
 syncMotion(p){if(p.vx!==p.motionVelocity.x||p.vy!==p.motionVelocity.y||p.vz!==p.motionVelocity.z)this.normalizeMotion(p,false);}
 limitSpeed(p){this.syncMotion(p);p.motion.speed=Math.min(MAX_SPEED,p.motion.speed);}
 applyBoundary(p){const result=nativeBoundary(this.nativeActor(p),this.arena);[p.x,p.y,p.z]=result.position;p.motion.dir={x:result.direction[0],y:result.direction[1],z:result.direction[2]};return result.mask;}
 animate(p){
  const i=p.input,mask=(i.x>0?0x800:i.x<0?0x400:0)|(i.y>0?0x200:i.y<0?0x100:0);
  const r=nativeRollingAnimation({direction:[p.motion.dir.x,p.motion.dir.y,p.motion.dir.z],speed:p.motion.speed,mask,lastMask:p.rolling?.lastMask??0,drift:p.rolling?.drift??[0,0],phase:p.phase,jumpStarted:p.animationJump,inputScale:0x20});
  p.rolling=r;p.heading=r.heading;p.rollFrameBase=r.base;
  if(!p.flatten){p.phase=r.phase;p.frame=r.base+(p.phase>>16);}
 }

 nativeActor(p){return {flags:stat(p)[0],active:((p.id===0?p.flattenActive:p.id===8?p.brakesActive:p.defTime>0||(p.id===2&&p.enlarging))?0x800:0)|(p.flatten?.closing?0x20:0),heading:p.heading,pending:[p.pending.x,p.pending.y,p.pending.z],species:p.id,diameter:Math.round(p.radius*2),direction:[p.motion.dir.x,p.motion.dir.y,p.motion.dir.z],speed:p.motion.speed,velocity:[p.vx,p.vy,p.vz],position:[p.x,p.y,p.z],floor:p.forcedFloor??p.surfaceFloor??this.floor(p.x,p.y,p.radius)??-3*Q};}
 surfaceCoefficients(p){
  let angle=null;
  if(this.arena===1&&(p.x>=4*Q||p.x< -4*Q))angle=p.x>=4*Q?0x200000:-0x200000;
  else if(this.arena===8&&this.tiltAngle!==0)angle=this.tiltAngle;
  if(angle===null)return null;
  const sine=nativeSin(angle),cosine=nativeCos(angle),tangent=Math.abs(cosine)>0x100?Math.trunc(sine*Q/cosine):0x3e70000;return {angle,sine,cosine,tangent};
 }
 applyContactMotion(p,result){if(result.pending)[p.pending.x,p.pending.y,p.pending.z]=result.pending;p.vx=result.velocity[0];p.vy=result.velocity[1];p.vz=result.velocity[2];p.motion={speed:result.speed,dir:{x:result.direction[0],y:result.direction[1],z:result.direction[2]}};p.motionVelocity={x:p.vx,y:p.vy,z:p.vz};p.motionCapped=false;}
 endCharge(p){p.chargeActive=false;p.aimLocked=false;p.cool[0]=Math.min(p.cool[0],stat(p)[6]-stat(p)[7]);}
 contactSolid(p){return p.fallKind==='nuke'?p.nukeSolid!==false:p.flatten?.solid!==false;}
 collide(a,b){
  if(!a.alive||!b.alive||Math.abs(a.z-b.z)>a.radius+b.radius)return;
  if(!this.contactSolid(a)||!this.contactSolid(b))return;
  this.syncMotion(a);this.syncMotion(b);const dx=a.x-b.x,dy=a.y-b.y,{distance:d,angle}=nativeDistance(dx,dy),sum=Math.trunc(a.radius+b.radius);if(d>sum)return;
  const unfold=nativeUnfoldContact(this.nativeActor(a),this.nativeActor(b),angle);
  if(unfold){const victim=unfold.actor==='a'?a:b;[victim.pending.x,victim.pending.y,victim.pending.z]=unfold.pending;victim.lastImpact={tick:this.tick,kind:'marble',source:victim===a?b.slot:a.slot};this.events.push({type:'collision',a:a.slot,b:b.slot,unfold:true});this.event('CLACK');return;}
  const floorA=a.forcedFloor??a.surfaceFloor??this.floor(a.x,a.y,a.radius),floorB=b.forcedFloor??b.surfaceFloor??this.floor(b.x,b.y,b.radius);
  if((a.motion.dir.z<0&&(floorA===null||a.z>floorA))||(b.motion.dir.z<0&&(floorB===null||b.z>floorB))){
   const higher=a.z>b.z?a:b,lower=higher===a?b:a,angle=nativeHeading(higher.x-lower.x,higher.y-lower.y),planar=(d+1)>>3,vertical=(0xffff-d)>>3;
   higher.pending.x=nativeMul(nativeCos(angle),planar);higher.pending.y=nativeMul(nativeSin(angle),planar);higher.pending.z=vertical;
   lower.pending.x=(-higher.pending.x)|0;lower.pending.y=(-higher.pending.y)|0;lower.pending.z=(-vertical)|0;
   a.lastImpact={tick:this.tick,kind:'marble',source:b.slot};b.lastImpact={tick:this.tick,kind:'marble',source:a.slot};this.events.push({type:'collision',a:a.slot,b:b.slot,descending:true});this.event('CLACK');return;
  }
  // 0x421e40 separates callback argument 2, even for an active shield.
  b.x=a.x-nativeMul(nativeCos(angle),sum+131);b.y=a.y-nativeMul(nativeSin(angle),sum+131);
  const response=nativeBodyResponse(this.nativeActor(b),this.nativeActor(a),angle);this.applyContactMotion(b,response.a);this.applyContactMotion(a,response.b);
  if(a.chargeActive)this.endCharge(a);else if(b.chargeActive)this.endCharge(b);
  a.lastImpact={tick:this.tick,kind:'marble',source:b.slot};b.lastImpact={tick:this.tick,kind:'marble',source:a.slot};this.events.push({type:'collision',a:a.slot,b:b.slot});this.event('CLACK');

 }
 offense(p){
  //0x418c50 rejects a neutral acquisition; keyboard auto-aim is human-only.
  if((p.slot!==0||!this.keyboardAssistance)&&p.id===5&&!p.input.x&&!p.input.y)return false;
  if(p.id===2){p.offTime=stat(p)[15];this.event('SCREAM');return;}
  if(p.id===8)p.milkActive=true;
  const kind={0:'spit',5:'bubble',8:'milk'}[p.id],speed={spit:0x6147,bubble:0x4a3d,milk:0x570a}[kind];
  const shot={objectId:this.nextObjectId++,readyTick:this.tick+(this.spawnDeferred?1:0),kind,force:stat(p)[13],owner:p.slot,creator:p.slot,target:kind==='milk'&&p.aimFound===false?-1:p.aimTarget??-1,angle:p.aimRaw??radiansToTurn(p.aim),age:0,radius:{spit:0x7333/2,bubble:0x9999/2,milk:0xe666/2}[kind],vz:kind==='spit'?0x1999:0,pending:[0,0,kind==='spit'?0x1999:0],x:p.x,y:p.y,z:p.z+(kind==='milk'?0x4ccc:0),dx:nativeCos(radiansToTurn(p.aim)),dy:nativeSin(radiansToTurn(p.aim)),speed,life:kind==='bubble'?61:kind==='milk'?1:75};
  if(kind==='bubble'){const initial=nativeProjectileMotion({position:[shot.x,shot.y,shot.z],direction:[shot.dx,shot.dy,0],speed:shot.speed,pending:[0,0,0]});[shot.x,shot.y,shot.z]=initial.position;[shot.dx,shot.dy,shot.dz]=initial.direction;shot.speed=initial.speed;}
  if(kind==='bubble')shot.drawPriority=nativeProjectilePriority(p.y,p.surfaceFloor??0);
  if(kind!=='bubble')shot.visual={flags:0,quad:[[0,0],[0,0],[0,0],[0,0]],rotation:shot.angle,priority:nativeProjectilePriority(p.y,kind==='spit'?(p.surfaceFloor??0)+0x4ccc:0)};
  this.projectiles.push(shot);this.event({0:'SPIT',5:'BUBBLE',8:'MOO'}[p.id]);
 }
 scream(p){
  const i=p.input,mask=(i.x>0?0x800:i.x<0?0x400:0)|(i.y>0?0x200:i.y<0?0x100:0);
  // Neutral keyboard auto-aim is an adaptation; native pulses use held directions.
  const effectiveMask=mask||(p.slot===0&&this.keyboardAssistance?[0x800,0xa00,0x200,0x600,0x400,0x500,0x100,0x900][Math.round((radiansToTurn(p.aim)&0xffffff)/0x200000)&7]:0);
  const actors=this.players.map(t=>({position:[t.x,t.y,t.z],pending:[t.pending.x,t.pending.y,t.pending.z],present:t.alive,blocksScream:!!(stat(t)[0]&0x10),activeDefense:t.defTime>0}));
  const result=nativeScreamPulse(p.slot,effectiveMask,actors,p.aimHandle??p.screamFlags??0,this.tick);p.screamFlags=result.flags;p.aimHandle=result.flags&3;
  for(const [slot,force] of result.pending.entries())[this.players[slot].pending.x,this.players[slot].pending.y,this.players[slot].pending.z]=force;
  if(result.target>=0){const target=this.players[result.target];p.aimTarget=result.target;p.aim=turnToRadians(nativeHeading(target.x-p.x,target.y-p.y));if(!(actors[result.target].blocksScream&&actors[result.target].activeDefense))target.lastImpact={tick:this.tick,kind:'scream',source:p.slot};}
  if((this.tick&3)===0){this.passiveEffects.push({objectId:this.nextObjectId++,type:'screamWave',value:0x51e,readyTick:this.tick+(this.spawnDeferred?1:0),visual:nativeScreamVisualBirth([p.x,p.y,p.z],result.waves[0],this.frameRandom,this.camera.matrix)});}
 }

 queueImpulse(p,x,y){p.pending.x=x;p.pending.y=y;}
 capturePlayer(p,owner,age=0,objectId=this.nextObjectId++){const capture={objectId,owner,target:p.slot,time:90-age,readyTick:this.tick,initializeWarp:true};this.captures.push(capture);p.captured=capture;return capture;}
 updateCaptures(attachments=this.captures){
  const expired=new Set();
  for(const c of attachments){
   const owner=this.players[c.owner],p=this.players[c.target];
   if(c.removePending){if(p)p.captureWarp=false;expired.add(c);continue;}
   if(c.initializeWarp){if(p)p.captureWarp=true;c.initializeWarp=false;}
   if(this.tick<=c.readyTick)continue;
   --c.time;
   if(!owner?.alive||!p?.alive||c.time<0){if(p)p.captureWarp=false;c.removePending=true;continue;}
   p.pending.x+=(owner.input.x||0)*0x28f;p.pending.y+=(owner.input.y||0)*0x28f;
   const floor=p.forcedFloor??p.surfaceFloor??this.floor(p.x,p.y,p.radius);
   if(p.z-(p.falling?-99*Q:(floor??-3*Q))<2*Q)p.pending.z+=0xa3d;
   else{
    //0x432eb0 changes normalized Z only; the last integrated velocity is kept.
    const forced=p.fallKind==='nuke'?p.nukeMotion:p.falling?p.fallMotion:null;
    if(forced){forced.direction[2]-=Math.trunc(forced.direction[2]*3/4);p.motion={speed:forced.speed,dir:{x:forced.direction[0],y:forced.direction[1],z:forced.direction[2]}};}
    else{this.syncMotion(p);p.motion.dir.z-=Math.trunc(p.motion.dir.z*3/4);}
   }
  }
  this.captures=this.captures.filter(c=>!expired.has(c));
  for(const p of this.players)p.captured=this.captures.filter(c=>c.target===p.slot&&!c.removePending).at(-1)??null;
 }

 trackProjectile(shot,targetSlot){
  const target=this.players[targetSlot];if(!target?.alive)return;
  const old=shot.angle??nativeHeading(shot.dx,shot.dy),next=nativeHeading(target.x-shot.x,target.y-shot.y);
  shot.angle=Math.abs(old-next)>0x2a0000?old:next;
  shot.dx=nativeCos(shot.angle);shot.dy=nativeSin(shot.angle);
 }
 projectileContact(shot,p){
  if(shot.contactSolid===false||(shot.life<=0&&!shot.hit&&!shot.removePending)||!this.contactSolid(p))return false;
  //0x421d10 may dispatch a deletion-marked spit again before its manager turn.
  // Shield sensor0x433a40 is non-solid; body geometry remains ordinary.
  const radius=shot.kind==='milk'?Math.trunc(p.radius):Math.trunc(p.radius+shot.radius),dx=p.x-shot.x,dy=p.y-shot.y,dz=shot.z-p.z;
  const vertical=shot.kind==='milk'?dz>=0&&dz<=radius:Math.abs(dz)<=radius;
  const planar=Math.abs(dx)<=radius&&Math.abs(dy)<=radius&&(shot.kind==='milk'||nativeDistance(dx,dy).distance<=radius);
  if(!p.alive||p.slot===shot.creator||!vertical||!planar)return false;
  if(!this.players[shot.creator]?.alive){
   // Spit/bubble callbacks still record contact after creator removal, but
   // cannot apply its force or initialize capture. Milk's null-owner path is
   // guarded here rather than reproducing a native invalid dereference.
   if(shot.kind==='milk')return false;
   shot.hitTarget=p.slot;if(shot.kind==='spit'){shot.hit=true;shot.life=0;}return true;
  }
  if(shot.kind==='bubble'){if(!shot.removePending)this.capturePlayer(p,shot.creator,shot.age??0,shot.objectId);shot.contactSolid=false;}
  else{p.pending.x=nativeMul(nativeCos(shot.angle??nativeHeading(shot.dx,shot.dy)),shot.force);p.pending.y=nativeMul(nativeSin(shot.angle??nativeHeading(shot.dx,shot.dy)),shot.force);if(shot.kind==='milk'){shot.target=p.slot;shot.contactSolid=false;if(!shot.removePending)this.passiveEffects.push({objectId:shot.objectId,type:'milkAttachment',value:0,target:p.slot,readyTick:this.tick,angle:shot.angle??nativeHeading(shot.dx,shot.dy),species:this.players[shot.creator].id,frame:nativeProjectileFrame('milk',shot.age??0),flags:shot.visual?.flags??0});}}
  shot.hit=true;shot.hitTarget=p.slot;shot.life=0;p.lastImpact={tick:this.tick,kind:shot.kind,source:shot.owner};if(shot.kind!=='milk')this.effects.push({type:'hit',x:p.x,y:p.y,life:12});return true;
 }
 projectileContacts(p){
  for(const shot of nativeEffectOrder(this.projectiles))this.projectileContact(shot,p);
 }
 hasFollowing200(){return this.projectiles.some(s=>s.kind!=='spit')||this.captures.length>0||this.passiveEffects.length>0||this.players.some(p=>!p.alive&&p.second>=0&&p.secondObjectId!==null);}
 updateEffects(){
  const controllers=this.players.filter(p=>!p.alive&&p.second>=0&&p.secondObjectId!==null).map(p=>({objectId:p.secondObjectId,controller:p}));
  const scheduled=nativeEffectOrder([...this.projectiles,...this.captures,...this.passiveEffects,...controllers]);
  for(const [index,object]of scheduled.entries()){
   if(object.readyTick>this.tick)continue;
   if(object.controller){if(!(object.controller.secondReadyTick>this.tick))this.secondChance(object.controller);}
   else if(object.type){if(object.removePending){this.passiveEffects=this.passiveEffects.filter(e=>e!==object);continue;}if(object.type==='screamWave'&&object.visual)object.visual=nativeScreamVisualStep(object.visual,this.camera.matrix,this.floor(object.visual.position[0],object.visual.position[1]));Object.assign(object,nativePassiveEffect(object.type,object.value,object.target===undefined||this.players[object.target]?.alive));if(object.type==='milkAttachment'&&object.particle&&object.species!==undefined){const p=this.players[object.target];this.milkParticles.push({...nativeMilkParticleBirth([p.x,p.y,p.z],object.angle,this.frameRandom,this.camera.matrix,{flags:object.flags}),objectId:this.nextObjectId++,species:object.species,frame:object.frame,readyTick:this.tick+(index===scheduled.length-1?1:0)});}}
   else if(object.kind)this.updateProjectiles([object]);else this.updateCaptures([object]);
  }
 }

 updateMilkParticles(){this.milkParticles=this.milkParticles.filter(p=>!p.removePending);for(const p of [...this.milkParticles].reverse())if(p.readyTick<=this.tick)Object.assign(p,nativeMilkParticleStep(p,this.frameRandom,this.camera.matrix));}

 updateProjectiles(shots=this.projectiles){
  shots:for(const shot of shots){
   if(shot.readyTick>this.tick)continue;
   if(shot.kind!=='bubble')shot.visual??={flags:0,quad:[[0,0],[0,0],[0,0],[0,0]],rotation:shot.angle};
   const creator=this.players[shot.creator??shot.owner];
   if(shot.removePending){shot.life=0;shot.deleted=true;continue;}
   if(shot.life<=0||!creator?.alive){shot.life=0;continue;}
   const milkReleased=shot.kind==='milk'&&(this.winnerPresentation&&creator.slot===this.winner||(creator.falling?creator.milkActive===false:!creator.input.offense||creator.cool[2]<stat(creator)[14]-stat(creator)[15]));
   // Milk has no native age timeout; its finite life field is an enabled sentinel.
   if(shot.kind!=='milk')shot.life--;shot.age=(shot.age??0)+1;
   if(shot.kind==='bubble'){if(shot.age>=61){shot.removePending=true;shot.life=0;continue;}if((this.tick&7)===0&&(creator.aimLocked??creator.aimTarget>=0))this.trackProjectile(shot,creator.aimHandle??creator.aimTarget);shot.speed=0x2852+(this.frameRandom&0x1fff);}
   if(shot.kind==='spit')shot.visual.rotation=shot.angle;
   const motion=nativeProjectileMotion({position:[shot.x,shot.y,shot.z],direction:[shot.dx,shot.dy,shot.dz??0],speed:shot.speed,pending:shot.pending});[shot.x,shot.y,shot.z]=motion.position;[shot.dx,shot.dy,shot.dz]=motion.direction;shot.speed=motion.speed;shot.pending=motion.pending;shot.vz=motion.velocity[2];
   if(this.arena===5)for(const e of this.elevators){const result=nativePlatformProjectile({species:{spit:0x102,bubble:0x1be,milk:0x1bc}[shot.kind],position:[shot.x,shot.y,shot.z],direction:[shot.dx,shot.dy,shot.dz??0],diameter:Math.round(shot.radius*2)},e,this.tick,shot.angle,shot.target);[shot.x,shot.y,shot.z]=result.position;[shot.dx,shot.dy,shot.dz]=result.direction;shot.angle=result.angle;shot.target=result.target;if(result.lower){e.mode='lowering';this.event('ELEVDOWN');}if(result.remove){shot.life=0;shot.removePending=true;continue shots;}}

   if(this.arena===1)for(const bumper of this.bumpers){const result=nativeBumperProjectile({species:{spit:0x102,bubble:0x1be,milk:0x1bc}[shot.kind],diameter:Math.round(shot.radius*2),position:[shot.x,shot.y,shot.z],velocity:motion.velocity},{...bumper,diameter:2*Q});[shot.x,shot.y,shot.z]=result.position;if(result.remove)shot.removePending=true;}
   if(shot.kind!=='bubble'){Object.assign(shot.visual,nativePlanarProjectileVisual([shot.x,shot.y,shot.z],shot.visual.rotation,this.camera.matrix,shot.visual),{priority:nativeProjectilePriority(shot.y,shot.z)});if(shot.kind==='milk')shot.visual.rotation=shot.angle;}
   if(shot.kind==='bubble'){shot.drawPriority=nativeProjectilePriority(shot.y,shot.z);shot.visualQuad=nativePlayerQuad([shot.x,shot.y,shot.z],0x9999,this.camera.matrix);}
   const floor=this.floor(shot.x,shot.y);
   if(nativeBoundaryMask(this.arena,shot.x,shot.y,Math.round(shot.radius*2))&255)shot.removePending=true;
   if(shot.kind==='spit'){shot.pending[2]+=GRAVITY/2;if(floor!==null&&shot.z<floor)shot.removePending=true;}
   if(shot.kind==='milk'){const target=this.players[shot.target],tracking=nativeMilkTracking({position:[shot.x,shot.y,shot.z],direction:[shot.dx,shot.dy,shot.dz??0]},shot.angle,target?.alive?{position:[target.x,target.y,target.z],pending:[target.pending.x,target.pending.y,target.pending.z]}:null,this.tick);shot.angle=tracking.angle;[shot.dx,shot.dy,shot.dz]=tracking.direction;if(target?.alive)[target.pending.x,target.pending.y,target.pending.z]=tracking.targetPending;if(milkReleased)shot.removePending=true;}
   if(shot.life>0&&shot.kind==='bubble'&&floor!==null)shot.z=floor;
  }this.projectiles=this.projectiles.filter(s=>s.life>0||s.removePending&&!s.deleted);
 }
 eliminate(p){const before=this.players.filter(t=>t.alive).length;p.alive=false;p.falling=false;p.second=before>=3?this.deaths.length:-1;if(p.second>=0){p.secondObjectId=this.nextObjectId++;p.secondReadyTick=this.tick+(this.spawnDeferred?1:0);}this.deaths.push(p.slot);this.events.push({type:'eliminated',slot:p.slot});}
 cancelHumanCharge(){const p=this.players[0];p.chargeHeld=false;p.prev.charge=false;}
 snapshot(){return {tick:this.tick,arena:this.arena,seed:this.seed,winner:this.winner,players:this.players.map(p=>({id:p.id,x:p.x,y:p.y,z:p.z,vx:p.vx,vy:p.vy,vz:p.vz,alive:p.alive,lastImpact:p.lastImpact?{...p.lastImpact}:null,cool:[...p.cool],ai:p.ai.state})),door:{...this.door},glass:[...this.glass]};}
}
