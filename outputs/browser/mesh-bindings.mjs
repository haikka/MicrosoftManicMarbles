// Original419f20 grid,41a0a0 indexed,41a2a0 direct and419e90 billboard bindings.
// Retain the old rectangle on a rejected indexed/direct quad, as the code does.
export function nativeMeshBinding(projected,indices,{kind,flags=0,quad=[[0,0],[0,0],[0,0],[0,0]]}){
 const points=indices.map(i=>projected[i]);
 if(kind==='billboard'){const width=(points[1][0]-points[0][0])|0,half=Math.trunc(width/2),left=(points[0][0]-half)>>16,right=(points[0][0]+half)>>16,top=(points[0][1]+width)>>16,bottom=points[0][1]>>16;return{flags:flags>>>0,quad:[[left,top],[right,top],[right,bottom],[left,bottom]]};}
 if(kind!=='gridQuad'){
  if(points.every(p=>p[0]<0)||points.every(p=>p[0]>0x1400000)||points.every(p=>p[1]<0)||points.every(p=>p[1]>0xf00000)||points.some(p=>p[2]<=65535))return{flags:(flags|0x80000000)>>>0,quad:quad.map(p=>p.slice())};
  flags&=0x7fffffff;
 }
 return{flags:flags>>>0,quad:points.map(p=>[p[0]>>16,p[1]>>16])};
}
