import {World,CHARACTERS,ARENAS,ABILITIES} from './simulation.mjs';
import {Renderer} from './render.mjs';
import {Sound} from './audio.mjs';
import {RoundOutro} from './presentation.mjs';
import {SELECT_CELLS,UI_RESOURCES,drawSelection,drawResult} from './ui.mjs';
const $=s=>document.querySelector(s),keys=new Set(),pressed=new Set(),canvas=$('#game'),sound=new Sound(),images={};
let selectedCharacter=0,selectedArena=1,world=null,renderer=null,mode='splash',scores=[0,0,0,0],round=1,winTarget=3,hz=36,difficulty='normal',paused=false,overlayAction=null,lastTime=0,accumulator=0,ready=false,loading=false,setupStyle='original',setupStep='character',resultState=null,outro=null;
const introFrames=[['MICROSOFT',3000,'Original Microsoft startup screen'],['SPLASH',2500,'Original Gray Matter developer splash'],['MICROSOFT2',2500,'Original Microsoft SideWinder startup screen']];
let introIndex=0,introStarted=null;
function advanceIntro(time){if(!ready||document.hidden)return;if(introStarted===null)introStarted=time;if(time-introStarted<introFrames[introIndex][1])return;introIndex++;introStarted=time;if(introIndex>=introFrames.length){screen('title');return;}const [name,,alt]=introFrames[introIndex];$('#splash-image').src=images[name].src;$('#splash-image').alt=alt;$('#intro-caption').textContent=`Original startup sequence · ${introIndex+1} / 3`;}
$('#skip-intro').onclick=()=>screen('title');
const names={0:'Wiggly Squiggly',2:'The Schreckster',5:'Bertha Burp',8:'Pete & Bessie'};
const descriptions={1:'Charge across the ramps, ricochet off bumpers, and break the front glass. The left and right edges are open.',5:'Five moving platforms, including one at the center. Corner edges become dangerous after the opening grace period.',8:'A solid-walled field with a hinged center trap. Keep moving across the door; watch for field tilt after eliminations.'};
const vocals={0:'WIGGLY_VOCAL',2:'SHRECK_VOCAL',5:'BERTHA_VOCAL',8:'BESSIE_VOCAL'};
const menuSounds=['GUISONG','CLACK','BUMPER1','YIKES',...Object.values(vocals)];
let audioReady=null,screenSerial=0;
function syncMusic(){if(mode==='game'){if(world)sound.setMusic(world.players.filter(p=>p.alive).length);else sound.stopMusic();}else sound.setMenuMusic();}
function unlockAudio(){if(!audioReady)audioReady=sound.init().then(()=>sound.load(menuSounds)).then(()=>{syncMusic();}).catch(e=>{console.warn('Marbles audio initialization:',e);audioReady=null;});return audioReady;}
function menuCue(name){const serial=screenSerial;unlockAudio()?.then(()=>{if(serial===screenSerial)sound.play(name);});}
// Begin Web Audio inside a trusted gesture; browsers prohibit title autoplay.
function audioGesture(){if(mode!=='game')unlockAudio();}
document.addEventListener('pointerdown',audioGesture,{capture:true});
document.addEventListener('keydown',audioGesture,{capture:true});
function screen(name){outro=null;screenSerial++;sound.clearEffects();for(const e of document.querySelectorAll('.screen'))e.hidden=e.id!==`${name}-screen`;mode=name;keys.clear();pressed.clear();if(audioReady){if(name!=='game')sound.resume();syncMusic();}}
function updateSetupCaption(){if(!$('#selection-description'))return;$('#selection-description').textContent=setupStep==='character'?`${names[selectedCharacter]} · ${ABILITIES[selectedCharacter].join(' / ')}`:`${ARENAS[selectedArena]} · ${descriptions[selectedArena]}`;}
function updateSetup(){const original=setupStyle==='original',character=setupStep==='character';$('#original-selection').hidden=!original;$('#quick-selection').hidden=original;$('#original-setup').setAttribute('aria-pressed',original);$('#quick-setup').setAttribute('aria-pressed',!original);$('#character-hotspots').hidden=!character;$('#field-hotspots').hidden=character;$('#next-step').hidden=!original||!character;$('#start-match').hidden=original&&character;$('#previous-step').hidden=!original||character;$('#biography').hidden=!character;$('#arena-description').hidden=original;$('#setup-heading').textContent=original?(character?'Choose your marble':'Choose a playing field'):'Quick setup';$('#selection-art').setAttribute('aria-label',character?'Original character selection artwork':'Original playing field selection artwork');$('.selection-hint').textContent=character?'Arrow keys choose · A / Enter or double-click confirms · B shows the character bio.':'Left / Right or A / D chooses the field · Enter or double-click confirms. Keyboard controls stay below.';updateSetupCaption();}
function nextStep(){if(mode!=='setup'||setupStep!=='character')return;menuCue(vocals[selectedCharacter]);setupStep='arena';updateSetup();$('#start-match').focus();}
function confirmCharacter(id){if(mode!=='setup'||id!==selectedCharacter||!ABILITIES[id])return;if(setupStyle==='quick'){setupStyle='original';setupStep='character';}nextStep();}
let bioHeld=false;
function showBio(held=false){const key={0:'BIO_WIGGS',2:'BIO_SCHRECK',5:'BIO_BERTHA',8:'BIO_BESSIE'}[selectedCharacter];if(!images[key])return;bioHeld=held;screen('bio');const c=$('#bio-art').getContext('2d');c.imageSmoothingEnabled=false;c.clearRect(0,0,640,480);c.drawImage(images.SEL_SPECIES,0,0);c.drawImage(images[key],129,38,350,248);$('#bio-title').textContent=names[selectedCharacter];if(!held)$('#bio-back').focus();}
function closeBio(){bioHeld=false;screen('setup');updateSetup();$('#biography').focus();}
$('#bio-back').onclick=closeBio;

