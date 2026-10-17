#!/usr/bin/env python3
"""Actual winner voice Play admission with one DirectSound buffer (42d780).

138d0 and13730 execute unchanged. A fake COM status/play boundary supplies
DSBSTATUS_PLAYING or idle. This does not emulate sound output or buffer loss.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];h=NativeHarness(root/'original/Mmarbles/App/marbles.mmb');desc=0x202000;buffer=0x203000;vtable=0x204000;calls=[];status=0
h.w(desc+8,1);h.w(desc+0x10,buffer);h.w(buffer,vtable);h.w(vtable+0x24,0x210100);h.w(vtable+0x30,0x210200)
def hook(uc,a,size,user):
 sp=uc.reg_read(UC_X86_REG_ESP)
 if a==0x210100:h.w(h.r(sp+8),status);pop=8;calls.append('status')
 else:pop=16;calls.append('play')
 uc.reg_write(UC_X86_REG_EAX,0);uc.reg_write(UC_X86_REG_EIP,h.r(sp));uc.reg_write(UC_X86_REG_ESP,sp+4+pop)
for a in [0x210100,0x210200]:h.u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
rows=[]
for status in [0,1,1,0,1,0]:
 calls=[];r=h.call(0x4138d0,[desc,0]);rows.append({'status':status,'result':bool(r),'calls':calls})
f={'scope':__doc__,'executableSha256':hashlib.sha256((root/'original/Mmarbles/App/marbles.mmb').read_bytes()).hexdigest(),'rows':rows};(root/'tests/fixtures/native-result-voice-buffer.json').write_text(json.dumps(f,separators=(',',':'))+'\n');print(rows)
