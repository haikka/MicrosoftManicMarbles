/* Original0x419830 enlarge branch. Diameter stays an integer; radius may be .5. */
export function nativeEnlarge(diameter,counter,reset,window,active){
 if(!active)return {diameter,active,meshDiameter:diameter};
 const threshold=reset-window;
 if(counter>threshold)diameter=Math.min(0x15999,diameter+0x5a1);
 else if(counter<threshold){diameter=Math.max(0xe666,diameter-0x5a1);if(diameter===0xe666)active=false;}
 return {diameter,active,meshDiameter:diameter};
}
