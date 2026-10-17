#!/usr/bin/env python3
"""Execute original405b70 clipped line raster, including negative-diagonal quirk."""
from pathlib import Path
import json,random,hashlib
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.raster_tables();h.w(0x451960,0x4606f0)
rng=random.Random(1996);cases=[]
points=[(0,0,319,239),(100,100,80,120),(80,120,100,100),(10,10,10,10),(0,0,319,0),(319,0,0,0),(0,239,0,0)]
points += [tuple(rng.randrange(-500,800) for _ in range(4)) for n in range(640)]
for endpoints in points:
 h.u.mem_write(0x4606f0,bytes(76800));h.call(0x405b70,[*endpoints,233]);pixels=bytes(h.u.mem_read(0x4606f0,76800));cases.append({'endpoints':endpoints,'destinations':[(239-i//320)*320+i%320 for i,v in enumerate(pixels) if v]})
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
(root/'tests/fixtures/native-line-raster.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print(len(cases))
