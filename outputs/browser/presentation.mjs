// Browser presentation timing, not a recovered original-game constant.
export class RoundOutro {
 constructor(){this.elapsed=0;this.hold=1200;this.fade=350;this.done=false;}
 get opacity(){return Math.max(0,Math.min(1,(this.elapsed-this.hold)/this.fade));}
 advance(ms,blocked=false){if(this.done||blocked)return false;this.elapsed+=Math.max(0,ms);if(this.elapsed>=this.hold+this.fade){this.done=true;return true;}return false;}
}
