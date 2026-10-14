/* Original angle lookup layout: 0x43b610, 0x41d5c0, 0x40aef0,
   0x40b000 and 0x40b020. JS initialization replaces x87, not bit-exact. */
export const TURN=0x1000000;
const ANGLE_SCALE=2670176.857796755, SINE_STEP=0.006135923151367188;
const sine=Int32Array.from({length:1024},(_,i)=>Math.trunc(Math.sin(i*SINE_STEP)*65536));
const angles=Int32Array.from({length:4096},(_,i)=>Math.trunc(Math.atan2(i%64,i>>6)*ANGLE_SCALE));
export const nativeSin=angle=>sine[(angle&0xffc000)>>>14];
export const nativeCos=angle=>sine[((angle>>14)+256)&1023];
export const radiansToTurn=angle=>Math.round(angle*ANGLE_SCALE)&0xffffff;
export const turnToRadians=angle=>angle/ANGLE_SCALE;
export function nativeHeading(x,y){
 let ax=Math.abs(x),ay=Math.abs(y);
 if(ax<0x100)return y>0?0x400000:0xc00000;
 if(ay<0x100)return x>=0?0:0x800000;
 ax>>=6;ay>>=6;while(ax>63||ay>63){ax>>=1;ay>>=1;}
 const a=angles[ax*64+ay];
 return x>0?(y>0?a:TURN-a):(y>0?0x800000-a:0x800000+a);
}
// Signed x86 IMUL/SHRD fixed-point result, including the low 32-bit wrap.
export function nativeMul(a,b){const product=(a|0)*(b|0);return Number.isSafeInteger(product)?Math.floor(product/65536)|0:Number(BigInt.asIntN(32,(BigInt(a|0)*BigInt(b|0))>>16n));}
export function nativeNormalize(x,y,z,previous={x:0,y:0,z:0}){
 const sx=x<<6,sy=y<<6,sz=z<<6,sum=(nativeMul(sx,sx)+nativeMul(sy,sy)+nativeMul(sz,sz))|0;
 const root=sum>=0?Math.trunc(Math.sqrt(sum)):0,scaled=root<<8;
 if(!scaled)return {speed:0,dir:{...previous}};
 const reciprocal=Math.trunc(0x100000000/scaled);
 return {speed:scaled>>6,dir:{x:nativeMul(sx,reciprocal),y:nativeMul(sy,reciprocal),z:nativeMul(sz,reciprocal)}};
}
