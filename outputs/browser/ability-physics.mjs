/* Original0x419830 enlarge branch. Diameter stays an integer; radius may be .5. */
export function nativeEnlarge(diameter,counter,reset,window,active){
 if(!active)return {diameter,active,meshDiameter:diameter};
 const threshold=reset-window;
 if(counter>threshold)diameter=Math.min(0x15999,diameter+0x5a1);
 else if(counter<threshold){diameter=Math.max(0xe666,diameter-0x5a1);if(diameter===0xe666)active=false;}
 return {diameter,active,meshDiameter:diameter};
}

// Original sprite callback0x4181e0; the collision diameter is NOT the mesh width.
export function nativeFlattenAnimation(state){
 let {phase,closing,active,direction,speed,diameter}=state,meshDiameter=0x11999,solid=closing,hiddenAuxiliary=true;
 direction=[...direction];
 if(!closing){if(phase<0x310000||phase>0x350000)phase=0x310000;else if(phase+0x8000<0x350001)phase+=0x8000;}
 else{phase-=0x8000;if(phase<0x310000){phase=0;closing=false;active=false;direction=[0,0,65536];speed=0x1999;meshDiameter=0xe666;hiddenAuxiliary=false;}}
 return {phase,solid,active,closing,direction,speed,meshDiameter,diameter,hiddenAuxiliary};
}

//0x4322d0 creator metadata+0xd8,0x4353b0+0xc4,0x433500+0xdc.
export const nativeProjectileFrame=(kind,age)=>kind==='spit'?54+age%3:kind==='milk'?49+age%3:55;
