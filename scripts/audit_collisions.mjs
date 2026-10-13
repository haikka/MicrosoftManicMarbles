// Reproduce browser collision regressions against the retained pre-fix Git tag.
import fs from 'node:fs';
import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import * as current from '../outputs/browser/simulation.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const source=execFileSync('git',['show','v0.7.3:outputs/browser/simulation.mjs'],{cwd:root,encoding:'utf8'}).replace("import tables from './tables.mjs';",'const tables='+fs.readFileSync(path.join(root,'outputs/browser/assets/tables.json'),'utf8')+';');
const before=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
function run({World,Q,MAX_SPEED}){
 const neutral={x:0,y:0,charge:false,jump:false,offense:false,defense:false};
 const fixture=()=>{const w=new World({arena:8});w.aiInput=()=>({...neutral});w.players.forEach((p,i)=>{p.x=(-5+i*3)*Q;p.y=5*Q;p.z=0;});return w;};
 let w=fixture(),p=w.players[0];p.x=p.y=-3*Q;p.vx=MAX_SPEED*3;const x=p.x;w.step(neutral);const displacement=(p.x-x)/Q;
 w=fixture();p=w.players[0];p.x=8*Q-p.radius+5000;p.vx=-10000;w.boundary(p);const inwardAfter=p.vx;
 w=fixture();const [a,b]=w.players;a.x=8*Q-a.radius-100;a.y=3*Q;b.x=a.x-Q/2;b.y=a.y;b.vx=10000;w.step(neutral);
 return {incomingImpulseDisplacement:displacement,configuredSpeedCap:MAX_SPEED/Q,inwardVelocityAfterWallCorrection:inwardAfter,wallPenetrationAfterContact:Math.max(0,a.x-(8*Q-a.radius))/Q};
}
const report={baselineTag:'v0.7.3',before:run(before),after:run(current),note:'Browser regression fixtures; not original Windows-runtime measurements.'};
fs.mkdirSync(path.join(root,'analysis'),{recursive:true});fs.writeFileSync(path.join(root,'analysis/collision_audit.json'),JSON.stringify(report,null,2)+'\n');fs.writeFileSync(path.join(root,'outputs/COLLISION_AUDIT.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
