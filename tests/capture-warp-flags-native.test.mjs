import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import {World} from '../outputs/browser/simulation.mjs';
const f=JSON.parse(fs.readFileSync(new URL('./fixtures/native-capture-warp-flags.json',import.meta.url)));
test('28 original attach, expiry and destructor callbacks retain the shared warp-bit semantics under overlapping captures',()=>{
 for(const c of f.cases){const w=new World({arena:5,character:5}),target=w.players[1],captures=[];
  for(const step of c.steps){let capture=captures[step.index];if(step.action==='attach'){capture=w.capturePlayer(target,0);captures[step.index]=capture;w.updateCaptures([capture]);}
   else if(step.action==='expire'){capture.time=0;w.tick++;w.updateCaptures([capture]);}
   else{capture.removePending=true;w.updateCaptures([capture]);}
   assert.equal((c.baseFlags|(target.captureWarp?128:0))>>>0,step.spriteFlags,`${c.baseFlags}/${step.action}/${step.index}`);
  }
 }
});
