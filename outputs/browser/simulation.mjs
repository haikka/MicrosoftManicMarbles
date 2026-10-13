/* Browser behavioral reconstruction. See FIDELITY.md for provenance and departures.
   Spatial state uses signed 16.16 integers. Normalization/trigonometry and ordering
   are reconstructed, not an instruction-exact port of the x86 engine. */
import tables from './tables.mjs';
export const Q=65536, GRAVITY=-2424, MAX_SPEED=0x7333;
export const CHARACTER_IDS=[0,2,5,8];
export const CHARACTERS=tables.characters;
export const ARENAS={1:'Bumpers',5:'4 Corners',8:'Trap Door'};
export const ABILITIES={0:['Yarnish spit','Flatten'],2:['Sonic scream','Enlarge'],5:['Bubble burp','Bubble shield'],8:['Milk squirt','Brakes']};
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export const fixed=v=>Math.round(v*Q);
export const mul=(a,b)=>Math.floor(a*b/Q);
const hypot=(x,y)=>Math.round(Math.hypot(x,y));
const blank=()=>({x:0,y:0,charge:false,jump:false,offense:false,defense:false});
const stat=p=>p.spec.stats_raw;
function norm(x,y){const d=hypot(x,y);return d?[Math.round(x*Q/d),Math.round(y*Q/d)]:[Q,0];}
export class World {
 constructor({arena=1,character=0,seed=1996,difficulty='normal'}={}){
  this.arena=Number(arena);this.seed=seed>>>0;this.difficulty=difficulty;this.tick=0;this.events=[];this.projectiles=[];this.effects=[];this.winner=null;this.finished=false;this.nuke=false;this.tilt=0;this.deaths=[];this.door={angle:0,hold:0,forced:0};this.glass=Array(8).fill(0);this.bumpers=[{x:0,y:fixed(-4)},{x:0,y:fixed(4)}];
  this.elevators=[[0,0],[5,5],[-5,5],[-5,-5],[5,-5]].map(([x,y])=>({x:fixed(x),y:fixed(y),height:0,target:0,hold:0}));
  const ids=[character,...CHARACTER_IDS.filter(id=>id!==character)],spawn=[[-3,-3],[3,3],[3,-3],[-3,3]];
  this.players=ids.map((id,slot)=>({slot,id,spec:CHARACTERS.find(c=>c.id===id),x:fixed(spawn[slot][0]),y:fixed(spawn[slot][1]),z:0,vx:0,vy:0,vz:0,alive:true,falling:false,radius:Math.round((0xe666-0x170a)/2),aim:slot%2?Math.PI:0,chargeHeld:false,cool:[0,0,0,0],defTime:0,offTime:0,prev:blank(),input:blank(),phase:0,frame:0,ai:{state:'seek',until:0,target:-1},captured:null,second:-1}));
  for(const p of this.players)p.z=this.floor(p.x,p.y)??0;
 }
 rand(){this.seed=(Math.imul(this.seed,214013)+2531011)>>>0;return (this.seed>>>16)&32767;}
 event(sound){this.events.push({type:'sound',name:sound});}
 floor(x,y){
  if(Math.abs(x)>8*Q||Math.abs(y)>8*Q)return null;
  if(this.arena===1)return Math.max(0,Math.abs(x)-4*Q);
  if(this.arena===5){for(const e of this.elevators)if(Math.abs(x-e.x)<Q&&Math.abs(y-e.y)<Q)return e.height;return 0;}
  if(Math.abs(x)<2*Q&&Math.abs(y)<2*Q&&this.door.angle>0.48)return null;
  return Math.round(x*this.tilt);
 }
 aimAt(p,input){if(input.x||input.y)p.aim=Math.atan2(input.y,input.x);else if(!p.chargeHeld){const target=this.nearest(p);if(target)p.aim=Math.atan2(target.y-p.y,target.x-p.x);}}
 nearest(p){return this.players.filter(t=>t!==p&&t.alive&&!t.falling).sort((a,b)=>hypot(a.x-p.x,a.y-p.y)-hypot(b.x-p.x,b.y-p.y))[0];}
 aiInput(p){
  const i=blank(),a=p.ai,others=this.players.filter(t=>t!==p&&t.alive&&!t.falling);if(!others.length)return i;
  const current=others.find(t=>t.slot===a.target);
  if(this.tick>=a.until||!current){a.target=this.nearest(p)?.slot??others[0].slot;a.until=this.tick+45+(this.rand()&31);a.state='seek';}
  const target=this.players[a.target];let dx=target.x-p.x,dy=target.y-p.y,d=hypot(dx,dy);
  const edge=Math.max(Math.abs(p.x),Math.abs(p.y));
  if(edge>fixed(6.4)||p.falling){a.state='avoid';dx=-p.x-p.vx*16;dy=-p.y-p.vy*16;}
  else if(this.arena===8&&this.door.angle>.25&&Math.abs(p.x)<fixed(2.8)&&Math.abs(p.y)<fixed(2.8)){a.state='avoid';dx=(p.x>=0?1:-1)*4*Q;dy=p.y;}
  else if(a.state==='avoid'){a.state='seek';}
  const braking=a.state==='avoid'?18:7;i.x=Math.abs(dx-p.vx*braking)>Q/6?Math.sign(dx-p.vx*braking):0;i.y=Math.abs(dy-p.vy*braking)>Q/6?Math.sign(dy-p.vy*braking):0;
  const chance=this.difficulty==='easy'?120:this.difficulty==='hard'?35:65;
  if(a.state==='charge'){i.charge=this.tick<a.release;if(!i.charge){a.state='seek';a.until=this.tick+30;}}
  else if(a.state==='seek'&&p.cool[0]===0&&d>2*Q&&d<6*Q&&this.rand()%chance===0){a.state='charge';a.release=this.tick+12+(this.rand()%18);i.charge=true;}
  if(a.state==='avoid')i.charge=false;
  i.offense=(d<6*Q&&a.state!=='avoid'&&this.rand()%(this.difficulty==='easy'?14:5)===0)||p.offTime>0;
  i.defense=d<2*Q&&this.rand()%12===0;
  i.jump=(d<1.5*Q||a.state==='avoid')&&this.rand()%50===0;
  return i;
 }
 step(human=blank()){
  if(this.finished)return;this.tick++;this.events=[];
  this.effects=this.effects.filter(e=>--e.life>0);
  for(const p of this.players){p.input=p.slot===0?{...blank(),...human}:p.alive?this.aiInput(p):blank();if(!p.alive)this.secondChance(p);}
  this.updateArena();
  for(const p of this.players)if(p.alive)this.updatePlayer(p);
  for(let a=0;a<4;a++)for(let b=a+1;b<4;b++)this.collide(this.players[a],this.players[b]);
  this.updateProjectiles();
  if(this.tick===3900){this.nuke=true;this.effects.push({type:'nuke',x:0,y:0,life:80});this.event('BOOM');for(const p of this.players)if(p.alive){const [nx,ny]=norm(p.x,p.y);p.vx+=mul(nx,fixed(.6));p.vy+=mul(ny,fixed(.6));p.vz=fixed(.4);p.lastImpact={tick:this.tick,kind:'nuke'};}this.door.forced=220;}
  // Resolve solid-wall constraints after all contact/projectile responses.
  for(const p of this.players)if(p.alive&&!p.falling&&!p.captured){this.boundary(p,false);this.limitSpeed(p);}
  const alive=this.players.filter(p=>p.alive);if(alive.length<=1){this.finished=true;this.winner=alive.length?alive[0].slot:-1;this.events.push({type:'roundEnd',winner:this.winner});}
 }
 updateArena(){
  if(this.arena===5){for(const e of this.elevators){const occupied=this.players.some(p=>p.alive&&!p.falling&&Math.abs(p.x-e.x)<Q&&Math.abs(p.y-e.y)<Q&&p.z<e.height+Q/3);
   if(this.tick>180&&occupied&&e.hold<=0&&e.target===0){e.target=0x24000;e.hold=100;this.event('ELEVUP');}
   if(e.height===e.target&&e.hold>0&&--e.hold===0){e.target=0;this.event('ELEVDOWN');}
   e.height+=clamp(e.target-e.height,-0x2000,0x4000);
  }}
  if(this.arena===8){const d=this.door,occupied=this.players.some(p=>p.alive&&!p.falling&&Math.abs(p.x)<2*Q&&Math.abs(p.y)<2*Q&&p.z<Q/3);
   if(d.forced>0){d.forced--;d.angle=Math.min(1,d.angle+.06);d.hold=120;}
   else if(this.tick>180&&occupied){d.angle=Math.min(1,d.angle+.018);d.hold=120;}
   else if(d.hold>0)d.hold--;else d.angle=Math.max(0,d.angle-.035);
  }
 }
 secondChance(p){
  if(p.second<0)return;const i=p.input;
  if(this.arena===1){const b=this.bumpers[p.second];if(b){b.x=clamp(b.x+i.x*fixed(.035),-3*Q,3*Q);b.y=clamp(b.y+i.y*fixed(.035),p.second?Q:-7*Q,p.second?7*Q:-Q);}}
  if(this.arena===5){for(let n=1;n<5;n++){if(((n<3&&i.charge&&!p.prev.charge)||(n>=3&&i.offense&&!p.prev.offense))){const e=this.elevators[n];e.target=e.target?0:0x24000;e.hold=120;this.event(e.target?'ELEVUP':'ELEVDOWN');}}}
  if(this.arena===8){if(p.second===0)this.tilt=clamp(this.tilt+i.x*.004,-.15,.15);else if(i.charge&&!p.prev.charge){this.door.forced=120;this.event('DOOR');}}
  p.prev={...i};
 }
 updatePlayer(p){
  const i=p.input,s=stat(p);for(let j=0;j<4;j++)p.cool[j]=Math.max(0,p.cool[j]-1);p.defTime=Math.max(0,p.defTime-1);p.offTime=Math.max(0,p.offTime-1);
  if(p.captured){const owner=this.players[p.captured.owner];p.captured.time--;p.vx=p.vy=0;p.z+=clamp(fixed(2.2)-p.z,-fixed(.08),fixed(.08));
   if(owner.alive){p.x+=owner.input.x*fixed(.065);p.y+=owner.input.y*fixed(.065);}
   if(p.captured.time<=0||!owner.alive){p.captured=null;p.vz=0;}p.prev={...i};return;}
  if(p.falling){p.vz+=GRAVITY;p.z+=p.vz;p.x+=p.vx;p.y+=p.vy;if(p.z<-7*Q)this.eliminate(p);p.prev={...i};return;}
  const ground=this.floor(p.x,p.y);let grounded=ground!==null&&p.z<=ground+0x3333;
  if(i.charge&&!p.prev.charge&&p.cool[0]===0){this.aimAt(p,i);p.chargeHeld=true;}
  if(p.chargeHeld)this.aimAt(p,i);
  if(!i.charge&&p.chargeHeld){p.chargeHeld=false;p.vx=Math.round(Math.cos(p.aim)*s[5]);p.vy=Math.round(Math.sin(p.aim)*s[5]);p.cool[0]=s[6];this.event('CHARGE');}
  if(i.jump&&!p.prev.jump&&p.cool[1]===0&&grounded){p.vz+=s[9];p.cool[1]=s[10];grounded=false;this.event('JUMP');}
  if(i.offense&&!p.prev.offense&&p.cool[2]===0){this.aimAt(p,i);this.offense(p);p.cool[2]=s[14];}
  if(i.defense&&!p.prev.defense&&p.cool[3]===0){p.cool[3]=s[18];p.defTime=s[18]-s[19];if(p.id===2){p.vx=Math.round(p.vx*.75);p.vy=Math.round(p.vy*.75);}this.event({0:'FLATTEN',2:'BIG',5:'SHIELD',8:'BRAKES'}[p.id]);}
  if(p.id===2){const diameter=p.radius*2,target=p.defTime>0?0x15999:0xe666;p.radius=Math.round((diameter+clamp(target-diameter,-0x5a1,0x5a1))/2);}
  if(p.id===2&&p.offTime>0&&i.offense){this.aimAt(p,i);this.scream(p);}
  const flatten=p.id===0&&p.defTime>0;
  if(flatten){p.vx=p.vy=0;}
  else{
   let speed=hypot(p.vx,p.vy),newSpeed=Math.max(0,speed-s[4]);if(speed){p.vx=Math.floor(p.vx*newSpeed/speed);p.vy=Math.floor(p.vy*newSpeed/speed);}
   if(!p.chargeHeld){if(Math.abs(p.vx)<s[3])p.vx+=i.x*s[2];if(Math.abs(p.vy)<s[3])p.vy+=i.y*s[2];}
   if(p.id===8&&p.defTime>0&&(p.cool[3]&1)===0){p.vx-=Math.trunc(p.vx/2);p.vy-=Math.trunc(p.vy/2);}
   if(this.arena===1&&grounded&&Math.abs(p.x)>4*Q)p.vx-=Math.sign(p.x)*850;
   if(this.arena===8&&grounded)p.vx-=Math.round(this.tilt*1800);
  }
  this.limitSpeed(p);p.x+=p.vx;p.y+=p.vy;if(!grounded)p.vz+=GRAVITY;p.z+=p.vz;
  this.boundary(p);
  const floor=this.floor(p.x,p.y);
  if(floor===null){if(p.z<-1.5*Q){p.falling=true;this.event('FALLING');}}
  else if(p.z<floor){if(floor-p.z<fixed(.8)){p.z=floor;p.vz=0;}else {p.x-=p.vx*2;p.y-=p.vy*2;p.vx=-Math.round(p.vx*.8);p.vy=-Math.round(p.vy*.8);}}
  if(this.arena===1)for(const b of this.bumpers){if(Math.abs(p.z-(this.floor(b.x,b.y)??0))>Q)continue;const dx=p.x-b.x,dy=p.y-b.y,d=hypot(dx,dy);if(d<p.radius+Q){const [nx,ny]=norm(dx,dy);p.x=b.x+mul(nx,p.radius+fixed(1.01));p.y=b.y+mul(ny,p.radius+fixed(1.01));p.vx=mul(nx,fixed(.36));p.vy=mul(ny,fixed(.36));this.event('BUMPER1');p.lastImpact={tick:this.tick,kind:'bumper'};this.effects.push({type:'hit',x:b.x,y:b.y,life:8});}}
  const speed=hypot(p.vx,p.vy);if(speed>MAX_SPEED){p.vx=Math.round(p.vx*MAX_SPEED/speed);p.vy=Math.round(p.vy*MAX_SPEED/speed);}
  this.animate(p,speed);p.prev={...i};
 }
 limitSpeed(p){const speed=hypot(p.vx,p.vy);if(speed>MAX_SPEED){p.vx=Math.round(p.vx*MAX_SPEED/speed);p.vy=Math.round(p.vy*MAX_SPEED/speed);}}
 boundary(p,damageGlass=true){
  const r=p.radius,limit=8*Q-r;
  if(this.nuke&&this.tick>3900)return;
  const hitX=()=>{p.x=clamp(p.x,-limit,limit);if((p.x>=limit&&p.vx>0)||(p.x<=-limit&&p.vx<0))p.vx=-Math.round(p.vx*.8);};
  const hitY=()=>{p.y=clamp(p.y,-limit,limit);if((p.y>=limit&&p.vy>0)||(p.y<=-limit&&p.vy<0))p.vy=-Math.round(p.vy*.8);};
  if(this.arena===1){
   if(p.y< -limit)hitY();
   if(p.y>limit){const idx=Math.floor(p.x/Q)+4;
    if(idx>=0&&idx<8){if(this.glass[idx]<=0x13334&&p.z<this.floor(p.x,limit)+Q){const dmg=p.id===2&&p.defTime?Math.min(hypot(p.vx,p.vy)*2+0x147a,0x8000):Math.min(hypot(p.vx,p.vy)+0x28f,0x8000);if(damageGlass&&p.vy>0){this.glass[idx]+=dmg;this.event('GLASS');}hitY();}}
    else if(Math.abs(p.x)<8*Q)hitY();
   }
  }else if(this.arena===5){
   if(Math.abs(p.x)>limit&&Math.abs(p.y)<3*Q)hitX();
   if(Math.abs(p.y)>limit&&Math.abs(p.x)<3*Q)hitY();
   // Reconstructed open corner edges, initially protected during grace period.
   if(this.tick<=180){if(Math.abs(p.x)>limit)hitX();if(Math.abs(p.y)>limit)hitY();}
  }else{if(Math.abs(p.x)>limit)hitX();if(Math.abs(p.y)>limit)hitY();}
 }
 animate(p,speed){const sector=(Math.floor((Math.atan2(p.vy,p.vx)*128/Math.PI+256+15)/32))&7,base=tables.directionFrames[sector*2],sign=tables.directionFrames[sector*2+1];p.phase=(p.phase+tables.phaseRates[Math.min(15,speed>>11)]*sign+12*Q)%(12*Q);p.frame=base+Math.floor(p.phase/Q);}
 collide(a,b){
  if(!a.alive||!b.alive||a.falling||b.falling||a.captured||b.captured||Math.abs(a.z-b.z)>Math.max(a.radius,b.radius)*2)return;
  if((a.id===0&&a.defTime)||(b.id===0&&b.defTime))return;
  const dx=b.x-a.x,dy=b.y-a.y,d=hypot(dx,dy),sum=a.radius+b.radius;if(d>=sum)return;
  const [nx,ny]=norm(dx,dy),overlap=sum-d+131;
  a.x-=mul(nx,Math.ceil(overlap/2));a.y-=mul(ny,Math.ceil(overlap/2));b.x+=mul(nx,Math.ceil(overlap/2));b.y+=mul(ny,Math.ceil(overlap/2));
  const relative=mul(a.vx-b.vx,nx)+mul(a.vy-b.vy,ny);
  if(relative>0){let massA=a.id===2&&a.defTime?2:1,massB=b.id===2&&b.defTime?2:1;
   if(a.id===5&&a.defTime)massA=5;if(b.id===5&&b.defTime)massB=5;
   const ja=Math.round(relative*2*massB/(massA+massB)),jb=Math.round(relative*2*massA/(massA+massB));a.vx-=mul(nx,ja);a.vy-=mul(ny,ja);b.vx+=mul(nx,jb);b.vy+=mul(ny,jb);
   if(relative>2000){this.event('CLACK');this.effects.push({type:'hit',x:Math.round((a.x+b.x)/2),y:Math.round((a.y+b.y)/2),life:8});}a.lastImpact={tick:this.tick,kind:'marble',source:b.slot};b.lastImpact={tick:this.tick,kind:'marble',source:a.slot};this.events.push({type:'collision',a:a.slot,b:b.slot,relative});
  }
 }
 offense(p){
  if(p.id===2){p.offTime=40;this.event('SCREAM');return;}
  const kind={0:'spit',5:'bubble',8:'milk'}[p.id],speed={spit:0x6147,bubble:0x4a3d,milk:0x570a}[kind];
  this.projectiles.push({kind,force:stat(p)[13],owner:p.slot,x:p.x,y:p.y,z:p.z+(kind==='milk'?0x4ccc:Q/3),dx:Math.round(Math.cos(p.aim)*Q),dy:Math.round(Math.sin(p.aim)*Q),speed,life:kind==='bubble'?60:75});this.event({0:'SPIT',5:'BUBBLE',8:'MOO'}[p.id]);
 }
 scream(p){
  if(this.tick%4===0)this.effects.push({type:'scream',x:p.x,y:p.y,angle:p.aim,life:16});
  const targets=this.players.filter(t=>t!==p&&t.alive&&!t.falling&&!(t.id===5&&t.defTime));
  let best=null,dist=Infinity;for(const t of targets){const dx=t.x-p.x,dy=t.y-p.y,d=hypot(dx,dy),angle=Math.atan2(dy,dx)-p.aim;if(Math.cos(angle)>.88&&d<dist){best=t;dist=d;}}
  if(best&&dist<17*Q){const force=tables.screamForces[clamp((dist-Q)>>17,0,8)];best.vx+=Math.round(Math.cos(p.aim)*force);best.vy+=Math.round(Math.sin(p.aim)*force);best.lastImpact={tick:this.tick,kind:'scream',source:p.slot};}
 }
 updateProjectiles(){
  for(const shot of this.projectiles){shot.life--;shot.x+=mul(shot.dx,shot.speed);shot.y+=mul(shot.dy,shot.speed);const floor=this.floor(shot.x,shot.y);if(floor!==null)shot.z=floor+Q/3;if(Math.abs(shot.x)>8*Q||Math.abs(shot.y)>8*Q)shot.life=0;
   for(const p of this.players){if(!p.alive||p.slot===shot.owner||p.falling||p.captured||Math.abs(p.z-shot.z)>Q||hypot(p.x-shot.x,p.y-shot.y)>p.radius+Q/4)continue;
    if(p.id===0&&p.defTime){continue;}
    if(p.id===5&&p.defTime){shot.dx=-shot.dx;shot.dy=-shot.dy;shot.owner=p.slot;this.event('SHIELD');break;}
    if(shot.kind==='bubble'){p.captured={owner:shot.owner,time:95};this.event('BUBBLE');}
    else {p.vx+=mul(shot.dx,shot.force);p.vy+=mul(shot.dy,shot.force);this.event('CLACK');}
    p.lastImpact={tick:this.tick,kind:shot.kind,source:shot.owner};shot.life=0;this.effects.push({type:'hit',x:p.x,y:p.y,life:12});break;
   }
  }this.projectiles=this.projectiles.filter(s=>s.life>0);
 }
 eliminate(p){const before=this.players.filter(t=>t.alive).length;p.alive=false;p.falling=false;p.second=before>=3?this.deaths.length:-1;this.deaths.push(p.slot);this.events.push({type:'eliminated',slot:p.slot});}
 snapshot(){return {tick:this.tick,arena:this.arena,seed:this.seed,winner:this.winner,players:this.players.map(p=>({id:p.id,x:p.x,y:p.y,z:p.z,vx:p.vx,vy:p.vy,vz:p.vz,alive:p.alive,lastImpact:p.lastImpact?{...p.lastImpact}:null,cool:[...p.cool],ai:p.ai.state})),door:{...this.door},glass:[...this.glass]};}
}
