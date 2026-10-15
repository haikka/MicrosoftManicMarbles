import {World,Q,MAX_SPEED} from '../outputs/browser/simulation.mjs';
import fs from 'node:fs';
const rows=[];
for(const arena of [1,5,8])for(const character of [0,2,5,8])for(const difficulty of ['easy','normal','hard'])for(const seed of [1996,213,712])for(const mode of ['CPU','scripted']){
 const w=new World({arena,character,difficulty,seed,intro:true});let checks=0,contacts=0,captures=0;
 for(let n=0;n<12000&&!w.finished;n++){
  const input=mode==='CPU'?w.aiInput(w.players[0]):{x:Math.sign(Math.sin(n/37)),y:Math.sign(Math.cos(n/29)),charge:n%80<15,jump:n%60<7,offense:character===2||character===8?n%35<20:n%8===0,defense:n%100<15};
  w.step(input);contacts+=w.events.filter(e=>e.type==='collision').length;
  for(const p of w.players){for(const key of ['x','y','z','vx','vy','vz','radius']){if(!Number.isFinite(p[key]))throw Error(`${arena}/${character}/${difficulty}/${seed}/${mode}: ${key} not finite`);if(['x','y','z'].includes(key)&&!Number.isInteger(p[key]))throw Error(`${key} not integer`);checks++;}for(const value of Object.values(p.pending)){if(!Number.isFinite(value)||!Number.isInteger(value))throw Error('Invalid pending impulse');checks++;}if(p.cool.some(c=>c<0||!Number.isInteger(c)))throw Error('Invalid cooldown');if(p.alive&&!p.falling&&(!Number.isInteger(p.motion.speed)||p.motion.speed<0||(p.motionCapped&&p.motion.speed>MAX_SPEED)))throw Error('3D scalar speed cap violation');for(const value of Object.values(p.motion.dir)){if(!Number.isFinite(value)||!Number.isInteger(value))throw Error('Invalid normalized direction');checks++;}if(p.captured)captures++;}
  for(const shot of w.projectiles){for(const key of ['x','y','z','dx','dy','speed','age','life','angle']){if(!Number.isFinite(shot[key])||!Number.isInteger(shot[key]))throw Error(`Invalid projectile ${shot.kind}/${key}`);checks++;}}
  for(const c of w.captures){if(!Number.isInteger(c.time)||c.time< -1||c.time>90||(!c.removePending&&(!w.players[c.owner]?.alive||!w.players[c.target]?.alive||c.time<0))||(c.removePending&&w.players[c.target]?.captured===c))throw Error('Invalid capture attachment lifecycle');checks++;}
  for(const e of w.passiveEffects){if(!Number.isInteger(e.value)||e.value<0||e.value>(e.type==='screamWave'?0x9000:8)||!Number.isInteger(e.readyTick))throw Error('Invalid passive effect lifecycle');checks++;}
  const ids=[...w.projectiles,...w.captures,...w.passiveEffects].map(o=>o.objectId);if(new Set(ids).size!==ids.length)throw Error('Duplicate live effect identity');
  if(w.door.angle<0||w.door.angle>1)throw Error('Invalid door angle');
 }
 if(!w.finished)throw Error(`Incomplete stress scenario ${arena}/${character}/${difficulty}/${seed}/${mode}`);
 if(w.winner>=0&&(!w.players[w.winner].alive||w.players[w.winner].falling))throw Error('Invalid winner');
 rows.push({arena,character,difficulty,seed,mode,ticks:w.tick,winner:w.winner,checks,contacts,capturedPlayerTicks:captures,nuke:w.nuke});
}
const report={scenarioCount:rows.length,totalChecks:rows.reduce((n,r)=>n+r.checks,0),maxTicks:Math.max(...rows.map(r=>r.ticks)),draws:rows.filter(r=>r.winner<0).length,nukeScenarios:rows.filter(r=>r.nuke).length,rows,note:'Deterministic browser stress tests, not comparison with original runtime.'};fs.writeFileSync('analysis/full_physics_matrix.json',JSON.stringify(report,null,2)+'\n');fs.writeFileSync('outputs/FULL_PHYSICS_MATRIX.json',JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify({...report,rows:undefined}));
