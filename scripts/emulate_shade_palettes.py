#!/usr/bin/env python3
"""Execute complete original0x4058a0 shade-table builder for three roster293 palettes.

No behavior hooks. Original0x41e800 nearest-color search executes for all entries.
Compare the complete65x256 tables against an independent integer translation.
"""
from pathlib import Path
import json,hashlib
from native_harness import NativeHarness
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';cases=[]
for arena in [1,5,8]:
 h=NativeHarness(exe);folder=root/f'original/Mmarbles/App/levels/level{arena:02}';path=next(p for p in folder.glob('*.pal') if p.stem.lower()==f'level{arena:02}_293');b=path.read_bytes();palette=[list(b[i:i+3]) for i in range(0,1024,4)];native=b''.join(bytes([c[2],c[1],c[0],0]) for c in palette)
 h.u.mem_write(0x4e1058,native);h.call(0x405880,[b[1024]]);h.call(0x405860,[b[1025]]);offset=h.r(0x44ac64)&255;assert offset==0
 h.reset_fpu();h.w(0x21f000,0x100010);h.w(0x21f004,0x4e1058);h.u.reg_write(UC_X86_REG_ESP,0x21f000);h.u.emu_start(0x4058a0,0x100010,count=500000000);assert h.u.reg_read(UC_X86_REG_EIP)==0x100010,'native builder instruction limit'
 actual=list(h.u.mem_read(0x4c31c0,65*256));expected=[]
 for row in range(65):
  for color in palette:
   if row==0:index=b[1025]
   elif row==63:index=b[1024]
   else:
    rgb=[max(0,min(255,c+row*2-64)) for c in color];index=min(range(256),key=lambda j:sum((a-v)**2 for a,v in zip(palette[j],rgb)))
    if row<32 and index==0:index=b[1025]
   expected.append(index)
 assert actual==expected,[(i,a,e) for i,(a,e) in enumerate(zip(actual,expected)) if a!=e][:10]
 cases.append({'arena':arena,'paletteFile':str(path.relative_to(root)),'paletteSha256':hashlib.sha256(b).hexdigest(),'palette':palette,'white':b[1024],'black':b[1025],'table':actual,'tableSha256':hashlib.sha256(bytes(actual)).hexdigest()});print('verified arena',arena,65*256,'entries',flush=True)
report={'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
for name in ['analysis/native_shade_palettes.json']:(root/name).write_text(json.dumps(report,separators=(',',':'))+'\n')
