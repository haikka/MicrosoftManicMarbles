#!/usr/bin/env python3
"""Execute420f50/4284f0 tilted floor and421930 hinged-door callbacks and rasters.

Only sound dispatch is supplied; native trig, transforms, projection, binding,
lighting metadata, draw-list insertion and opaque raster instructions execute.
This is a controlled arena-only helper experiment, not a Windows runtime trace.
"""
from pathlib import Path
import base64,hashlib,json,zlib
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb'
h=NativeHarness(exe);h.trig();h.raster_tables();h.u.mem_map(0x300000,0x10000);h.u.mem_map(0x9000000,0x40000)
scene=next(c for c in json.loads((root/'tests/fixtures/native-scene-render-frames.json').read_text())['cases'] if c['arena']==8)
floor=next(o for o in scene['initialObjects'] if o.get('mesh') and len(o['mesh']['vertices'])==81);door=next(o for o in scene['initialObjects'] if o['type']==32769)
bank=json.loads((root/'tests/fixtures/native-scene-render-bitmaps.json').read_text())['bitmaps']['8/playfield08.bmp'];h.u.mem_write(0x9000000,zlib.decompress(base64.b64decode(bank['indicesZlibBase64'])))
actor=0x202000;transform=0x204000;raw=0x205000;projected=0x206000;floor_object=0x300000;floor_transform=0x207000;floor_raw=0x208000;floor_projected=0x209000;camera=0x20b000
h.w(0x4f70b0,floor_object);h.w(0x4e0b3c,camera);h.w(camera+40,0x1e00000);h.call(0x420c30)
voices=[]
def sound(u,a,size,data):
 sp=u.reg_read(UC_X86_REG_ESP);voices.append(h.r(sp+4));u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+8)
h.u.hook_add(UC_HOOK_CODE,sound,begin=0x42d560,end=0x42d560)
def write_mesh(address,raw_address,projected_address,vertices):
 h.u.mem_write(address,b'\0'*0x100);h.w(address,len(vertices));h.w(address+4,raw_address);h.w(address+8,projected_address)
 for i,v in enumerate(vertices):
  for j,x in enumerate(v):h.w(raw_address+i*16+j*4,x)
def write_node(address,node):
 for off,value in {8:node['priority'],0x14:0x9000000+node['sourceOffset'],0x68:node['strideLog2'],0x6c:int(node['callback'],16),0x70:node['flags']&0x7fffffff}.items():h.w(address+off,value)
 for j,uv in enumerate(node['uv']):
  for k,value in enumerate(uv):h.w(address+0x18+j*8+k*4,value)
 h.call(0x4235f0,[address,0x479f48])
def values(address,count,width=4):return [[h.r(address+i*width*4+j*4) for j in range(width)] for i in range(count)]
def capture_nodes():
 return [{'quad':values(a+0x38,4,2),'flags':h.r(a+0x70)&0xffffffff,'vertexBrightness':[h.r(a+0x58+i*4) for i in range(4)]} for a in [floor_object+0x50+i*0x78 for i in range(64)]+[actor+0x50,actor+0xc8]]
camera_cases=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text())['cases']
matrices=[scene['camera']['matrix'],camera_cases[0]['matrix'],camera_cases[-1]['matrix']]
profiles=[(1,a,0) for a in [0,1,0x1bffff,0x1c0000,0x1c0001,0x230000,0x380000,0x3a0000]]+[(2,0x3b0000,n) for n in [0,119,120]]+[(-1,a,0) for a in [0,1,0x20000,0x230000,0x3b0000]]
cases=[]
for camera_index,matrix in enumerate(matrices):
 for tilt in [-0xa0000,0,0xa0000]:
  for state,angle,hold in profiles:
   h.u.mem_write(floor_object,b'\0'*0x7600);h.u.mem_write(actor,b'\0'*0x150);h.w(0x479f48,0);h.w(0x479f4c,0)
   write_mesh(floor_transform,floor_raw,floor_projected,floor['mesh']['vertices']);write_mesh(transform,raw,projected,door['mesh']['vertices']);h.w(floor_object+0x24,floor_transform);h.w(actor+0x24,transform);h.w(floor_object+0x758c,9);h.w(floor_object+0x7590,8);h.w(floor_object+0xc,0x10000000)
   for i in range(64):write_node(floor_object+0x50+i*0x78,next(n for n in scene['drawList'] if n['address']==floor['address']+0x50+i*0x78))
   for i in range(2):write_node(actor+0x50+i*0x78,next(n for n in scene['drawList'] if n['address']==door['address']+0x50+i*0x78))
   for i,value in enumerate(matrix):h.w(camera+56+i*4,value)
   h.w(0x4ed000,1);h.call(0x4284f0,[tilt]);h.w(actor+0x10,state);h.w(actor+0x148,angle);h.w(actor+0x3c,hold);voices.clear();h.call(0x420f50,[floor_object]);h.call(0x421930,[actor])
   row={'cameraIndex':camera_index,'tilt':tilt,'before':{'state':state,'angle':angle,'hold':hold},'after':{'state':h.r(actor+0x10),'angle':h.r(actor+0x148),'hold':h.r(actor+0x3c)},'vertices':values(raw,8),'projected':values(projected,8),'floorProjected':values(floor_projected,81),'nodes':capture_nodes(),'soundIds':list(voices)}
   if (state,angle,hold) in [(1,0,0),(1,0x230000,0),(-1,0x3b0000,0),(2,0x3b0000,120)]:
    h.u.mem_write(0x4606f0,b'\0'*76800);h.call(0x423b90);pixels=bytes(h.u.mem_read(0x4606f0,76800));row['raster']={'indexSha256':hashlib.sha256(pixels).hexdigest(),'outputZlibBase64':base64.b64encode(zlib.compress(pixels,9)).decode()}
   cases.append(row)
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cameraMatrices':matrices,'cases':cases}
for path in ['analysis/native_trap_arena.json','tests/fixtures/native-trap-arena.json']:(root/path).write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'callbacks':len(cases),'rasters':sum('raster' in c for c in cases)})
