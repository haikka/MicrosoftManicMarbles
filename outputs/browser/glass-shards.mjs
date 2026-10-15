export const GLASS_SHARD_MESHES=[[[16384,0,13107,65536],[-13107,0,-13107,65536],[-16384,0,13107,65536],[16384,0,13107,65536]],[[-13107,0,16384,65536],[13107,0,8192,65536],[-13107,0,-16384,65536],[-13107,0,16384,65536]]];
//0x43b320: three sequential CRT draws encode spin, including the native
// third mask (always zero with the15-bit CRT output). No extra random draws.
export function nativeGlassShardBirth(parent,normal,frameRandom,random){
 const tangent=(frameRandom&0xfff)-0x7ff,normalSpeed=(frameRandom&0x3ffc0)>>6,odd=frameRandom&1;let velocity,xOffset=0,yOffset=0;
 if(normal===0x400000||normal===0xc00000){velocity=[tangent,normal===0x400000?normalSpeed:-normalSpeed];xOffset=0x4ccc;}
 else{velocity=[normal===0?-normalSpeed:normalSpeed,tangent];yOffset=0x3333;}
 const spin=(random[0]&0x7f)|(random[1]&0x7f00)|(random[2]&0x7f0000);
 return {position:[parent[0]+xOffset*(odd?1:2),parent[1]+yOffset*(odd?1:2),parent[2]+(odd?0xc000:0xcccc)],velocity:[...velocity,((frameRandom&0xfffc00)>>10)+0x1999],rotation:[0,0,0],spin,removePending:false,mesh:odd};
}
export function nativeGlassShardStep(shard){
 const velocity=shard.velocity.slice();velocity[2]-=2424;
 return {...shard,velocity,position:shard.position.map((v,i)=>(v+velocity[i])|0),rotation:[(shard.rotation[0]+(shard.spin&0xff)*0x4000)|0,(shard.rotation[1]+(shard.spin&0xff00)*0x20)|0,(shard.rotation[2]+((shard.spin&0xff0000)>>>3))|0],removePending:shard.position[2]+velocity[2]<-0x2ffff};
}