function cycleArena(delta){const ids=[1,5,8];selectArena(ids[(ids.indexOf(selectedArena)+delta+3)%3]);}
function setupKeyboard(e){if(setupStyle!=='original'||['SELECT','INPUT'].includes(e.target.tagName))return;if(setupStep==='arena'&&['KeyA','KeyD'].includes(e.code)){e.preventDefault();cycleArena(e.code==='KeyA'?-1:1);return;}const deltas={ArrowLeft:-1,ArrowRight:1,ArrowUp:-3,ArrowDown:3};if(e.code in deltas){e.preventDefault();if(setupStep==='arena')cycleArena(e.code==='ArrowLeft'||e.code==='ArrowUp'?-1:1);else{let i=SELECT_CELLS.findIndex(c=>c.id===selectedCharacter);for(let n=0;n<9;n++){i=(i+deltas[e.code]+9)%9;if(ABILITIES[SELECT_CELLS[i].id]){selectCharacter(SELECT_CELLS[i].id);break;}}}return;}if(e.code==='KeyA'){e.preventDefault();if(!e.repeat)setupStep==='character'?nextStep():$('#start-match').click();return;}if(e.code==='KeyB'&&setupStep==='character'){e.preventDefault();if(!e.repeat)showBio(true);}if(e.code==='Enter'&&(e.target===document.body||e.target.id==='selection-art'||e.target.classList.contains('art-hotspot'))){e.preventDefault();setupStep==='character'?nextStep():$('#start-match').click();}}
function selectCharacter(id){if(id!==selectedCharacter)menuCue('CLACK');selectedCharacter=id;for(const b of document.querySelectorAll('.character')){const chosen=+b.dataset.id===id;b.classList.toggle('selected',chosen);b.setAttribute('aria-pressed',chosen);}for(const b of document.querySelectorAll('.character-hotspot'))b.setAttribute('aria-pressed',+b.dataset.id===id);updateSetupCaption();}
for(const c of CHARACTERS){const b=document.createElement('button');b.className='character';b.dataset.id=c.id;b.innerHTML=`<img src="assets/portrait${c.id}.png" alt=""><b>${names[c.id]}</b><small>${ABILITIES[c.id].join(' / ')}</small>`;b.onclick=()=>selectCharacter(c.id);b.ondblclick=()=>confirmCharacter(c.id);$('#characters').append(b);}selectCharacter(0);
function selectArena(id){if(id!==selectedArena)menuCue('CLACK');selectedArena=id;for(const b of document.querySelectorAll('.arena')){const chosen=+b.dataset.id===id;b.classList.toggle('selected',chosen);b.setAttribute('aria-pressed',chosen);}$('#arena-description').textContent=descriptions[id];updateSetupCaption();}
for(const [i,id] of [1,5,8].entries()){const b=document.createElement('button');b.className='arena';b.dataset.id=id;b.innerHTML=`<img src="assets/LEVEL0${i+1}.png" alt=""><b>${ARENAS[id]}</b>`;b.onclick=()=>selectArena(id);b.ondblclick=()=>{if(mode==='setup'&&selectedArena===id)$('#start-match').click();};$('#arenas').append(b);}selectArena(1);
SELECT_CELLS.forEach((cell,i)=>{const b=document.createElement('button');b.className='art-hotspot character-hotspot';b.dataset.id=cell.id;b.style.cssText=`left:${(136+i%3*120)/640*100}%;top:${(49+Math.floor(i/3)*85)/480*100}%;width:15%;height:${58/480*100}%`;b.disabled=!ABILITIES[cell.id];b.setAttribute('aria-label',cell.name+(b.disabled?' — unavailable in this trial':''));b.setAttribute('aria-pressed',cell.id===selectedCharacter);b.title=cell.name+(b.disabled?' — full version only':'');b.onclick=()=>selectCharacter(cell.id);b.ondblclick=()=>confirmCharacter(cell.id);$('#character-hotspots').append(b);});
$('#original-setup').onclick=()=>{setupStyle='original';setupStep='character';updateSetup();};$('#quick-setup').onclick=()=>{setupStyle='quick';updateSetup();};$('#next-step').onclick=nextStep;$('#previous-step').onclick=()=>{setupStep='character';updateSetup();};$('#biography').onclick=()=>showBio(false);$('#field-prev').onclick=()=>cycleArena(-1);$('#field-next').onclick=()=>cycleArena(1);$('#field-preview').ondblclick=()=>{if(mode==='setup'&&setupStep==='arena')$('#start-match').click();};$('#field-done').onclick=()=>$('#start-match').click();updateSetup();
async function load(){const requests={parallax:'parallax.png',elevatorTop:'elevatorTop.png',elevatorSide:'elevatorSide.png',elevatorCenter:'elevatorCenter.png',bumperTexture:'bumperTexture.png'};for(const name of UI_RESOURCES)requests[name]=`${name}.png`;for(const level of [1,5,8]){requests[`floor${level}`]=`level${level}/floor.png`;for(const id of [0,2,5,8])requests[`char${level}_${id}`]=`level${level}/char${id}.png`;}
 await Promise.all(Object.entries(requests).map(([key,path])=>new Promise((resolve,reject)=>{const im=new Image();im.onload=()=>{images[key]=im;resolve();};im.onerror=()=>reject(new Error(`Could not load ${path}`));im.src=`assets/${path}`;})));
 renderer=new Renderer(canvas,images);ready=true;
}
const assetLoad=load().catch(e=>{console.error(e);$('#new-game').textContent='Asset loading failed — reload';$('#new-game').disabled=true;throw e;});
function setup(){screen('setup');setupStep='character';updateSetup();}
$('#new-game').onclick=()=>{setupStyle='original';setup();};
const menuButtons=[...document.querySelectorAll('.menu-hotspot')];let menuIndex=0;
function highlightMenu(i){menuIndex=i;menuButtons.forEach((b,n)=>b.classList.toggle('current',i===n));}
menuButtons.forEach((b,i)=>{b.addEventListener('pointerenter',()=>{if(menuIndex!==i)menuCue('CLACK');highlightMenu(i);});b.addEventListener('focus',()=>highlightMenu(i));});
$('#menu-setup').onclick=()=>menuNotice('Game setup','The original Game Setup interface has not been implemented. Choose New Game to select your character and playing field.');
$('#menu-options').onclick=()=>{$('#option-sound').value=sound.enabled?'on':'off';$('#option-difficulty').value=$('#difficulty').value;$('#option-clock').value=$('#clock').value;dialog('options-dialog');};
$('#option-sound').onchange=e=>{if((e.target.value==='on')!==sound.enabled)$('#mute').click();};
$('#option-difficulty').onchange=e=>{$('#difficulty').value=e.target.value;};
$('#option-clock').onchange=e=>{$('#clock').value=e.target.value;};
function menuNotice(title,copy){$('#notice-title').textContent=title;$('#notice-copy').textContent=copy;dialog('menu-notice');}
$('#menu-password').onclick=()=>menuNotice('Enter password','The original password progression system has not been reconstructed. All four trial characters and three trial arenas are already available.');
$('#menu-scores').onclick=()=>menuNotice('High scores','The original persistent high-score table has not been reconstructed. The current match score is shown during play.');
$('#menu-quit').onclick=()=>menuNotice('Quit','Close this browser tab to quit. Browser pages cannot reliably close a tab you opened yourself.');
document.addEventListener('focusin',e=>{if(mode==='title'&&e.target.matches('.title-actions button'))menuCue('CLACK');});
for(const b of document.querySelectorAll('.back-title'))b.onclick=()=>screen('title');
$('#home').onclick=e=>{e.preventDefault();if(mode==='game'){pause();overlay('Return to title?','Your current match will end.','Return to title',()=>{screen('title');});return;}screen('title');};
function positionDialog(d){
 const surface=mode==='game'?canvas:mode==='setup'?(setupStyle==='original'?$('#selection-art'):$('#quick-selection')):mode==='result'?$('#result-art'):document.querySelector(`#${mode}-screen .original-menu`);
 const r=(surface||document.querySelector('main')).getBoundingClientRect(),vw=window.innerWidth,vh=window.innerHeight;
 const width=Math.min(d.id==='bio'?410:670,r.width,vw-24),height=Math.min(Math.max(180,r.height),vh-24);
 d.style.width=`${width}px`;d.style.maxHeight=`${height}px`;
 d.style.left=`${Math.max(width/2+12,Math.min(vw-width/2-12,r.left+r.width/2))}px`;
 const h=d.getBoundingClientRect().height;d.style.top=`${Math.max(h/2+12,Math.min(vh-h/2-12,r.top+r.height/2))}px`;
}
function dialog(id){if(mode==='game'&&!paused&&!world.finished)pause();const d=$('#'+id);d.showModal();positionDialog(d);}
document.addEventListener('toggle',e=>{if(e.target.tagName==='DETAILS'){const d=e.target.closest('dialog[open]');if(d)positionDialog(d);}},true);
window.addEventListener('resize',()=>document.querySelectorAll('dialog[open]').forEach(positionDialog));
window.addEventListener('scroll',()=>document.querySelectorAll('dialog[open]').forEach(positionDialog));
$('#help-top').onclick=()=>dialog('help');for(const id of ['notes-top','notes-game'])$('#'+id).onclick=()=>dialog('fidelity');
for(const b of document.querySelectorAll('dialog .close'))b.onclick=()=>b.closest('dialog').close();
$('#start-match').onclick=async()=>{if(loading)return;loading=true;const button=$('#start-match');button.disabled=true;button.textContent='Loading original assets…';
 try{await unlockAudio();await sound.resume();await Promise.all([assetLoad,sound.load(['CHARGE','JUMP','FLATTEN','BIG','SHIELD','BRAKES','SCREAM','SPIT','BUBBLE','MOO','CLACK','BUMPER1','ELEVUP','ELEVDOWN','GLASS','DOOR','FALLING','BOOM','SONG1','SONG2','SONG3','BERTHA_WIN_VOCAL','BESSIE_WIN_VOCAL','WIGGLY_WIN_VOCAL','SHRECK_WIN_VOCAL'])]);scores=[0,0,0,0];round=1;winTarget=+$('#wins').value;hz=+$('#clock').value;difficulty=$('#difficulty').value;startRound();sound.play('BUMPER1');}
 catch(e){console.error(e);button.textContent='Load failed — try again';$('#arena-description').textContent=`Unable to start: ${e.message}. Serve this folder over HTTP using Start Marbles.command.`;}
 finally{loading=false;button.disabled=false;if(mode==='game')button.textContent='Start match';}
};
function startRound(){world=new World({arena:selectedArena,character:selectedCharacter,seed:1996+round*977,difficulty});screen('game');paused=false;keys.clear();pressed.clear();accumulator=0;lastTime=performance.now();$('#overlay').hidden=true;$('#pause').textContent='Pause';$('#pause').disabled=false;$('#round-label').textContent=`${ARENAS[selectedArena]} · Round ${round} · First to ${winTarget}`;$('#attack-label').textContent=ABILITIES[selectedCharacter][0];$('#defense-label').textContent=ABILITIES[selectedCharacter][1];
 $('#scoreboard').innerHTML=world.players.map(p=>`<div class="score-row ${p.slot===0?'you':''}" data-slot="${p.slot}"><img src="assets/portrait${p.id}.png" alt=""><span>${names[p.id]}${p.slot===0?' · YOU':' · CPU'}</span><b class="score">${scores[p.slot]}</b></div>`).join('');
 $('#action-bars').innerHTML=['Charge','Jump',...ABILITIES[selectedCharacter]].map((name,i)=>`<div class="action-meter"><span>${name}<b>${['J','Space','K','L'][i]}</b></span><progress max="1" value="1" aria-label="${name} readiness"></progress></div>`).join('');
 sound.resume();sound.setMusic(4);canvas.focus();updateHUD();renderer.render(world);
}
function input(){const down=code=>keys.has(code)||pressed.has(code);const result={x:(down('ArrowRight')||down('KeyD')?1:0)-(down('ArrowLeft')||down('KeyA')?1:0),y:(down('ArrowDown')||down('KeyS')?1:0)-(down('ArrowUp')||down('KeyW')?1:0),charge:down('KeyJ'),jump:down('Space'),offense:down('KeyK'),defense:down('KeyL')};pressed.clear();return result;}
function updateHUD(){const p=world.players[0];for(const row of document.querySelectorAll('.score-row'))row.classList.toggle('out',!world.players[+row.dataset.slot].alive);const s=p.spec.stats_raw;document.querySelectorAll('.action-meter progress').forEach((e,i)=>e.value=1-p.cool[i]/[s[6],s[10],s[14],s[18]][i]);
 let message=`${names[p.id]}: ${ABILITIES[p.id][0]} [K] · ${ABILITIES[p.id][1]} [L]`;
 if(p.chargeHeld)message='Aiming charge — choose a direction, then release J to launch.';
 if(p.captured)message='Caught in a bubble! Bertha controls your movement until it releases.';
 if(p.falling)message='Falling off the field…';
 if(!p.alive){if(p.second<0)message='You are out. Watch the remaining marbles finish the round.';else if(world.arena===1)message='SECOND CHANCE: use arrows or WASD to move your bumper.';else if(world.arena===5)message='SECOND CHANCE: J toggles the lower elevator pair; K toggles the upper pair.';else message=p.second===0?'SECOND CHANCE: Left / Right or A / D tilts the field.':'SECOND CHANCE: press J to open the trap door.';}
 if(world.nuke)message+=' Sudden danger: the reconstructed nuke has opened the boundaries.';
 $('#status').textContent=message;
}
function overlay(title,copy,label,action){$('#overlay-title').textContent=title;$('#overlay-copy').textContent=copy;$('#overlay-action').textContent=label;overlayAction=action;$('#overlay').hidden=false;$('#overlay-action').focus();}
$('#overlay-action').onclick=()=>overlayAction?.();
function beginRoundEnd(){if(outro)return;outro=new RoundOutro();clearInput();$('#pause').disabled=true;$('#status').textContent=world.winner<0?'Round over — draw.':`${names[world.players[world.winner].id]} wins the round.`;}
function finishRound(){const winner=world.winner;if(winner>=0)scores[winner]++;updateHUD();for(const row of document.querySelectorAll('.score-row'))row.querySelector('.score').textContent=scores[+row.dataset.slot];sound.stopMusic();$('#pause').disabled=true;const champion=winner>=0&&scores[winner]>=winTarget;
 const who=winner>=0?names[world.players[winner].id]:'No one';
 resultState={champion,winnerId:winner>=0?world.players[winner].id:null,started:performance.now(),scores:[...scores],order:winner>=0?[world.players[winner],...world.players.filter(p=>p.slot!==winner)]:[...world.players]};
 screen('result');if(winner>=0)sound.schedule({0:'WIGGLY_WIN_VOCAL',2:'SHRECK_WIN_VOCAL',5:'BERTHA_WIN_VOCAL',8:'BESSIE_WIN_VOCAL'}[world.players[winner].id],champion?1000:2000);$('#result-title').textContent=winner<0?'Draw':`${who} wins the ${champion?'match':'round'}`;$('#result-score').textContent=world.players.map(p=>`${names[p.id]}: ${scores[p.slot]}`).join(' · ');$('#result-continue').textContent=champion?'Choose another match':'Next round';$('#result-continue').onclick=()=>{if(champion)setup();else{round++;startRound();}};$('#result-continue').focus();

}
function clearInput(){keys.clear();pressed.clear();if(world)for(const p of world.players){p.chargeHeld=false;p.prev.charge=false;}}
function pause(){if(mode!=='game'||world?.finished||paused)return;paused=true;clearInput();sound.pause();$('#pause').textContent='Resume';overlay('Paused','Take your time. Your marble will stay exactly where it is.','Resume game',resume);}
function resume(){if(mode!=='game'||world?.finished)return;paused=false;clearInput();accumulator=0;lastTime=performance.now();$('#overlay').hidden=true;$('#pause').textContent='Pause';sound.resume();canvas.focus();}
$('#pause').onclick=()=>paused?resume():pause();
$('#change-setup').onclick=()=>{pause();overlay('End this match?','This match score will be cleared when you start again.','Return to setup',setup);};
$('#mute').onclick=()=>{const on=sound.toggle();$('#mute').textContent=on?'Sound on':'Sound off';$('#mute').setAttribute('aria-pressed',!on);if(on){unlockAudio();syncMusic();}};
window.addEventListener('keydown',e=>{if(document.querySelector('dialog[open]'))return;if(mode==='bio'){if(['Escape','Enter','Space','KeyB'].includes(e.code)&&!e.repeat){e.preventDefault();if(!bioHeld)closeBio();}return;}if(mode==='splash'&&['Enter','Space','Escape'].includes(e.code)){e.preventDefault();screen('title');return;}if(mode==='title'&&(e.target===document.body||e.target.closest('.title-actions'))&&['ArrowUp','ArrowDown','Enter'].includes(e.code)){e.preventDefault();if(e.code==='Enter'){if(!e.repeat)menuButtons[menuIndex].click();}else{highlightMenu((menuIndex+(e.code==='ArrowUp'?-1:1)+menuButtons.length)%menuButtons.length);menuButtons[menuIndex].focus();}return;}if(mode==='setup'){setupKeyboard(e);return;}if(mode!=='game')return;if(['Escape','KeyP'].includes(e.code)){e.preventDefault();if(!e.repeat)paused?resume():pause();return;}if(['BUTTON','SELECT','INPUT','A'].includes(e.target.tagName))return;if(['ArrowUp','ArrowDown','ArrowLeft','ArrowRight','KeyW','KeyA','KeyS','KeyD','Space','KeyJ','KeyK','KeyL'].includes(e.code)&&!paused&&!world.finished){e.preventDefault();keys.add(e.code);if(!e.repeat)pressed.add(e.code);}});
window.addEventListener('keyup',e=>{keys.delete(e.code);if(mode==='bio'&&bioHeld&&e.code==='KeyB')closeBio();});window.addEventListener('blur',pause);document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});
function frame(time){if(mode==='splash')advanceIntro(time);if(ready&&mode==='setup'&&setupStyle==='original')drawSelection($('#selection-art').getContext('2d'),images,setupStep,selectedCharacter,selectedArena,time);if(ready&&mode==='result'&&resultState)drawResult($('#result-art').getContext('2d'),images,resultState,time);const dt=Math.min(150,time-lastTime);lastTime=time;if(mode==='game'&&ready&&world){if(!paused&&!world.finished&&!document.querySelector('dialog[open]')){accumulator+=dt;while(accumulator>=1000/hz&&!world.finished){world.step(input());for(const e of world.events){if(e.type==='sound')sound.play(e.name);if(e.type==='eliminated')sound.setMusic(world.players.filter(p=>p.alive).length);}accumulator-=1000/hz;if(world.finished)beginRoundEnd();}if(!outro)updateHUD();}renderer.render(world);if(outro){const finished=outro.advance(dt,document.hidden||!!document.querySelector('dialog[open]')||!$('#overlay').hidden);const ctx=canvas.getContext('2d');ctx.save();ctx.fillStyle=`rgba(0,0,0,${outro.opacity})`;ctx.fillRect(0,0,canvas.width,canvas.height);ctx.restore();if(finished)finishRound();}}if($('#music-diagnostics')&&$('#fidelity').open){$('#music-diagnostics').textContent=`Screen: ${mode}${mode==='setup'?' / '+setupStep:''}\nAudio: ${sound.context?.state??'awaiting first gesture'}${sound.enabled?'':' (muted)'}\nActive music sources: ${sound.loopNames().join(', ')||'none'}\nRecent tracks: ${sound.history.map(e=>e.track).join(' → ')||'none'}`;}requestAnimationFrame(frame);}requestAnimationFrame(frame);
// Read-only trace export for future original-runtime comparisons; no gameplay shortcuts.
window.marblesTrace=()=>world?.snapshot();
