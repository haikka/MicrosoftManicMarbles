import {ResultSprite} from './result-sequence.mjs';
import {SELECTION_ANIMATIONS} from './selection-animation-data.mjs';
// Actual41fafb..41fb82 ambient decisions;424b20 handles frame advancement.
export class SelectionSequence {
 constructor(seed=1996){this.seed=seed>>>0;this.nodes=SELECTION_ANIMATIONS.map(d=>{const node=new ResultSprite({...d,width:d.size[0],height:d.size[1]});node.visible=true;return node;});}
 random(max){this.seed=(Math.imul(this.seed,214013)+2531011)>>>0;return ((this.seed>>>16)&32767)%max;}
 step(elapsed,now){
  for(let i=0;i<9;i++){const first=this.nodes[i],second=this.nodes[9+i];if((first.flags&4)&&(second.flags&4)){const choice=this.random(2);first.visible=choice===0;second.visible=choice!==0;}}
  if(this.random(10)===0){this.nodes[this.random(9)].restart();this.nodes[9+this.random(9)].restart();}
  this.advanceSprites(now);
 }
 advanceSprites(now){for(const node of this.nodes)node.advance(now>>>0);}
 advance(elapsed,biography=false){elapsed=Math.max(0,Math.floor(elapsed));const now=(100000+elapsed)>>>0;if(biography)this.advanceSprites(now);else this.step(elapsed,now);}
}
