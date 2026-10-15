#!/usr/bin/env python3
"""Execute original0x415a60 and Pete's real start/hold/release callbacks.

Milk allocation is observed at0x4359c0 and bypassed (flight/contact tested by
separate native fixtures). HUD allocation is supplied and sound is suppressed.
No control/counter/ability flag behavior is substituted.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();actor=0x202000;launches=[];cases=[]
def hook(u,a,size,data):
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x4359c0:launches.append(tick)
 u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+8);u.reg_write(UC_X86_REG_EAX,0)
for a in [0x4359c0,0x42d560]:h.u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
characters=json.loads((root/'analysis/character_tables.json').read_text())
for mode in ['tap','held','rapid-taps','early-repress-held','release-at-ready','held-expired-repress']:
 h.actor(actor,{'species':8,'position':[0,0,0],'direction':[0,0,0],'speed':0});h.w(actor+0x440,0x20b000);h.w(actor+0x4f4,0x20c000)
 for i,v in enumerate(characters[8]['stats_raw']):h.w(actor+0x544+i*4,v)
 rows=[];last=0;launches.clear()
 for tick in range(1,181):
  held={'tap':tick==1,'held':True,'rapid-taps':tick%2==1,'early-repress-held':tick!=2,'release-at-ready':tick not in [72,145],'held-expired-repress':tick!=90}[mode]
  mask=4 if held else 0;h.w(0x20b024,mask);h.w(0x20b038,mask^last);last=mask;h.call(0x415a60,[actor]);rows.append({'tick':tick,'held':held,'counter':h.r(actor+0x584),'active':bool(h.r(actor+0x10)&0x400),'started':tick in launches})
 cases.append({'mode':mode,'launches':list(launches),'rows':rows})
report={'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
(root/'analysis/native_milk_controls.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-milk-controls.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
print([{'mode':c['mode'],'launches':c['launches'],'firstInactive':next((r['tick'] for r in c['rows'] if not r['active']),None)} for c in cases])
