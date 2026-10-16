#!/usr/bin/env python3
"""Original fixed-point quad primitives on actual scene nodes and clipped synthetic geometry.

Calls 407010/407ef0/408e10 directly, with original reciprocal/shade tables and
native-converted bitmap buffers. Full framebuffer outputs are retained.
"""
from pathlib import Path
import json,base64,zlib,hashlib,struct
from native_harness import NativeHarness
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.raster_tables();h.u.mem_map(0x9000000,0x40000);bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text());frames=json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text());shades=json.loads((root/'analysis/native_shade_palettes.json').read_text());cases=[];texture=0x9000000;uvptr=0x200000;quadptr=0x201000;background=bytes((i*37+29)%256 for i in range(76800));integer=list(struct.unpack('<2048i',h.u.mem_read(0x4deb30,8192)));floats=list(struct.unpack('<2048f',h.u.mem_read(0x4c72d0,8192)))
def run(arena,mode,source,quad,uv,stride,offset=0,brightness=48,label=''):
 shade=next(c for c in shades['cases'] if c['arena']==arena);h.u.mem_write(0x4c31c0,bytes(shade['table']));h.u.mem_write(texture,b'\0'*0x40000);h.u.mem_write(texture,source);h.u.mem_write(0x4606f0,background);h.w(0x44ac60,stride)
 for i,(p,t) in enumerate(zip(quad,uv)):
  for j in range(2):h.w(uvptr+i*8+j*4,t[j]);h.w(quadptr+i*8+j*4,p[j])
 args=[texture+offset,uvptr,quadptr]+([brightness] if mode=='mask' else []);entry={'transparent':0x407010,'opaque':0x407ef0,'mask':0x408e10}[mode];h.reset_fpu();h.w(0x21f000,0x100010)
 for i,value in enumerate(args):h.w(0x21f004+i*4,value)
 h.u.reg_write(UC_X86_REG_ESP,0x21f000);h.u.emu_start(entry,0x100010,count=10000000);assert h.u.reg_read(UC_X86_REG_EIP)==0x100010;actual=bytes(h.u.mem_read(0x4606f0,76800));cases.append({'label':label,'arena':arena,'mode':mode,'quad':quad,'uv':uv,'strideLog2':stride,'offset':offset,'brightness':brightness,'sourceBitmap':None,'outputSha256':hashlib.sha256(actual).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(actual,9)).decode()})
for frame in frames['cases']:
 for i,node in enumerate(frame['drawList']):
  mode={'0x41a440':'transparent','0x41a500':'opaque','0x41a530':'mask','0x43a570':'opaque'}.get(node['callback'])
  if not mode or node['flags']&0x80000000 or not node['sourceBitmap']:continue
  source=zlib.decompress(base64.b64decode(bank['bitmaps'][node['sourceBitmap']]['indicesZlibBase64']));run(frame['arena'],mode,source,node['quad'],node['uv'],node['strideLog2'],node['sourceOffset'],node['brightness'],f"scene-{frame['arena']}-node-{i}");cases[-1]['sourceBitmap']=node['sourceBitmap']
source=bytes(0 if (x*3+y*5)%7==0 else 1+(x+y)%254 for y in range(64) for x in range(64));uv=[[0,0],[63<<16,0],[63<<16,63<<16],[0,63<<16]]
quads=[[[12,12],[120,12],[120,110],[12,110]],[[20,10],[100,28],[132,140],[42,112]],[[100,12],[20,28],[2,140],[112,112]],[[-30,-40],[90,-20],[120,70],[-10,110]],[[280,200],[350,180],[370,280],[260,260]],[[40,20],[40,20],[120,100],[30,100]],[[0,0],[319,0],[319,239],[0,239]],[[20,10],[40,50],[100,180],[120,210]],[[5,5],[6,5],[6,6],[5,6]],[[20,20],[20,20],[20,20],[20,20]]]
for j,quad in enumerate(quads):
 for k in range(4):
  rotated=quad[k:]+quad[:k]
  for mode in ['transparent','opaque','mask']:run([1,5,8][j%3],mode,source,rotated,uv,6,label=f'synthetic-{j}-rotation-{k}')
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'background':'(i*37+29)%256','syntheticSource':'zero when (x*3+y*5)%7==0 else 1+(x+y)%254','integerReciprocals':integer,'floatReciprocals':floats,'cases':cases};(root/'tests/fixtures/native-quad-rasters.json').write_text(json.dumps(report,separators=(',',':'))+'\n');(root/'analysis/native_quad_rasters.json').write_text(json.dumps({**{k:v for k,v in report.items() if k not in ['cases','integerReciprocals','floatReciprocals']},'caseCount':len(cases),'realNodeCount':sum(c['sourceBitmap'] is not None for c in cases)},indent=2)+'\n');print({'rasters':len(cases),'realNodes':sum(c['sourceBitmap'] is not None for c in cases)})
