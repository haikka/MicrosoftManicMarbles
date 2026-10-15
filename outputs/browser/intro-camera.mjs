import {nativeCameraMatrix,NORMAL_CAMERA} from './camera.mjs';
// Preserve ordered comparisons: an overshoot can briefly make limit negative.
const introClamp=(v,limit)=>{if(v<=-limit)v=-limit;if(limit<=v)v=limit;return v;};
const introNextHuman=(slot,mask)=>{while(slot<4&&!(mask&(1<<slot)))slot++;return slot;};
//0x42eec0: introduce human devices1..6 on the first round only.
export function nativeIntroStart(humans=1,roundCount=0){
 const current=introNextHuman(0,humans),eye=[0,0x140000,0x130000],target=[0,65536,0],up=NORMAL_CAMERA.up.slice();
 return {stage:current===4||roundCount>0?'play':'tour',mode:1,current,next:0,humans,camera:{eye,target,up,matrix:nativeCameraMatrix(eye,target,up),dirty:true},voices:[]};
}
//0x42e7e0 tour, followed by0x42e690 settling. Controls unlock on the
// transition to settling, while the camera is still returning to the arena.
export function nativeIntroCamera(state,players){
 const s={...state,camera:{...state.camera,eye:state.camera.eye.slice(),target:state.camera.target.slice(),up:state.camera.up.slice()},voices:[]},c=s.camera;
 if(s.stage==='play')return s;
 if(s.stage==='settle'){
  const delta=[-c.eye[0],0x140000-c.eye[1],0x130000-c.eye[2],-c.target[0],-c.target[1]];
  if(delta.every(v=>v===0)){s.stage='play';return s;}
  s.mode-=0xa3;const speed=Math.max(0xa3d,s.mode);
  c.eye=c.eye.map((v,i)=>v+introClamp(delta[i],speed));c.target=[c.eye[0],0,0];
 }else if(s.mode===1){
  const z=c.eye[2],speed=Math.min(0x4a3d,Math.trunc((z<=0x68000?z-0x60000:0x130000-z)*65536/0x190000))+0x28f;
  if(z===0x130000)s.voices.push({action:'start',species:players[s.current].id});
  const p=players[s.current],dx=introClamp(p.x-c.target[0],speed),dy=introClamp(p.y-c.target[1],speed);
  c.target[0]+=dx;c.target[1]+=dy;c.eye[0]=c.target[0];c.eye[1]+=dy-0x51eb;c.eye[2]-=0x5c28;
  if(c.eye[2]<=0x60000){s.mode=-1;s.next=introNextHuman(s.current+1,s.humans);}
 }else{
  let dx,dy;
  if(s.next<4){const z=c.eye[2],speed=Math.min(0x4a3d,Math.trunc((z<=0x68000?z-0x60000:0x130000-z)*65536/0x190000))+0x51e;dx=introClamp(players[s.next].x-players[s.current].x,speed);dy=introClamp(players[s.next].y-players[s.current].y,speed);}
  else{dx=introClamp(-c.target[0],0x3333);dy=introClamp(-c.target[1],0x3333);}
  c.target[0]+=dx;c.target[1]+=dy;c.eye[0]=c.target[0];c.eye[1]+=dy+0xa3d6;c.eye[2]+=0xb850;
  if(c.eye[2]>=0x130000){s.voices.push({action:'stop',species:null});s.mode=1;s.current=introNextHuman(s.current+1,s.humans);if(s.current===4){s.mode=0x1999;s.stage='settle';}}
 }
 c.matrix=nativeCameraMatrix(c.eye,c.target,c.up);c.dirty=true;return s;
}
