// Compare an explicit original-execution trace without modifying canonical fixtures.
import fs from 'node:fs';import crypto from 'node:crypto';import {isDeepStrictEqual} from 'node:util';import {World} from '../outputs/browser/simulation.mjs';
const args=process.argv.slice(2).filter(arg=>arg!=='--native-controls'),nativeControls=process.argv.includes('--native-controls'),path=args[0];if(!path)throw Error('Usage: node scripts/compare_native_scene.mjs TRACE.json [REPORT.json] [--native-controls]');
const bytes=fs.readFileSync(path),fixture=JSON.parse(bytes),scenes=[];let checks=0,warpedSamples=0;
for(const c of fixture.arenas){const world=new World({arena:c.arena,character:c.character,intro:true,seed:c.initialSeed,roundCount:c.roundCount??0,keyboardAssistance:!nativeControls});let updates=0;
 const equal=(field,a,b,tick)=>{checks++;if(!isDeepStrictEqual(a,b))throw Error(JSON.stringify({arena:c.arena,character:c.character,tick,field,actual:a,expected:b}));};
 equal('initialSeed',world.seed,c.seed,0);
 for(const r of c.rows){const mask=r.humanMask??0;world.step({x:(mask&0x800?1:0)-(mask&0x400?1:0),y:(mask&0x200?1:0)-(mask&0x100?1:0),charge:!!(mask&1),jump:!!(mask&2),offense:!!(mask&4),defense:!!(mask&32)});
  equal('seed',world.seed,r.seed,r.tick);for(const key of ['eye','target','matrix'])equal(`camera.${key}`,world.camera[key],r.camera[key],r.tick);
  for(const [slot,p] of world.players.entries()){const a=r.actors[slot];if(!a){equal(`slot${slot}.alive`,p.alive,false,r.tick);continue;}
   for(const [key,actual,expected] of [['position',[p.x,p.y,p.z],a.position],['direction',Object.values(p.motion.dir),a.direction],['speed',p.motion.speed,a.speed],['velocity',[p.vx,p.vy,p.vz],a.velocity],['pending',Object.values(p.pending),a.pending],['temporary',(p.fallKind==='nuke'?p.nukeMotion?.temporary:p.falling?p.fallMotion?.temporary:null)??Object.values(p.lastTemporary??{x:0,y:0,z:0}),a.temporary],['cool',p.cool,a.cool],['floor',p.forcedFloor??p.surfaceFloor??0,a.floor],['heading',p.heading,a.heading],['projected',p.cameraVertex,a.projected],['navigation',Object.fromEntries(Object.keys(a.navigation).map(k=>[k,p.ai.navigation[k]])),a.navigation]])equal(`slot${slot}.${key}`,actual,expected,r.tick);
   if(a.active!==undefined)equal(`slot${slot}.targetLock`,!!p.aimLocked,!!(a.active&0x20000),r.tick);
   if(a.spriteFlags!==undefined){equal(`slot${slot}.captureWarp`,!!p.captureWarp,!!(a.spriteFlags&128),r.tick);if(a.spriteFlags&128)warpedSamples++;}
  }updates++;
 }scenes.push({arena:c.arena,character:c.character,updates,roundCount:c.roundCount??0,initialSeed:c.initialSeed});
}
const report={scope:'Finite original-execution trace comparison; does not establish arbitrary-game equivalence.',executableSha256:fixture.executable_sha256,traceSha256:crypto.createHash('sha256').update(bytes).digest('hex'),configuration:fixture.configuration,keyboardAssistance:!nativeControls,warpedSamples,checks,updates:scenes.reduce((n,c)=>n+c.updates,0),scenes};if(args[1])fs.writeFileSync(args[1],JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report));
