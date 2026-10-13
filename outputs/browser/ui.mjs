// Original UI resource composition. Coordinates/counts from 0x41f540,
// 0x41ef40 and 0x41bc50. Browser navigation and animation cadence are adapted.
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
export const UI_RESOURCES=['MICROSOFT','SPLASH','MICROSOFT2','SEL_SPECIES','SEL_LEVEL','VICTORY','SINGL_SCORE','SS_HILITE','VIC_WINNER','VIC_GOVER','LEVEL01','LEVEL02','LEVEL03','WIGGS','SCHRECK','BERTHA','BESSIE','BIO_WIGGS','BIO_SCHRECK','BIO_BERTHA','BIO_BESSIE',...SELECT_CELLS.map(c=>c.sheet),...['H2','S2','VS'].flatMap(prefix=>['WIGS','SCHR','BURP','PNB'].map(s=>`${prefix}_${s}`))];
const NAME_ART={0:'WIGGS',2:'SCHRECK',5:'BERTHA',8:'BESSIE'},SUFFIX={0:'WIGS',2:'SCHR',5:'BURP',8:'PNB'};
function sprite(ctx,im,frame,w,h,columns,x,y){ctx.drawImage(im,(frame%columns)*w,Math.floor(frame/columns)*h,w,h,x,y,w,h);}
// Compose the browser prompt from recovered pixels; keep the original bitmap unchanged.
export function drawCharacterBackdrop(ctx,im){ctx.drawImage(im,0,0);ctx.fillStyle='#000';ctx.fillRect(513,177,109,100);ctx.drawImage(im,520,231,94,43,520,207,94,43);}
export function drawSelection(ctx,images,step,character,arena,time){
 ctx.imageSmoothingEnabled=false;ctx.clearRect(0,0,640,480);
 if(step==='character'){
  drawCharacterBackdrop(ctx,images.SEL_SPECIES);
  const index=SELECT_CELLS.findIndex(c=>c.id===character);sprite(ctx,images.SS_HILITE,Math.floor(time/250)%2,118,84,2,125+(index%3)*120,36+Math.floor(index/3)*85);
  SELECT_CELLS.forEach((cell,i)=>{ctx.globalAlpha=NAME_ART[cell.id]?1:.55;sprite(ctx,images[cell.sheet],Math.floor(time/100)%cell.frames,96,58,5,136+(i%3)*120,49+Math.floor(i/3)*85);});ctx.globalAlpha=1;
  ctx.drawImage(images[NAME_ART[character]],133,296);
 }else{
  ctx.drawImage(images.SEL_LEVEL,0,0);const index=[1,5,8].indexOf(arena);
  // Original used a carousel transform. This centered thumbnail is adapted.
  ctx.drawImage(images[`LEVEL0${index+1}`],211,158,208,208);
 }
}
export function drawResult(ctx,images,result,time){
 ctx.imageSmoothingEnabled=false;ctx.clearRect(0,0,640,480);
 const elapsed=Math.max(0,time-result.started),frame=Math.floor(elapsed/100),happyCounts={0:22,2:18,5:19,8:21},sadCounts={0:16,2:17,5:18,8:5};
 if(result.champion){const id=result.winnerId;ctx.drawImage(images.VICTORY,0,0);ctx.drawImage(images.VIC_WINNER,249,344);sprite(ctx,images[`H2_${SUFFIX[id]}`],frame%happyCounts[id],96,58,5,165,210);sprite(ctx,images[`VS_${SUFFIX[id]}`],Math.floor(elapsed/80)%12,56,56,6,187,15);}
 else{
  ctx.drawImage(images.SINGL_SCORE,0,0);const positions=[[304,121],[36,342],[307,385],[508,342]],scorePositions=[[239,83],[164,393],[242,346],[442,394]];
  result.order.forEach((p,i)=>{const happy=i===0&&result.winnerId!==null,counts=happy?happyCounts:sadCounts;const [x,y]=positions[i];sprite(ctx,images[`${happy?'H2':'S2'}_${SUFFIX[p.id]}`],frame%counts[p.id],96,58,5,x,y);ctx.font='bold 24px monospace';ctx.textAlign='center';ctx.textBaseline='top';ctx.fillStyle='#aaa';ctx.fillText(String(result.scores[p.slot]),...scorePositions[i]);});
 }
}
