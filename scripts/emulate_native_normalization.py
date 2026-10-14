#!/usr/bin/env python3
"""Execute the original isolated 0x40b580 x86 helper in Unicorn.
No Windows/game startup, imports or OS calls are executed. Requires pefile/unicorn.
"""
from pathlib import Path
import struct,json,hashlib,random
import pefile
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';p=pefile.PE(str(exe));u=Uc(UC_ARCH_X86,UC_MODE_32);base=p.OPTIONAL_HEADER.ImageBase
u.mem_map(base,(p.OPTIONAL_HEADER.SizeOfImage+4095)&~4095);u.mem_write(base,p.get_memory_mapped_image());u.mem_map(0x100000,4096);u.mem_write(0x100000,bytes.fromhex('dbe390'));u.mem_map(0x200000,0x4000)
def call(v):
 u.emu_start(0x100000,0x100002)
 u.mem_write(0x203000,struct.pack('<iii',111,222,333));u.mem_write(0x201000,struct.pack('<IiiiI',0x100010,*v,0x203000));u.reg_write(UC_X86_REG_ESP,0x201000)
 u.emu_start(0x40b580,0x100010,count=1000)
 speed=u.reg_read(UC_X86_REG_EAX);speed=speed if speed<0x80000000 else speed-0x100000000
 return {'input':list(v),'previous':{'x':111,'y':222,'z':333},'speed':speed,'dir':dict(zip(['x','y','z'],struct.unpack('<iii',u.mem_read(0x203000,12))))}
values=[(0,0,0),(1,0,0),(3,0,0),(4,0,0),(5,0,0),(1000,0,0),(10000,0,0),(-10000,0,0),(0,0,-2424),(10000,10000,19005),(29491,0,0),(50000,50000,50000),(0x7fffffff,0,0),(-0x80000000,0,0)]
rng=random.Random(1996);values+=[tuple(rng.randint(-50000,50000) for _ in range(3)) for _ in range(256)]
rows=[call(v) for v in values];report={'entry':'0x40b580','conversion':'0x43bd8c','executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'caseCount':len(rows),'cases':rows,'scope':'Isolated x86 helper emulation; not execution/validation of the original Windows game.'}
(root/'analysis/native_normalization_vectors.json').write_text(json.dumps(report,indent=2)+'\n')
fixtures=root/'tests/fixtures';fixtures.mkdir(exist_ok=True);(fixtures/'native-normalization.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
print('Native x86 fixtures:',len(rows))
