import {ROSTER_BITMAPS,PLAYFIELD_BITMAP_PALETTES} from './roster-palette-data.mjs';
// Original 0x41e990: palette entries seed a shared RGB555 cache before pixel remapping.
export function nativeBitmapPalette(source,target,cache){
 const mapped=new Uint8Array(256);
 for(let i=0;i<256;i++){
  const [r,g,b]=source[i];let key=((r>>3)<<10)|((g>>3)<<5)|(b>>3);
  if(!key&&(r||g||b))key=1;
  if(key&&!cache[key]){let best=Infinity,index=0;for(let j=0;j<256;j++){const p=target[j],distance=(r-p[0])**2+(g-p[1])**2+(b-p[2])**2;if(distance<best){best=distance;index=j;}}cache[key]=index||1;}
  mapped[i]=cache[key];
 }
 return mapped;
}
export function nativeRosterAtlases(arena,roster,target,sources){
 const cache=new Uint8Array(32768),atlases=new Map();
 nativeBitmapPalette(PLAYFIELD_BITMAP_PALETTES[arena],target,cache);
 for(const species of roster){const data=ROSTER_BITMAPS[species];if(!data)throw new RangeError('Unsupported native roster species');
  const mapped=nativeBitmapPalette(data.sheet,target,cache),indices=sources.get(species);if(!indices||indices.length!==data.width*data.height)throw new RangeError('Missing native indexed sheet');
  const rgba=new Uint8ClampedArray(indices.length*4);
  for(let i=0;i<indices.length;i++){const index=mapped[indices[i]],color=target[index];const j=i*4;rgba[j]=color[0];rgba[j+1]=color[1];rgba[j+2]=color[2];rgba[j+3]=index?255:0;}
  atlases.set(species,rgba);nativeBitmapPalette(data.icon,target,cache);
 }
 return atlases;
}
