"""Replay recorded native draw nodes with their actual indexed bitmap bank.

Geometry/state are supplied from an original-execution trace. The unmodified
original traversal and raster callbacks execute; this is not a manager run.
"""
from pathlib import Path
import json,zlib,base64
from native_harness import NativeHarness
class SceneNodeReplay:
 def __init__(self,root,scene,bank):
  self.h=NativeHarness(root/'original/Mmarbles/App/marbles.mmb');h=self.h;h.trig();h.raster_tables();h.w(0x451960,0x4606f0);h.u.mem_map(0x300000,0x20000);h.u.mem_map(0x9000000,0x400000)
  for i,path in enumerate(scene['bitmapFiles']):
   key=f"{scene['arena']}/"+path.split('\\')[-1].lower();source=zlib.decompress(base64.b64decode(bank['bitmaps'][key]['indicesZlibBase64']));assert len(source)<=0x40000;h.u.mem_write(0x9000000+i*0x40000,source)
  shade=next(c for c in json.loads((root/'analysis/native_shade_palettes.json').read_text())['cases'] if c['arena']==scene['arena']);h.u.mem_write(0x4c31c0,bytes(shade['table']))
 def render(self,nodes,tick=0,nuke=None):
  h=self.h;h.w(0x44b5a0,tick)
  if nuke:
   h.u.mem_write(0x4bdc00,bytes(nuke['colors']))
   for i,point in enumerate(nuke['projected']):
    for j,value in enumerate(point):h.w(0x31f000+i*16+j*4,value)
  for i,n in enumerate(nodes):
   a=0x300000+i*0x78;h.u.mem_write(a,b'\0'*0x78)
   for off,value in {0:a+0x78 if i+1<len(nodes) else 0,8:n['priority'],0xc:n['scale'][0],0x10:n['scale'][1],0x14:n['source'] if 0x4bdc00<=n['source']<0x4bdc22 else n['source']-0x3000000+0x9000000,0x68:n['strideLog2'],0x6c:int(n['callback'],16),0x70:n['flags'],0x74:n['brightness']}.items():h.w(a+off,value)
   if n['callback']=='0x435f50':
    assert nuke is not None;h.w(a+0xc,0x31f000)
   for field,offset in [('uv',0x18),('quad',0x38)]:
    for j,p in enumerate(n[field]):
     for k,v in enumerate(p):h.w(a+offset+j*8+k*4,v)
  h.w(0x479f48,0x300000 if nodes else 0);h.u.mem_write(0x4606f0,b'\0'*76800);h.call(0x423b90);return bytes(h.u.mem_read(0x4606f0,76800))
