import {nativeMul} from './fixed-math.mjs';
// Original407010/407ef0/408e10 fixed-point quad edge walker. Native geometry is
// bottom-up; visited destination offsets use top-origin browser buffers.
export function nativeQuadPixels({quad,uv,strideLog2,offset=0},visit){
 if(quad.every(p=>p[1]<0)||quad.every(p=>p[1]>=240)||quad.every(p=>p[0]<0)||quad.every(p=>p[0]>=320)||quad.some(p=>p[0]<-1024||p[0]>1344||p[1]<-1024||p[1]>1224))return;
 let top=0;for(let i=1;i<4;i++)if(quad[i][1]<quad[top][1])top=i;
 let remaining=3,leftStart=top,rightStart=top,leftEnd=(top+3)&3,rightEnd=(top+1)&3;
 if(quad[leftEnd][1]===quad[top][1]){remaining--;leftStart=leftEnd;leftEnd=(leftEnd+3)&3;}
 if(quad[rightEnd][1]===quad[top][1]){remaining--;rightStart=rightEnd;rightEnd=(rightEnd+1)&3;}
 const edge=(start,end)=>{const count=Math.abs(quad[end][1]-quad[start][1]),dx=quad[end][0]-quad[start][0],reciprocal=count?Math.trunc(65536/count):0;return{end,count,x:quad[start][0]<<16,dx:count?Math.trunc(dx*65536/count)|0:0,u:uv[start][0]|0,v:uv[start][1]|0,du:nativeMul((uv[end][0]-uv[start][0])|0,reciprocal),dv:nativeMul((uv[end][1]-uv[start][1])|0,reciprocal)};};
 let left=edge(leftStart,leftEnd),right=edge(rightStart,rightEnd),y=quad[leftStart][1];
 const advance=(e,n=1)=>{e.x=(e.x+Math.imul(e.dx,n))|0;e.u=(e.u+Math.imul(e.du,n))|0;e.v=(e.v+Math.imul(e.dv,n))|0;};
 for(let segment=0;segment<8;segment++){
  let count=Math.min(left.count,right.count);
  if(y<0){const skip=Math.min(-y,count);advance(left,skip);advance(right,skip);y+=skip;count-=skip;}
  for(let row=0;row<count;row++,y++){
   if(y>=240)return;
   let a=left,b=right;if((b.x>>16)<(a.x>>16)){a=right;b=left;}
   let start=a.x>>16,end=b.x>>16;
   if(b.x>=0&&start<320){
    const reciprocal=end===start?0:Math.fround(1/(end-start)),du=Math.trunc(((b.u-a.u)|0)*reciprocal)|0,dv=Math.trunc(((b.v-a.v)|0)*reciprocal)|0;
    let u=a.u,v=a.v;if(a.x<0){u=(u-Math.imul(du,start))|0;v=(v-Math.imul(dv,start))|0;start=0;}end=Math.min(319,end);
    for(let x=start;x<=end;x++,u=(u+du)|0,v=(v+dv)|0)visit((239-y)*320+x,offset+((v>>>16)<<strideLog2)+(u>>>16));
   }
   advance(left);advance(right);
  }
  remaining--;const diff=left.count-right.count;
  if(remaining<1||diff===0&&remaining===1)return;
  if(diff<=0){right.count-=left.count;left=edge(left.end,(left.end+3)&3);}
  else{left.count=diff;right=edge(right.end,(right.end+1)&3);}
 }
}
export function nativeIndexedQuad(buffer,source,geometry,{mode='transparent',brightness=48,table}={}){
 nativeQuadPixels(geometry,(destination,index)=>{const value=source[index]??0;if(mode==='opaque')buffer[destination]=value;else if(value)buffer[destination]=mode==='mask'?table[brightness*256+buffer[destination]]:value;});return buffer;
}
