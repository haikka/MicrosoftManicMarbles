import {nativeSin,nativeMul} from './fixed-math.mjs';
//0x41a790, sprite flag0x100. Coordinates remain in native bottom-up space
// until a visible framebuffer offset is produced. RGB adaptation is separate.
export function nativeMaskPixels({quad,scale=[256,256],scaled=false,flags=4,uvMax=55*65536,offset=0,stride=512},visit,warpTick=null){
 let width=Math.abs(quad[1][0]-quad[0][0]),height=Math.abs(quad[2][1]-quad[1][1]);
 if(scaled){width=Math.imul(width,scale[0])>>8;height=Math.imul(height,scale[1])>>8;}
 if(width<=0||height<=0)return;
 let du=Math.trunc(uvMax/width),dv=Math.trunc(uvMax/height),left=Math.min(quad[0][0],quad[1][0]),right=Math.max(quad[0][0],quad[1][0]),bottom=Math.min(quad[1][1],quad[2][1]),top=Math.max(quad[1][1],quad[2][1]);
 if(left<0){if(right<0)return;width=right;offset+=((-left*du)|0)>>16;left=0;}
 if(right>319){if(left>319)return;width=320-left;}
 // The original omits a quad whose raw lower anchor is below row0.
 if(bottom<0)return;
 if(top>239){if(bottom>239)return;height=240-bottom;}
 const firstU=flags&2?uvMax:0,firstV=flags&4?uvMax:0;if(flags&2)du=-du;if(flags&4)dv=-dv;
 for(let y=0,v=firstV;y<height;y++,v=(v+dv)|0){
  const warpX=warpTick===null?0:nativeMul(nativeSin(((warpTick<<16)+v)<<2),(width<<16)>>3)>>16;
  for(let x=0,u=firstU;x<width;x++,u=(u+du)|0){
  const warpY=warpTick===null?0:nativeMul(nativeSin(Math.imul(warpTick+x+warpX,0x40000)),(height<<16)>>3)>>16;
  if(warpTick!==null&&(x+warpX<=0||x+warpX>=320||y+warpY<=0||y+warpY>=240))continue;
  const raw=(bottom+y+warpY)*320+left+x+warpX;if(raw<0||raw>=76800)continue;
  visit((239-Math.floor(raw/320))*320+raw%320,offset+(v>>16)*stride+(u>>16));
 }}
}
export function nativeIndexedMask(buffer,mask,geometry,brightness,table){nativeMaskPixels(geometry,(destination,source)=>{if(mask[source])buffer[destination]=table[brightness*256+buffer[destination]];});return buffer;}
// The base renderer is RGB canvas. Quantizing its destination RGB to the
// closest current arena palette entry is an explicit browser adaptation.
export function nativeRgbaMask(rgba,mask,geometry,brightness,shade,cache=new Map()){
 if(brightness===32)return rgba; // Native identity row has no RGB effect.
 nativeMaskPixels(geometry,(destination,source)=>{
  if(!mask[source])return;const d=destination*4,key=(rgba[d]<<16)|(rgba[d+1]<<8)|rgba[d+2];let index=cache.get(key);
  if(index===undefined){let distance=Infinity;index=0;for(let n=0;n<256;n++){const color=shade.palette[n],dr=color[0]-rgba[d],dg=color[1]-rgba[d+1],db=color[2]-rgba[d+2],value=dr*dr+dg*dg+db*db;if(value<distance){index=n;distance=value;if(value===0)break;}}if(cache.size>=65536)cache.clear();cache.set(key,index);}
  const color=shade.palette[shade.table[brightness*256+index]];rgba[d]=color[0];rgba[d+1]=color[1];rgba[d+2]=color[2];
 });return rgba;
}

//0x41a790 ordinary transparent indexed source copy, using the same UV sampler.
export function nativeIndexedSprite(buffer,source,geometry){nativeMaskPixels(geometry,(destination,index)=>{if(source[index])buffer[destination]=source[index];});return buffer;}
export function nativeRgbaSprite(rgba,source,geometry){nativeMaskPixels(geometry,(destination,index)=>{const s=index*4;if(source[s+3]){const d=destination*4;rgba[d]=source[s];rgba[d+1]=source[s+1];rgba[d+2]=source[s+2];}});return rgba;}

//0x41a790 flag0x80: sine-displaced source copy, shared by capture victims/bubbles.
export function nativeIndexedWarp(buffer,source,geometry,tick){nativeMaskPixels(geometry,(destination,index)=>{if(source[index])buffer[destination]=source[index];},tick);return buffer;}
export function nativeRgbaWarp(rgba,source,geometry,tick){nativeMaskPixels(geometry,(destination,index)=>{const s=index*4;if(source[s+3]){const d=destination*4;rgba[d]=source[s];rgba[d+1]=source[s+1];rgba[d+2]=source[s+2];}},tick);return rgba;}

// RGB canvas boundary adaptation. Duplicate RGB palette entries cannot be
// distinguished here; retain this indexed result across consecutive mask draws.
export function nativeRgbaIndices(rgba,palette,cache=new Map()){
 const indices=new Uint8Array(rgba.length/4);
 for(let i=0;i<indices.length;i++){
  const d=i*4,key=(rgba[d]<<16)|(rgba[d+1]<<8)|rgba[d+2];let index=cache.get(key);
  if(index===undefined){
   let best=Infinity;index=0;
   for(let j=0;j<256;j++){
    const color=palette[j],distance=(color[0]-rgba[d])**2+(color[1]-rgba[d+1])**2+(color[2]-rgba[d+2])**2;
    if(distance<best){best=distance;index=j;if(!distance)break;}
   }
   if(cache.size>=65536)cache.clear();cache.set(key,index);
  }
  indices[i]=index;
 }
 return indices;
}
