import {ResultSprite} from './result-sequence.mjs';
import {FIELD_LAYOUT} from './field-selection-data.mjs';
export const FIELD_ARENAS=[1,5,8];
// Human-input path of42ad90, including frame2 removal before another input.
export class FieldSelection {
 constructor(arena=1,round=1){this.index=FIELD_ARENAS.indexOf(arena);this.round=round;this.pending=0;this.positions=FIELD_ARENAS.map((_,i)=>i===this.index?[...FIELD_LAYOUT.position]:[0,0]);this.arrows=FIELD_LAYOUT.arrows.map(d=>{const n=new ResultSprite({...d,flags:6,width:d.size[0],height:d.size[1]});n.registered=false;return n;});}
 choose(delta){this.index=(this.index+(delta<0?-1:1)+3)%3;this.positions[this.index]=[...FIELD_LAYOUT.position];this.pending=delta<0?4:8;return FIELD_ARENAS[this.index];}
 advance(elapsed){const now=(100000+Math.max(0,Math.floor(elapsed)))>>>0;for(const arrow of this.arrows)if(arrow.frame===2){arrow.frame=0;arrow.flags=(arrow.flags&~8)|4;arrow.registered=false;}
  if(this.pending){const arrow=this.arrows[this.pending===4?0:1];arrow.registered=true;arrow.restart();this.pending=0;}
  for(const arrow of this.arrows)if(arrow.registered)arrow.advance(now);
 }
}
