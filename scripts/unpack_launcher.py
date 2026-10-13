#!/usr/bin/env python3
"""Decode Microsoft's SZDD LZSS stream; no execution."""
from pathlib import Path
import struct
root=Path(__file__).resolve().parents[1];b=(root/'original/Mmarbles/setup/MARBLES.EX_').read_bytes()
assert b[:8]==b'SZDD\x88\xf0\x273' and b[8]==65
expected=struct.unpack_from('<I',b,10)[0];window=bytearray(b' '*4096);pos=4096-16;src=14;out=bytearray()
while len(out)<expected:
 flags=b[src];src+=1
 for bit in range(8):
  if len(out)>=expected:break
  if flags&(1<<bit):
   c=b[src];src+=1;out.append(c);window[pos]=c;pos=(pos+1)&4095
  else:
   lo,hi=b[src:src+2];src+=2;off=lo|((hi&240)<<4);n=(hi&15)+3
   for k in range(n):
    c=window[(off+k)&4095];out.append(c);window[pos]=c;pos=(pos+1)&4095
assert len(out)==expected
(root/'assets/launcher').mkdir(exist_ok=True);(root/'assets/launcher/MARBLES.EXE').write_bytes(out)
print(len(out),'bytes decoded')
