import test from 'node:test';
import assert from 'node:assert/strict';
import {Sound} from '../outputs/browser/audio.mjs';
class Context {
 state='running'; currentTime=0; sources=[];
 createGain(){return {gain:{value:0},connect(){},disconnect(){}};}
 createBufferSource(){const s={connect(){},disconnect(){},start(){this.started=true;},stop(){this.stopped=true;this.onended?.();}};this.sources.push(s);return s;}
 async resume(){this.state='running';} async suspend(){this.state='suspended';}
 async decodeAudioData(b){return b;}
}
globalThis.window={AudioContext:Context};
async function fixture(){const s=new Sound();await s.init();for(const n of ['GUISONG','SONG1','SONG2','SONG3','CLACK','VOICE'])s.buffers.set(n,{name:n});return s;}
test('menu/game/result transitions keep one loop, preserve menu track across menu screens',async()=>{const s=await fixture();s.setMenuMusic();const gui=s.music;s.setMenuMusic();assert.equal(s.music,gui);s.setMusic(4);assert.ok(gui.stopped);assert.equal(s.music.buffer.name,'SONG1');s.setMusic(3);assert.equal(s.music.buffer.name,'SONG2');s.setMusic(2);assert.equal(s.music.buffer.name,'SONG3');s.setMenuMusic();assert.equal(s.context.sources.filter(x=>x.loop&&!x.stopped).length,1);assert.equal(s.music.buffer.name,'GUISONG');});
test('muted transitions retain the correct music for unmute',async()=>{const s=await fixture();s.toggle();s.setMenuMusic();s.setMusic(4);s.setMenuMusic();assert.equal(s.master.gain.value,0);assert.equal(s.play('VOICE'),null);s.toggle();assert.equal(s.music.buffer.name,'GUISONG');assert.equal(s.master.gain.value,.55);});
test('leaving a result cancels delayed voices and active effects without stopping menu music',async t=>{t.mock.timers.enable({apis:['setTimeout']});const s=await fixture();s.setMenuMusic();const click=s.play('CLACK');s.schedule('VOICE',2000);t.mock.timers.tick(1999);assert.equal(s.context.sources.length,2);s.clearEffects();assert.ok(click.stopped);t.mock.timers.tick(2000);assert.equal(s.context.sources.length,2);assert.ok(!s.music.stopped);s.schedule('VOICE',1000);t.mock.timers.tick(999);assert.equal(s.context.sources.length,2);t.mock.timers.tick(1);assert.equal(s.context.sources.at(-1).buffer.name,'VOICE');});
test('concurrent asset requests decode once and cache successful buffers',async()=>{const s=new Sound();await s.init();let requests=0;const old=globalThis.fetch;globalThis.fetch=async()=>{requests++;return {ok:true,arrayBuffer:async()=>new ArrayBuffer(2)};};try{await Promise.all([s.load(['GUISONG','CLACK']),s.load(['GUISONG'])]);await s.load(['GUISONG']);assert.equal(requests,2);assert.equal(s.buffers.size,2);}finally{globalThis.fetch=old;}});
test('returning from pause resumes audio context',async()=>{const s=await fixture();s.setMusic(4);await s.pause();assert.equal(s.context.state,'suspended');s.clearEffects();s.setMenuMusic();await s.resume();assert.equal(s.context.state,'running');assert.equal(s.musicName,'GUISONG');});
test('nuke warning loop is independent of music and is stopped by scene cleanup',async()=>{const s=await fixture();s.buffers.set('TICK',{});s.setMenuMusic();const music=s.music;s.setEffectLoop('TICK',true);const warning=s.effectLoops.get('TICK');assert.ok(warning.loop);s.setEffectLoop('TICK',true);assert.equal(s.effectLoops.size,1);assert.deepEqual(s.loopNames(),['GUISONG']);s.clearEffects();assert.ok(warning.stopped);assert.ok(!music.stopped);assert.equal(s.effectLoops.size,0);});
test('intro voice stops at native controller request without interrupting gameplay music',async()=>{const s=await fixture();s.setMusic(4);const music=s.music;s.setIntroVoice('VOICE');const voice=s.introVoice;assert.equal(voice.loop,false);s.setIntroVoice(null);assert.ok(voice.stopped);assert.equal(s.introVoice,null);assert.ok(!music.stopped);});
