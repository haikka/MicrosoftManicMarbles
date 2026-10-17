// Original UI resource composition. Coordinates/counts from 0x41f540,
// 0x41ef40,0x41bc50 and0x423160. Browser navigation/text rendering are adapted.
import {RESULT_LAYOUT} from './result-sequence.mjs';
import {SELECTION_ANIMATIONS} from './selection-animation-data.mjs';
import {FIELD_LAYOUT} from './field-selection-data.mjs';
export const SELECT_CELLS=[
 {id:3,name:'Ocu-Tron',sheet:'AOCU',frames:12},
 {id:6,name:'Sherri Bomb',sheet:'ABOMB',frames:18},
 {id:7,name:'Ashley Char',sheet:'AASHC',frames:5},
 {id:5,name:'Bertha Burp',sheet:'ABURP',frames:16},
 {id:1,name:'Sumo',sheet:'ASUMO',frames:5},
 {id:8,name:'Pete & Bessie',sheet:'APETE1',frames:15},
 {id:0,name:'Wiggly Squiggly',sheet:'AWIGGLY',frames:20},
 {id:2,name:'The Schreckster',sheet:'ASCHRECK1',frames:13},
 {id:4,name:'Flu',sheet:'AFLU',frames:9}
];
export const UI_RESOURCES=['MICROSOFT','SPLASH','MICROSOFT2','SEL_SPECIES','SEL_LEVEL','SEL_LEVL','SEL_LEVR','VICTORY','DRAW','SINGL_SCORE','SS_HILITE','APETE2','ASCHRECK2','VIC_WINNER','VIC_GOVER','LEVEL01','LEVEL02','LEVEL03','WIGGS','SCHRECK','BERTHA','BESSIE','BIO_WIGGS','BIO_SCHRECK','BIO_BERTHA','BIO_BESSIE',...SELECT_CELLS.map(c=>c.sheet),...['H2','S2','VS'].flatMap(prefix=>['WIGS','SCHR','BURP','PNB'].map(s=>`${prefix}_${s}`))];
const NAME_ART={0:'WIGGS',2:'SCHRECK',5:'BERTHA',8:'BESSIE'};
function sprite(ctx,im,frame,w,h,columns,x,y){ctx.drawImage(im,(frame%columns)*w,Math.floor(frame/columns)*h,w,h,x,y,w,h);}
// Compose the browser prompt from recovered pixels; keep the original bitmap unchanged.
export function drawCharacterBackdrop(ctx,im){ctx.drawImage(im,0,0);ctx.fillStyle='#000';ctx.fillRect(513,177,109,100);ctx.drawImage(im,520,231,94,43,520,207,94,43);}
export function drawSelection(ctx,images,step,character,arena,time,sequence,field){
 ctx.imageSmoothingEnabled=false;ctx.clearRect(0,0,640,480);
 if(step==='character'){
  drawCharacterBackdrop(ctx,images.SEL_SPECIES);
  const index=SELECT_CELLS.findIndex(c=>c.id===character);sprite(ctx,images.SS_HILITE,sequence.nodes[18].frame,118,84,2,125+(index%3)*120,36+Math.floor(index/3)*85);
  sequence.nodes.slice(0,18).forEach((node,i)=>{if(!node.visible)return;const cell=SELECT_CELLS[i%9],[x,y]=SELECTION_ANIMATIONS[i].position;ctx.globalAlpha=NAME_ART[cell.id]?1:.55;sprite(ctx,images[node.name],node.frame,96,58,5,x,y);});ctx.globalAlpha=1;
  ctx.drawImage(images[NAME_ART[character]],133,296);
 }else{
  ctx.drawImage(images.SEL_LEVEL,0,0);const index=[1,5,8].indexOf(arena);
  ctx.drawImage(images[`LEVEL0${index+1}`],...FIELD_LAYOUT.position);
  field.arrows.forEach((arrow,i)=>{if(arrow.registered){const d=FIELD_LAYOUT.arrows[i];sprite(ctx,images[d.name],arrow.frame,...d.size,d.columns,...d.position);}});
  ctx.font='24px "Comic Sans MS", "Comic Sans", cursive';ctx.fillStyle='#ffff00';ctx.textAlign='center';ctx.textBaseline='top';ctx.fillText(`Level ${index+1} - game ${field.round}`,...FIELD_LAYOUT.labelPosition);
 }
}
export function drawResult(ctx,images,result,time){
 ctx.imageSmoothingEnabled=false;ctx.clearRect(0,0,640,480);
 const sequence=result.sequence;
 if(sequence.kind==='victory'){ctx.drawImage(images.VICTORY,0,0);ctx.drawImage(images[result.presentation?.banner??sequence.banner],249,344);sprite(ctx,images[sequence.nodes[0].name],sequence.nodes[0].frame,96,58,5,165,210);sprite(ctx,images[sequence.nodes[1].name],sequence.nodes[1].frame,56,56,6,187,15);}
 else{
  const layout=RESULT_LAYOUT[sequence.kind];ctx.drawImage(images[layout.background],0,0);
  result.order.forEach((p,i)=>{const node=sequence.nodes[i],[x,y]=layout.portraits[i];sprite(ctx,images[node.name],node.frame,96,58,5,x,y);ctx.font='24px "Comic Sans MS", "Comic Sans", cursive';ctx.textAlign='center';ctx.textBaseline='top';ctx.fillStyle='#ffff00';ctx.fillText(String(result.scores[p.slot]),...layout.scores[i]);});
 }
}
