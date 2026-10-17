// Original405b70: signed-short endpoints, integer clipping, omitted final pixel.
// Preserve its negative 45-degree diagonal quirk (vertical stride).
export function nativeLinePixels(endpoints,visit){
 const short=n=>(n<<16)>>16,div=(a,b)=>short(Math.trunc(a/b));
 let [x,y,u,v]=endpoints.map(short);if(v<y){[x,u]=[u,x];[y,v]=[v,y];}
 if(v<0||y>239)return;
 if(x===u){v=Math.min(239,v);y=Math.max(0,y);if(x<0||x>319)return;}
 else if(y===v){if(y<0||v>239||x<0&&u<0||x>319&&u>319)return;x=Math.max(0,Math.min(319,x));u=Math.max(0,Math.min(319,u));}
 else{
  if(v>239){u=short(u+div((x-u)*(v-239),v-y));v=239;}
  if(y<0){x=short(x+div((x-u)*y,v-y));y=0;}
  if(x<0&&u<0||x>319&&u>319)return;
  if(x<0){y=short(y+div((y-v)*x,u-x));x=0;}
  if(u<0){v=short(v+div((y-v)*u,u-x));u=0;}
  if(x>319){y=short(y+div((y-v)*(x-319),u-x));x=319;}
  if(u>319){v=short(v+div((y-v)*(u-319),u-x));u=319;}
 }
 const dx=u-x,ax=Math.abs(dx),ay=Math.abs(v-y),count=Math.max(ax,ay);let address=y*320+x,fraction=0;
 const majorX=ax>ay,increment=Math.trunc(Math.min(ax,ay)*65536/count)&65535;
 for(let i=0;i<count;i++){
  visit((239-Math.floor(address/320))*320+address%320);
  if(!ax)address+=320;else if(!ay)address+=dx<0?-1:1;else if(ax===ay)address+=dx<0?320:321;
  else{address+=majorX?(dx<0?-1:1):320;fraction+=increment;if(fraction&0xffff0000){address+=majorX?320:dx<0?-1:1;fraction&=65535;}}
 }
}
