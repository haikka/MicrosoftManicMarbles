#!/usr/bin/env python3
"""Record native callback dispatch and math literals for projectile fidelity work.
Requires pefile and capstone, used by the existing optional binary-analysis setup.
"""
from pathlib import Path
import json,struct,hashlib
import pefile
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
root=Path(__file__).resolve().parents[1]
exe=root/'original/Mmarbles/App/marbles.mmb';pe=pefile.PE(str(exe));base=pe.OPTIONAL_HEADER.ImageBase
md=Cs(CS_ARCH_X86,CS_MODE_32)
def read(va,n):return pe.get_data(va-base,n)
def integer(va):return struct.unpack('<I',read(va,4))[0]
def resolve(va):
 b=read(va,5)
 return va+5+struct.unpack('<i',b[1:])[0] if b[0]==0xe9 else va
rows=[]
for species in [0,2,5,8]:
 rows.append({'species':species,'offense_start':hex(resolve(integer(0x44bbe8+species*48))), 'offense_hold':hex(resolve(integer(0x44bbec+species*48))),'offense_release':hex(resolve(integer(0x44bbf0+species*48)))})
assert [r['offense_start'] for r in rows]==['0x4184e0','0x4170d0','0x418c50','0x418080']
functions=[]
for va,size in [(0x40b580,320),(0x43bd8c,48),(0x4155b0,360),(0x427d40,100),(0x40cb00,240),(0x40d730,400),(0x417ee0,100),(0x417f70,170),(0x432eb0,440),(0x433060,96),(0x439140,160),(0x4235f0,176),(0x414a00,96),(0x415e20,100),(0x417510,96),(0x427d40,100),(0x422490,270),(0x421e40,650),(0x418be0,110),(0x418b40,150),(0x418c50,128),(0x4330c0,700),(0x4353b0,750),(0x433860,240),(0x4325a0,256),(0x4169b0,256),(0x43b610,80),(0x40aef0,220),(0x41d6e0,64)]:
 code=read(va,size)
 functions.append({'address':hex(va),'window_bytes':size,'sha256':hashlib.sha256(code).hexdigest(),'instructions':[{'va':hex(i.address),'op':i.mnemonic,'args':i.op_str} for i in md.disasm(code,va)]})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'callbacks':rows,'math_literals':{hex(va):struct.unpack('<d',read(va,8))[0] for va in [0x4490d0,0x4490d8,0x449038]},'instruction_windows':functions,'note':'Instruction windows may include bytes after a return; semantic interpretation is in docs/PROJECTILE_FIDELITY.md.'}
(root/'analysis/projectile_source_evidence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'callbacks':rows,'math_literals':report['math_literals']}))
