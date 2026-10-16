import {nativeMeshProjection} from './camera.mjs';
// Original43aa90. The second top vertex is not clamped on an oscillation turn.
export function nativeGlassVisualStart(){return{amplitude:0,wobbleStep:0,offsets:[0,0],brightness:50};}
export function nativeGlassVisualStep(previous){
 const state={...previous,offsets:previous.offsets.slice()};if(!state.amplitude)return state;
 state.brightness=(state.amplitude>>11)+50;state.offsets=state.offsets.map(v=>v+state.wobbleStep);
 if(state.amplitude<Math.abs(state.offsets[0])){
  state.wobbleStep=-state.wobbleStep;state.amplitude-=Math.trunc(state.amplitude/8);state.offsets[0]=Math.max(-state.amplitude,Math.min(state.amplitude,state.offsets[0]));
  if(state.amplitude<0xf5c){state.amplitude=0;state.offsets=[0,0];}
 }
 return state;
}
export function nativeGlassVertices(normal,visual){const axis=normal===0x400000||normal===0xc00000?1:0,vertices=[[0,0,65536,65536],[axis?65536:0,axis?0:65536,65536,65536],[axis?65536:0,axis?0:65536,0,65536],[0,0,0,65536]];for(let i=0;i<2;i++)vertices[i][axis]=visual.offsets[i];return vertices;}
export function nativeGlassQuad(glass,cameraMatrix){return nativeMeshProjection(nativeGlassVertices(glass.normal,glass.visual),[glass.x,glass.y,0],[0,0,0],cameraMatrix).map(p=>[p[0]>>16,p[1]>>16]);}
