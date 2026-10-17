import {mergeActorAuxiliaryTies} from './actor-auxiliaries.mjs';
import {nativeScreamPixels} from './scream-visuals.mjs';
import {nativeNukePixels} from './nuke-visuals.mjs';
import {nativeGlassShardNode,mergeGlassShardTies} from './glass-shard-render.mjs';
import {nativeTrapArenaNodes} from './trap-arena.mjs';
import {nativeBumpersArenaNodes} from './bumpers-arena.mjs';
import {GLASS_SHADE_TAIL} from './glass-shade-data.mjs';
import {nativeBumperNodes} from './bumper-geometry.mjs';
import {nativeCornersNodes} from './corners-geometry.mjs';
import {nativeQuadPixels} from './quad-raster.mjs';
import {SHADE_PALETTES,AFTERIMAGE_FRAME_OFFSETS} from './shade-data.mjs';
import {nativeRgbaMask,nativeRgbaSprite,nativeRgbaWarp,nativeRgbaIndices} from './indexed-effects.mjs';
import {nativeSpritePriority} from './afterimages.mjs';
import {Q} from './simulation.mjs';
import {nativeRosterAtlases} from './roster-palettes.mjs';
import {nativeProjectileFrame} from './ability-physics.mjs';
import {nativeProject,nativePerspectiveFactor,nativePlayerQuad,nativeSpriteDisplayRect,NORMAL_CAMERA_MATRIX} from './camera.mjs';
export class Renderer {
 constructor(canvas,images){this.canvas=canvas;this.c=canvas.getContext('2d',{alpha:false});this.images=images;this.cameraMatrix=NORMAL_CAMERA_MATRIX;this.masks=new Map();this.atlases=new Map();this.indexSources=new Map();this.paletteCaches=new Map();this.arenaSources=new Map();this.glassShadeTables=new Map();this.c.imageSmoothingEnabled=false;}
 project(x,y,z=0){const p=nativeProject([Math.round(x*Q),Math.round(y*Q),Math.round(z*Q)],this.cameraMatrix);return {x:p[0]/Q,y:239-p[1]/Q,depth:p[2],s:nativePerspectiveFactor(p[2])/nativePerspectiveFactor(NORMAL_CAMERA_MATRIX[14])};}
 poly(points,fill,stroke){const c=this.c;c.beginPath();points.forEach((p,i)=>i?c.lineTo(p.x,p.y):c.moveTo(p.x,p.y));c.closePath();if(fill){c.fillStyle=fill;c.fill();}if(stroke){c.strokeStyle=stroke;c.lineWidth=.6;c.stroke();}}
 tri(image,p,uv){const c=this.c;const [a,b,d]=p,[u,v,w]=uv,den=u.x*(v.y-w.y)+v.x*(w.y-u.y)+w.x*(u.y-v.y);if(Math.abs(den)<.0001)return;
  const solve=k=>[(a[k]*(v.y-w.y)+b[k]*(w.y-u.y)+d[k]*(u.y-v.y))/den,(a[k]*(w.x-v.x)+b[k]*(u.x-w.x)+d[k]*(v.x-u.x))/den,(a[k]*(v.x*w.y-w.x*v.y)+b[k]*(w.x*u.y-u.x*w.y)+d[k]*(u.x*v.y-v.x*u.y))/den];const x=solve('x'),y=solve('y');
  c.save();this.poly(p);c.clip();c.setTransform(x[0],y[0],x[1],y[1],x[2],y[2]);c.drawImage(image,0,0);c.restore();
 }
 quad(image,vertices,uv){if(vertices.some(v=>v.depth!==undefined&&v.depth<65536))return;this.tri(image,[vertices[0],vertices[1],vertices[2]],[uv[0],uv[1],uv[2]]);this.tri(image,[vertices[0],vertices[2],vertices[3]],[uv[0],uv[2],uv[3]]);}
 height(world,x,y){if(world.arena===1)return Math.max(0,Math.abs(x)-4);if(world.arena===8)return x*world.tilt;return 0;}
 render(w){this.cameraMatrix=w.camera?.matrix??NORMAL_CAMERA_MATRIX;const c=this.c;c.setTransform(1,0,0,1,0,0);c.imageSmoothingEnabled=false;c.fillStyle='#000';c.fillRect(0,0,320,240);
  const ending=w.winnerPresentation;if(ending?.bitmapVisible){const index=ending.animationFrame;if(index>=0)c.drawImage(this.images[`winner${w.arena}_${ending.species}`],(index%8)*112,Math.floor(index/8)*112,112,112,ending.screenPosition[0]/Q,ending.screenPosition[1]/Q-1,112,112);return;}
  const nativeCorners=w.arena===5&&(this.images.nativePlayfield5||this.arenaSources.has(5));
  const nativeBumpers=w.arena===1&&(this.images.nativePlayfield1||this.arenaSources.has(1));
  const nativeTrap=w.arena===8&&(this.images.nativePlayfield8||this.arenaSources.has(8));
  let wall;
  if(!nativeCorners&&!nativeBumpers&&!nativeTrap){
  const tex=this.images[`floor${w.arena}`];
  for(let y=-8;y<8;y+=2)for(let x=-8;x<8;x+=2){if(w.arena===8&&x>=-2&&x<2&&y>=-2&&y<2)continue;
   const coords=[[x,y],[x+2,y],[x+2,y+2],[x,y+2]],points=coords.map(([a,b])=>this.project(a,b,this.height(w,a,b))),uv=coords.map(([a,b])=>({x:(a+8)*16,y:(8-b)*16}));this.quad(tex,points,uv);
  }
  if(w.arena===8){const a=w.door.rawAngle/0x1000000*2*Math.PI;for(const sign of [-1,1]){const hinge=sign*2,inner=hinge-sign*2*Math.cos(a),z=-2*Math.sin(a);const coords=[[hinge,-2,0],[inner,-2,z],[inner,2,z],[hinge,2,0]];this.quad(tex,coords.map(([x,y,z])=>this.project(x,y,z+x*w.tilt)),[{x:(hinge+8)*16,y:160},{x:128,y:160},{x:128,y:96},{x:(hinge+8)*16,y:96}]);}}
  wall=(a,b,safe=true)=>{const za=this.height(w,...a),zb=this.height(w,...b);this.poly([this.project(...a,za),this.project(...b,zb),this.project(...b,zb+.32),this.project(...a,za+.32)],safe?'#467347':'#9b8122','#a9bd7a');};
  // Rear rails sit behind rising platforms; foreground rails follow them.
  if(!w.nuke){if(w.arena===1)for(let x=-8;x<8;x+=2)wall([x,-8],[x+2,-8]);
   if(w.arena===5)wall([-6,-8],[6,-8]);
   if(w.arena===8)wall([-8,-8],[8,-8]);}
  // Elevator dimensions and 64x64 face textures recovered from 0x40d730 / 0x44ac90.
  if(w.arena===5){for(const e of w.elevators){const x=e.x/Q,y=e.y/Q,z=e.height/Q;
   for(const pair of [[[x-1,y-1],[x-1,y+1]],[[x-1,y+1],[x+1,y+1]],[[x+1,y+1],[x+1,y-1]]]){const [a,b]=pair;this.quad(this.images.elevatorSide,[this.project(...a,0),this.project(...b,0),this.project(...b,z),this.project(...a,z)],[{x:0,y:63},{x:63,y:63},{x:63,y:0},{x:0,y:0}]);}
   const coords=[[x-1,y-1],[x+1,y-1],[x+1,y+1],[x-1,y+1]];this.quad((e.x===0&&e.y===0)?this.images.elevatorCenter:this.images.elevatorTop,coords.map(([a,b])=>this.project(a,b,z)),[{x:0,y:63},{x:63,y:63},{x:63,y:0},{x:0,y:0}]);
  }}
  if(!w.nuke){if(w.arena===1){for(let x=-8;x<-4;x+=2)wall([x,8],[x+2,8]);for(let x=4;x<8;x+=2)wall([x,8],[x+2,8]);}
   if(w.arena===5){wall([-6,8],[6,8]);wall([-8,-6],[-8,6]);wall([8,-6],[8,6]);}
   if(w.arena===8){wall([-8,-8],[-8,8]);wall([8,-8],[8,8]);}}
  }
  const arenaNodes=nativeCorners?nativeCornersNodes(w):nativeBumpers?nativeBumpersArenaNodes(w):nativeTrap?nativeTrapArenaNodes(w):[];
  const items=arenaNodes.map(node=>({priority:node.priority,arenaQuad:node}));
  if(nativeBumpers)for(const shard of w.glassShards??[])if(shard.visual){const node=nativeGlassShardNode(shard);items.push({priority:node.priority,objectId:shard.objectId,chipRank:w.glassShardDepth.order.indexOf(shard.objectId),arenaQuad:node});}
  for(const p of w.players)if(p.alive){if(!ending&&p.shadow&&!(p.shadow.flags&0x80000000))items.push({priority:p.shadow.priority,actorPair:{slot:p.slot,rank:p.chargeShadowDepth?.order.indexOf('shadow')??0},draw:()=>this.shadow(p,w)});items.push({priority:p.drawPriority??nativeSpritePriority(p.y,p.z),draw:()=>this.player(p,w)});items.push(...this.actorAuxiliaryItems(p,w));}
  if(w.arena===1&&(this.images.nativePlayfield1||this.arenaSources.has(1))){for(const b of w.bumpers)for(const node of nativeBumperNodes(b,this.cameraMatrix))items.push({priority:node.priority,arenaQuad:node});}
  else if(w.arena===1){for(const b of w.bumpers)items.push({priority:nativeSpritePriority(b.y,0),draw:()=>{
   const ring=[[-.5,-1],[.5,-1],[1,-.5],[1,.5],[.5,1],[-.5,1],[-1,.5],[-1,-.5]];
   const faces=ring.map((v,i)=>({a:v,b:ring[(i+1)%8]})).sort((a,b)=>(a.a[1]+a.b[1])-(b.a[1]+b.b[1]));
   for(const {a,b:other} of faces){const x=b.x/Q,y=b.y/Q;this.quad(this.images.bumperTexture,[this.project(x+a[0],y+a[1],0),this.project(x+other[0],y+other[1],0),this.project(x+other[0]*.75,y+other[1]*.75,1.2),this.project(x+a[0]*.75,y+a[1]*.75,1.2)],[{x:0,y:31},{x:31,y:31},{x:31,y:0},{x:0,y:0}]);}
  }});}

  for(const image of w.afterimages??[])if(image.quad&&!image.removePending)items.push({priority:image.drawPriority,objectId:image.objectId,image});
  for(const shot of w.projectiles)if(shot.kind==='bubble'?shot.visualQuad:shot.visual)items.push({priority:shot.kind==='bubble'?shot.drawPriority:shot.visual.priority??0,draw:()=>this.projectile(shot,w)});
  for(const particle of w.milkParticles??[])items.push({priority:particle.priority,objectId:particle.objectId,draw:()=>{if(!(particle.flags&0x80000000))this.primarySprite({id:particle.species,visual:{quad:particle.quad,scale:particle.scale,scaled:true,flags:particle.flags}},w,particle.frame,particle.quad);}});
  for(const effect of w.passiveEffects??[])if(effect.type==='screamWave'&&effect.visual)items.push({priority:effect.visual.priority,objectId:effect.objectId,draw:()=>this.scream(effect.visual,w)});
  if(w.nukeObject?.visual)for(const [part,priority]of [['icon',0x10000000],['body',0xa0000000]])items.push({priority,draw:()=>this.nuke(w,part)});
  items.sort((a,b)=>a.priority-b.priority||(b.objectId??-1)-(a.objectId??-1));mergeGlassShardTies(items);mergeActorAuxiliaryTies(items);let ghosts=[];
  const flushGhosts=()=>{if(ghosts.length){this.afterimages(ghosts,w);ghosts=[];}};
  let arenaQuads=[];const flushArena=()=>{if(arenaQuads.length){this.arenaQuads(arenaQuads,w);arenaQuads=[];}};
  for(const item of items){if(item.arenaQuad){flushGhosts();arenaQuads.push(item.arenaQuad);}else if(item.image){flushArena();ghosts.push(item.image);}else{flushGhosts();flushArena();item.draw();}}flushGhosts();flushArena();

  if(w.arena===1&&!nativeBumpers){for(let i=0;i<8;i++)if(w.glassPanels[i].active){const x=i-4,points=[[x,8,0],[x+1,8,0],[x+1,8,1],[x,8,1]].map(v=>this.project(...v));this.poly(points,'#a7e0e333','#b2e6e6');if((w.glassPanels[i].phase>>16)>0){c.strokeStyle='#e6ffff';c.beginPath();c.moveTo(points[0].x,points[0].y);c.lineTo(points[2].x,points[2].y);c.stroke();}}}
  for(const e of w.effects){const s=this.project(e.x/Q,e.y/Q,.5);c.strokeStyle=e.type==='nuke'?'#fff4b0':e.type==='scream'?'#e6c7ff':'#fafad5';c.lineWidth=1;
   if(e.type==='scream'){const age=16-e.life,r=age*2;const center=this.project(e.x/Q+Math.cos(e.angle)*age*.12,e.y/Q+Math.sin(e.angle)*age*.12,.5);c.beginPath();c.ellipse(center.x,center.y,Math.max(1,r/2),Math.max(1,r/3),0,0,Math.PI*2);c.stroke();}
   else {c.beginPath();c.arc(s.x,s.y,e.type==='nuke'?(80-e.life)*3:Math.max(1,12-e.life),0,Math.PI*2);c.stroke();}}
  if(w.arena===8&&!nativeTrap&&!w.nuke)wall([-8,8],[8,8]);
  if(ending)return;
  c.fillStyle='#000a';c.fillRect(0,0,320,18);c.font='bold 9px monospace';c.textBaseline='middle';c.fillStyle='#dfd7b5';c.textAlign='left';c.fillText({1:'BUMPERS',5:'4 CORNERS',8:'TRAP DOOR'}[w.arena],7,9);c.textAlign='right';c.fillText(`${w.players.filter(p=>p.alive).length} MARBLES LEFT`,313,9);
  if(w.tick<180){c.textAlign='center';c.fillStyle='#f5e6a8';c.font='8px monospace';c.fillText('HAZARDS WAKING UP',160,227);}
 }
 arenaSource(w){
  let source=this.arenaSources.get(w.arena);if(!source){const image=this.images[`nativePlayfield${w.arena}`],canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const context=canvas.getContext('2d');context.drawImage(image,0,0);const rgba=context.getImageData(0,0,image.width,image.height).data;source=Uint8Array.from({length:image.width*image.height},(_,i)=>rgba[i*4]);this.arenaSources.set(w.arena,source);};return source;
 }
 scream(visual,w){const pixels=this.c.getImageData(0,0,320,240),palette=SHADE_PALETTES[w.arena].palette;nativeScreamPixels(visual,(d,v)=>{const color=palette[v],i=d*4;pixels.data[i]=color[0];pixels.data[i+1]=color[1];pixels.data[i+2]=color[2];});this.c.putImageData(pixels,0,0);}
 nuke(w,part){const pixels=this.c.getImageData(0,0,320,240),palette=SHADE_PALETTES[w.arena].palette;nativeNukePixels(w.nukeObject.visual,w.arena,this.arenaSource(w),(d,v)=>{const color=palette[v],i=d*4;pixels.data[i]=color[0];pixels.data[i+1]=color[1];pixels.data[i+2]=color[2];},part);this.c.putImageData(pixels,0,0);}
 arenaQuads(nodes,w){
  const source=this.arenaSource(w);
  const pixels=this.c.getImageData(0,0,320,240),palette=SHADE_PALETTES[w.arena].palette;
  let indexed=null;const write=(destination,value)=>{const color=palette[value],d=destination*4;pixels.data[d]=color[0];pixels.data[d+1]=color[1];pixels.data[d+2]=color[2];};
  for(const node of nodes){
   if(node.flags&0x80000000)continue;const geometry={quad:node.quad,uv:node.uv,strideLog2:node.strideLog2,offset:node.sourceOffset};
   if(node.callback==='0x41a530'){
    if(!indexed){let cache=this.paletteCaches.get(w.arena);if(!cache){cache=new Map();this.paletteCaches.set(w.arena,cache);}indexed=nativeRgbaIndices(pixels.data,palette,cache);}
    let table=this.glassShadeTables.get(w.arena);if(!table){table=Uint8Array.from([...SHADE_PALETTES[w.arena].table,...GLASS_SHADE_TAIL]);this.glassShadeTables.set(w.arena,table);}
    nativeQuadPixels(geometry,(destination,index)=>{if(source[index]){const value=table[node.brightness*256+indexed[destination]]??0;indexed[destination]=value;write(destination,value);}});
   }else nativeQuadPixels(geometry,(destination,index)=>{const value=source[index]??0;if(indexed)indexed[destination]=value;write(destination,value);});
  }
  this.c.putImageData(pixels,0,0);
 }
 afterimages(images,w){
  const shade=SHADE_PALETTES[w.arena];if(!shade)return;
  let cache=this.paletteCaches.get(w.arena);if(!cache){cache=new Map();this.paletteCaches.set(w.arena,cache);}
  const pixels=this.c.getImageData(0,0,320,240);let changed=false;
  for(const image of images){if(image.brightness===32)continue;const species=image.species??w.players[image.owner]?.id,offset=AFTERIMAGE_FRAME_OFFSETS[species]?.[image.frame];if(offset===null||offset===undefined)continue;
   const mask=this.spriteMask(species);if(!mask)continue;
   nativeRgbaMask(pixels.data,mask,{quad:image.quad,...image.visual,stride:512,offset,flags:image.flags??4},image.brightness,shade,cache);changed=true;
  }
  if(changed)this.c.putImageData(pixels,0,0);
 }
 spriteMask(species){let mask=this.masks.get(species);if(mask)return mask;const source=this.images[`mask${species}`];if(!source)return null;const canvas=document.createElement('canvas');canvas.width=source.width;canvas.height=source.height;const context=canvas.getContext('2d');context.drawImage(source,0,0);const rgba=context.getImageData(0,0,source.width,source.height).data;mask=Uint8Array.from({length:source.width*source.height},(_,i)=>rgba[i*4+3]?1:0);this.masks.set(species,mask);return mask;}
 shadow(p,w){const mask=this.spriteMask(p.id),shade=SHADE_PALETTES[w.arena];if(!mask||!shade||p.shadow.flags&0x80000000)return;let cache=this.paletteCaches.get(w.arena);if(!cache){cache=new Map();this.paletteCaches.set(w.arena,cache);}const pixels=this.c.getImageData(0,0,320,240);nativeRgbaMask(pixels.data,mask,{quad:p.shadow.quad,flags:p.shadow.flags,stride:512,offset:0},p.shadow.brightness,shade,cache);this.c.putImageData(pixels,0,0);}
 projectile(shot,w){const creator=w.players[shot.creator??shot.owner];if(!creator)return;const frame=nativeProjectileFrame(shot.kind,shot.age??0);
  if(shot.kind==='bubble'){if(shot.visualQuad)this.primarySprite({id:creator.id},w,frame,shot.visualQuad,true);return;}
  if(!shot.visual||shot.visual.flags&0x80000000)return;
  const source=this.spriteSource(creator.id,w),offset=AFTERIMAGE_FRAME_OFFSETS[creator.id]?.[frame];if(!source||offset===null||offset===undefined)return;
  const pixels=this.c.getImageData(0,0,320,240);nativeQuadPixels({quad:shot.visual.quad,uv:[[0,0],[55<<16,0],[55<<16,55<<16],[0,55<<16]],strideLog2:9,offset},(destination,index)=>{const i=index*4;if(source[i+3])pixels.data.set(source.subarray(i,i+4),destination*4);});this.c.putImageData(pixels,0,0);
 }
 spriteSource(species,w){
  const roster=w.players.map(player=>player.id),rosterKey=`${w.arena}:${roster.join(',')}`;
  let atlases=this.atlases.get(rosterKey);if(!atlases){
   for(const species of roster)if(!this.indexSources.has(species)){const image=this.images[`indices${species}`];if(!image)return;const canvas=document.createElement('canvas');canvas.width=image.width;canvas.height=image.height;const context=canvas.getContext('2d');context.drawImage(image,0,0);const rgba=context.getImageData(0,0,image.width,image.height).data;this.indexSources.set(species,Uint8Array.from({length:image.width*image.height},(_,i)=>rgba[i*4]));}
   atlases=nativeRosterAtlases(w.arena,roster,SHADE_PALETTES[w.arena].palette,this.indexSources);this.atlases.set(rosterKey,atlases);
  }
  return atlases.get(species);
 }
 primarySprite(p,w,frame,quad,warp=p.captureWarp&&!w.winnerPresentation){
  const offset=AFTERIMAGE_FRAME_OFFSETS[p.id]?.[frame];if(offset===null||offset===undefined)return;
  const source=this.spriteSource(p.id,w);if(!source)return;
  const pixels=this.c.getImageData(0,0,320,240),geometry={quad,...p.visual,stride:512,offset,flags:p.visual?.flags??4};if(warp)nativeRgbaWarp(pixels.data,source,geometry,w.tick);else nativeRgbaSprite(pixels.data,source,geometry);this.c.putImageData(pixels,0,0);
 }
 actorAuxiliaryItems(p,w){const items=[],charge=p.chargeVisual,overlay=p.berthaOverlay;if(charge&&!(charge.flags&0x80000000))items.push({priority:charge.priority,actorPair:{slot:p.slot,rank:p.chargeShadowDepth?.order.indexOf('charge')??1},draw:()=>this.chargeMarker(p,w)});if(overlay&&!(overlay.flags&0x80000000))items.push({priority:overlay.priority,draw:()=>this.primarySprite({id:p.id,visual:{quad:overlay.quad,scale:overlay.scale,scaled:!!(overlay.flags&64),flags:overlay.flags}},w,overlay.frame,overlay.quad)});return items;}
 chargeMarker(p,w){const source=this.spriteSource(p.id,w);if(!source)return;const pixels=this.c.getImageData(0,0,320,240);nativeQuadPixels({quad:p.chargeVisual.quad,uv:[[0,0],[55<<16,0],[55<<16,55<<16],[0,55<<16]],strideLog2:9,offset:0x230a8},(d,index)=>{const i=index*4;if(source[i+3])pixels.data.set(source.subarray(i,i+4),d*4);});this.c.putImageData(pixels,0,0);}
 player(p,w){const c=this.c,s=this.project(p.x/Q,p.y/Q,p.z/Q),quad=p.visual?.quad??nativePlayerQuad([p.x,p.y,p.z],p.flatten?.meshDiameter??p.meshDiameter??0xe666,this.cameraMatrix),rect=nativeSpriteDisplayRect(quad,p.visual),spriteHeight=rect[3];
  const h=spriteHeight;
  const frame=w.winnerPresentation?p.frame:p.displayFrame??(p.id===5&&p.defTime>0?55:p.frame);
  this.primarySprite(p,w,frame,quad);

  if(p.slot===0&&!p.falling&&!w.winnerPresentation){c.fillStyle='#ffffad';this.poly([{x:s.x-3,y:s.y-h-7},{x:s.x+3,y:s.y-h-7},{x:s.x,y:s.y-h-3}],'#ffffad');}
 }
}
