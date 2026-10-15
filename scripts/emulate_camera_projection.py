#!/usr/bin/env python3
"""Execute original camera setup, look-at, mesh projection and final row-copy helpers.

Only allocation is supplied by a hook; all camera/math/projection instructions run.
Mesh rotation is zero. No Windows startup or complete renderer is emulated.
"""
from pathlib import Path
import hashlib,json,random,struct
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
from native_harness import NativeHarness
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();camera=0x200000;mesh=0x201000;raw=0x202000;projected=0x204000
allocations=[]
def allocation(u,a,size,data):
 if a==0x43be10:
  esp=u.reg_read(UC_X86_REG_ESP);allocations.append(h.r(esp+4));u.reg_write(UC_X86_REG_EAX,camera);u.reg_write(UC_X86_REG_EIP,h.r(esp));u.reg_write(UC_X86_REG_ESP,esp+4)
h.u.hook_add(UC_HOOK_CODE,allocation,begin=0x43be10,end=0x43be10)
h.call(0x414760);h.call(0x420940,[camera,0,15*65536,22*65536]);h.call(0x420a70,[camera,0,0,0]);h.call(0x420ba0,[camera]);h.call(0x41c9d0,[camera]);startup=[h.r(camera+i*4) for i in range(30)]
for i,v in enumerate([0,20*65536,19*65536,0,65536,0]):h.w(camera+i*4,v)
h.call(0x420d10,[camera]);h.call(0x420d10,[camera]);h.call(0x41c9d0,[camera]);scene=[h.r(camera+i*4) for i in range(30)];h.call(0x420ba0,[camera]);scene_up=[h.r(camera+24+i*4) for i in range(3)];h.call(0x420c30)
rng=random.Random(4000);points=[[x*65536,y*65536,z*65536] for z in [0,2] for y in [-8,0,8] for x in [-8,0,8]]+[[rng.randrange(-10*65536,10*65536),rng.randrange(-10*65536,10*65536),rng.randrange(-2*65536,5*65536)] for _ in range(96)]
poses=[('scene_initial',scene[:3],scene[3:6],scene[6:9]),('normal_start',[0,20*65536,19*65536],[0,0,0],scene_up)]
for i in range(22):poses.append((f'pose_{i}',[rng.randrange(-2*65536,2*65536),rng.randrange(14*65536,21*65536),rng.randrange(10*65536,20*65536)],[rng.randrange(-2*65536,2*65536),rng.randrange(-2*65536,2*65536),0],scene_up))
h.w(mesh,len(points));h.w(mesh+4,raw);h.w(mesh+8,projected)
for i,p in enumerate(points):
 for j,v in enumerate(p+[65536]):h.w(raw+i*16+j*4,v)
cases=[]
for name,eye,target,up in poses:
 for i,v in enumerate(eye+target+up):h.w(camera+i*4,v)
 h.call(0x41c9d0,[camera]);matrix=[h.r(camera+56+i*4) for i in range(16)];h.call(0x41d210,[mesh]);result=[[h.r(projected+i*16+j*4) for j in range(4)] for i in range(len(points))];cases.append({'name':name,'eye':eye,'target':target,'up':up,'matrix':matrix,'projected':result})
# Identity-camera depths cover LUT boundaries and the slow signed-division path.
depths=[-100*65536,-65536,-65,-1,1,64,65,66,192,193,448,449,576,577,65536,0x5d0040,0x5d0041,0x5d0042,94*65536,100*65536]
identity=bytes(h.u.mem_read(0x44b5a8,64));h.u.mem_write(camera+56,identity);h.w(mesh,1);edge_cases=[]
for depth in depths:
 point=[12345,-23456,depth]
 for j,v in enumerate(point+[65536]):h.w(raw+j*4,v)
 h.call(0x41d210,[mesh]);edge_cases.append({'point':point,'projected':[h.r(projected+j*4) for j in range(4)]})
# The exact DirectDraw path calls41dd40 with a320x240 buffer. A tiny
# equivalent row-copy demonstrates reversal without a Windows surface.
h.u.mem_write(0x206000,bytes(range(12)));h.call(0x41dd40,[0x206000,4,3,0,0,4,3,0x207000,0,0,4,3,0]);copied=list(h.u.mem_read(0x207000,12))
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'startup':startup,'scene':scene,'scene_up_after_matrix':scene_up,'focal':480*65536,'points':points,'cases':cases,'edge_cases':edge_cases,'row_copy':copied,'allocations':allocations}
(root/'analysis/native_camera_projection.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-camera-projection.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print({'poses':len(cases),'vertices':len(points)*len(cases),'row_copy':copied,'normal_matrix':cases[1]['matrix']})
