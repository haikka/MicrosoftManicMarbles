import {nativeSin,nativeMul} from './fixed-math.mjs';
// Original43a360 idle,43a1c0 radial pulse and43a100 height pulse.
export function nativeBumperVisualStart(){return{stage:'idle',counter:0,flags:0,width:0xc000,height:0x13333};}
export function nativeBumperVisualStep(previous,tick){
 const state={...previous};
 if(state.stage==='idle'){if(state.flags&1){state.stage='width';state.counter=0;}else if(state.flags&2){state.stage='height';state.counter=0;}return state;}
 state.counter++;const active=state.counter<9;
 if(state.stage==='width')state.width=active?nativeMul(nativeSin(tick<<21),0x35c2)+0xb334:0xb334;
 else state.height=active?Math.trunc(nativeSin(tick<<21)/2)+0x13333:0x13333;
 if(!active){state.stage='idle';state.flags&=~3;}return state;
}
export function nativeBumperVertices(visual=nativeBumperVisualStart()){
 const ring=[[-1,-2],[1,-2],[2,-1],[2,1],[1,2],[-1,2],[-2,1],[-2,-1]];
 return [...ring.map(([x,y])=>[Math.sign(x)*(Math.abs(x)===1?visual.width>>1:visual.width),Math.sign(y)*(Math.abs(y)===1?visual.width>>1:visual.width),visual.height,65536]),...ring.map(([x,y])=>[x*32768,y*32768,0,65536])];
}
