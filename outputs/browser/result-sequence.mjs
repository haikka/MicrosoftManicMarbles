// Original GUI dispatcher424b20/restart424ca0 and result loops41ef40/41bc50/423160.
// Platform presentation is supplied by the browser; see RESULT_SCREEN_FIDELITY.md.
export const RESULT_SUFFIX={0:'WIGS',2:'SCHR',5:'BURP',8:'PNB'};
export const RESULT_HAPPY_COUNTS={0:22,2:18,5:19,8:21};
export const RESULT_SAD_COUNTS={0:16,2:17,5:18,8:5};
export const RESULT_LAYOUT={score:{background:'SINGL_SCORE',portraits:[[304,121],[36,342],[307,385],[508,342]],scores:[[239,83],[164,393],[242,346],[442,394]]},draw:{background:'DRAW',portraits:[[106,126],[436,125],[105,350],[436,350]],scores:[[41,88],[564,87],[39,402],[564,402]]}};
export const RESULT_VOICES={0:'WIGGLY_WIN_VOCAL',2:'SHRECK_WIN_VOCAL',5:'BERTHA_WIN_VOCAL',8:'BESSIE_WIN_VOCAL'};
export class ResultSprite {
 constructor({name,count,period=50,flags=6,columns=5,width=96,height=58}){Object.assign(this,{name,count,period,flags,columns,width,height,last:0,frame:0});this.rect=[0,0,width,height];}
 restart(){this.flags=(this.flags&~4)|8;}
 advance(now){if(!(this.flags&8))return;if(this.period<((now-this.last)>>>0)){this.last=now>>>0;this.frame++;if(this.frame>this.count-1){this.frame=0;if(this.flags&2)this.flags=(this.flags&~8)|4;}}const x=this.frame%this.columns*this.width,y=Math.trunc(this.frame/this.columns)*this.height;this.rect=[x,y,x+this.width,y+this.height];}
}
export class ResultSequence {
 constructor({kind='score',order,winnerId=null,seed=1996}){this.kind=kind;this.seed=seed>>>0;this.winnerId=winnerId;this.triggered=false;this.banner='VIC_WINNER';this.bannerCounter=10;this.lastPresentation=null;this.voiceCount=0;
  this.nodes=order.map((p,i)=>{const happy=kind==='victory'||kind==='score'&&i===0;return new ResultSprite({name:`${happy?'H2':'S2'}_${RESULT_SUFFIX[p.id]}`,count:(happy?RESULT_HAPPY_COUNTS:RESULT_SAD_COUNTS)[p.id]});});
  if(kind==='victory')this.nodes=[this.nodes[0],new ResultSprite({name:`VS_${RESULT_SUFFIX[winnerId]}`,count:12,period:30,flags:8,columns:6,width:56,height:56})];
 }
 random(max){this.seed=(Math.imul(this.seed,214013)+2531011)>>>0;return ((this.seed>>>16)&32767)%max;}
 // One original loop iteration. now is GetTickCount; elapsed is CRT clock delta.
 step(elapsed,now){let voice=false;
  if(this.kind==='draw'){if(this.random(20)===0)this.nodes[this.random(4)]?.restart();}
  else if(!this.triggered){if(elapsed>(this.kind==='victory'?999:1999)){this.nodes[0].restart();this.triggered=true;voice=true;}}
  else if(this.random(this.kind==='victory'?30:20)===0){const i=this.kind==='victory'?0:this.random(4),node=this.nodes[i];if(node&&(node.flags&4)){node.restart();voice=i===0;}}
  if(this.kind==='victory'){this.bannerCounter--;if(this.bannerCounter===5)this.banner='VIC_GOVER';if(this.bannerCounter<0){this.bannerCounter=10;this.banner='VIC_WINNER';}}
  for(const node of this.nodes)node.advance(now>>>0);
  if(voice)this.voiceCount++;return voice?RESULT_VOICES[this.winnerId]:null;
 }
 // RAF supplies presentation. Keep the native minimum51ms score/victory gate;
 // draw is unthrottled in423160. Do not replay missed frames/voices after a stall.
 advance(elapsed){elapsed=Math.max(0,Math.floor(elapsed));if(this.lastPresentation!==null&&elapsed-this.lastPresentation<(this.kind==='draw'?0:51))return null;this.lastPresentation=elapsed;return this.step(elapsed,(100000+elapsed)>>>0);}
}

//41ef40→state15 or5;423160→5;41bc50→1 (401c3a dispatcher).
export function resultNextScreen(kind,matchWon){return kind==='victory'?'title':kind==='score'&&matchWon?'victory':'arena';}

// Browser comfort adjustment after v0.75 feedback. Keep native animation/RNG
// decisions intact, but do not flash labels or repeatedly announce a winner.
export class ResultPresentation {
 constructor(sequence){this.sequence=sequence;this.banner='VIC_WINNER';this.voicePlayed=false;}
 advance(elapsed){const voice=this.sequence.advance(elapsed);this.banner=Math.floor(Math.max(0,elapsed)/3000)%2?'VIC_GOVER':'VIC_WINNER';if(!voice||this.voicePlayed)return null;this.voicePlayed=true;return voice;}
}
