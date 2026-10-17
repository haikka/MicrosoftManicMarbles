export class Sound {
 constructor(){this.context=null;this.buffers=new Map();this.pending=new Map();this.enabled=true;this.music=null;this.musicName='';this.last=new Map();this.active=new Set();this.timers=new Set();this.errors=[];this.history=[];this.effectLoops=new Map();this.introVoice=null;this.resultVoice=null;this.gameplayVoices=new Map();}
 async init(){if(!this.context){const Audio=window.AudioContext||window.webkitAudioContext;if(!Audio)return;this.context=new Audio();this.master=this.context.createGain();this.master.gain.value=this.enabled?.55:0;this.master.connect(this.context.destination);}await this.context.resume();}
 async load(names){if(!this.context)return;await Promise.all(names.map(name=>{if(this.buffers.has(name))return;if(this.pending.has(name))return this.pending.get(name);const task=(async()=>{try{const r=await fetch(`assets/${name}.wav`);if(!r.ok)throw new Error(`${name}: HTTP ${r.status}`);this.buffers.set(name,await this.context.decodeAudioData(await r.arrayBuffer()));}catch(e){this.errors.push(String(e));console.warn('Marbles audio:',String(e));}finally{this.pending.delete(name);}})();this.pending.set(name,task);return task;}));}
 play(name,loop=false,rapidGate=true){if(!this.context||(!this.enabled&&!loop)||!this.buffers.has(name))return null;const now=this.context.currentTime;if(!loop&&rapidGate&&now-(this.last.get(name)??-10)<.065)return null;this.last.set(name,now);const source=this.context.createBufferSource(),gain=this.context.createGain();source.trackName=name;source.buffer=this.buffers.get(name);source.loop=loop;gain.gain.value=loop?.24:.65;source.connect(gain);gain.connect(this.master);source.onended=()=>{this.active.delete(source);source.disconnect();gain.disconnect();};source.start();this.active.add(source);return source;}
 playGameplay(name,loop=false){const old=this.gameplayVoices.get(name);if(old&&this.active.has(old))return null;const source=this.play(name,loop,false);if(source)this.gameplayVoices.set(name,source);return source;}
 playResultVoice(name){if(this.resultVoice&&this.active.has(this.resultVoice))return null;this.resultVoice=this.play(name);return this.resultVoice;}
 setIntroVoice(name){if(this.introVoice){try{this.introVoice.stop();}catch{}this.introVoice=null;}if(name)this.introVoice=this.play(name);}
 setTrack(name){if(name===this.musicName&&this.music)return;this.stopMusic();this.musicName=name;this.music=this.play(name,true);if(this.music){this.history.push({track:this.music.trackName,time:this.context.currentTime});this.history=this.history.slice(-12);console.info('Marbles music playing:',this.music.trackName,'active loops:',this.loopNames().join(', '));}}
 setEffectLoop(name,on){const old=this.effectLoops.get(name);if(old){if(on)return;old.stop();this.active.delete(old);this.effectLoops.delete(name);}if(on){const source=this.playGameplay(name,true);if(source)this.effectLoops.set(name,source);}}
 loopNames(){return [...this.active].filter(s=>s===this.music).map(s=>s.trackName);}
 setMenuMusic(){this.setTrack('GUISONG');}
 setMusic(count){this.setTrack(count>=4?'SONG1':count===3?'SONG2':'SONG3');}
 stopMusic(){if(this.music){try{this.music.stop();}catch{}this.active.delete(this.music);this.music=null;}this.musicName='';}
 schedule(name,delay){const timer=setTimeout(()=>{this.timers.delete(timer);this.play(name);},delay);this.timers.add(timer);}
 clearEffects(){this.gameplayVoices.clear();this.resultVoice=null;this.setIntroVoice(null);this.effectLoops.clear();for(const timer of this.timers)clearTimeout(timer);this.timers.clear();for(const source of this.active)if(source!==this.music){try{source.stop();}catch{}}this.last.clear();}
 async pause(){if(this.context?.state==='running')await this.context.suspend();}
 async resume(){if(this.context?.state==='suspended')await this.context.resume();}
 toggle(){this.enabled=!this.enabled;if(this.master)this.master.gain.value=this.enabled?.55:0;return this.enabled;}
}
