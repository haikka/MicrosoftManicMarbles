#!/usr/bin/env python3
"""Execute original0x405770 palette conversion; DirectDraw COM methods are sinks.

Captures SetEntries start/count/RGB without a Windows surface. Flags bytes are
not compared because this helper does not initialize them. Other entries in
an existing palette are not passed to SetEntries and therefore remain intact.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.w(0x44d390,0x200000);h.w(0x200000,0x200100);h.w(0x20017c,0x100020);h.w(0x44d39c,0x200200);h.w(0x200200,0x200300);h.w(0x200318,0x100030);h.u.mem_write(0x100020,bytes.fromhex('31c0c20800'));h.u.mem_write(0x100030,bytes.fromhex('31c0c21400'));calls=[]
def capture(u,a,size,data):
 sp=u.reg_read(UC_X86_REG_ESP);start=h.r(sp+12);count=h.r(sp+16);data=bytes(u.mem_read(h.r(sp+20),count*4));calls.append({'start':start,'count':count,'rgb':[list(data[i*4:i*4+3]) for i in range(count)]})
h.u.hook_add(UC_HOOK_CODE,capture,begin=0x100030,end=0x100030);cases=[]
for species,name in [(0,'wigglyVictory.bmp'),(2,'shreckVictory.bmp'),(5,'burpVictory.bmp'),(8,'bessieVictory.bmp')]:
 b=(root/'original/Mmarbles/App/marbles'/name).read_bytes();source=b[54:1078];h.u.mem_write(0x204000,source);expected=[[source[i*4+2],source[i*4+1],source[i*4]] for i in range(128)]
 for base in [0,128]:
  calls.clear();h.call(0x405770,[base,128,0x204000]);assert len(calls)==1 and calls[0]=={'start':base,'count':128,'rgb':expected};cases.append({'species':species,'base':base,'setEntries':calls[0]})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_winner_palette.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-winner-palette.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'nativePaletteCalls':len(cases),'rgbEntriesChecked':len(cases)*128})
