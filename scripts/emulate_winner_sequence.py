#!/usr/bin/env python3
"""Original winner player/camera sequence through rise, placement, RLE animation and hold.

Executes0x416640/0x416530/0x416290/0x416220/0x4161f0, primary animation,
projection and winner camera. Supplies the original external bitmap bytes at
file-load boundary, allocator and a controlled CRT clock. Depth-list writes,
auxiliary sprites, celebration particles and DirectDraw palette calls are
bypassed. No Windows startup; no substituted winner movement/rectangle writes.
"""
from pathlib import Path
import json,hashlib,struct
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.trig();h.u.mem_map(0x300000,0x100000);camera=json.loads((root/'tests/fixtures/native-camera-projection.json').read_text());characters=json.loads((root/'analysis/character_tables.json').read_text());actor=0x202000;controller=0x206000;camera_ptr=0x20b000;heap=0x300000;now=0;bitmap=b'';loads=[];palettes=[]
skip={0x423b00:8,0x4239a0:8,0x430b30:4,0x405770:12,0x41a2a0:8}
def finish(u,sp,pop,value=0):u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
def hook(u,a,size,data):
 global heap
 if a not in [0x43be10,0x43bdc0,0x41e2f0,0x42ab30,*skip]:return
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x43be10:
  n=h.r(sp+4);ptr=heap;heap+=(n+15)&~15;assert heap<0x330000;u.mem_write(ptr,b'\0'*n);finish(u,sp,0,ptr)
 elif a==0x43bdc0:finish(u,sp,0,now)
 elif a==0x41e2f0:
  bmi=h.r(sp+12);palette=h.r(sp+16);u.mem_write(bmi,bitmap[14:54]);u.mem_write(palette,bitmap[54:1078]);offset=struct.unpack_from('<I',bitmap,10)[0];u.mem_write(0x340000,bitmap[offset:]);loads.append({'clock':now,'path_pointer':h.r(sp+4)});finish(u,sp,16,0x340000)
 elif a==0x42ab30:
  if h.r(sp+4)!=actor+0x50:finish(u,sp,8)
 elif a in skip:
  if a==0x405770:palettes.append({'clock':now,'start':h.r(sp+4),'count':h.r(sp+8)})
  finish(u,sp,skip[a],100 if a==0x423b00 else 0)
h.u.hook_add(UC_HOOK_CODE,hook);h.w(0x4e0b3c,camera_ptr);h.w(camera_ptr+40,camera['focal']);h.call(0x420c30);h.call(0x42d980,[1,0xdc000,0x68000,0x140000,0x130000,0x50000,0x43333])
def resolve(p):
 for _ in range(8):
  if h.u.mem_read(p,1)!=b'\xe9':return p
  p=(p+5+h.r(p+1))&0xffffffff
 raise RuntimeError('thunk loop')
names={0x416640:'rise',0x416530:'depart',0x416290:'place',0x416220:'animation',0x4161f0:'hold'};cases=[]
specimens=[(0,'wigglyVictory.bmp'),(2,'shreckVictory.bmp'),(5,'burpVictory.bmp'),(8,'bessieVictory.bmp')]
tracked=json.loads((root/'tests/fixtures/native-camera-tracking.json').read_text())['cases'][10]['steps'][5]['result']
runs=[(mode,species,file,'default') for mode in ['follow','handoff'] for species,file in specimens]+[('handoff',species,file,'edge') for species,file in specimens]+[('handoff',2,'shreckVictory.bmp','stale')]
for mode,species,file,scenario in runs:
 initial_position=[2*65536,-3*65536,0] if scenario!='edge' else [-7*65536,7*65536,4*65536];mesh_width=0xe666 if scenario!='edge' else {0:0x11999,2:0x15999,5:0xe666,8:0xe666}[species];initial_phase=0 if scenario!='edge' else (50*65536 if species==0 else 0x78000);pose=camera['cases'][1] if scenario!='edge' else tracked
 bitmap=(root/'original/Mmarbles/App/marbles'/file).read_bytes();heap=0x300000;loads.clear();palettes.clear();h.u.mem_write(controller,b'\0'*0x100);h.w(controller+0x1c,0x42dc50 if mode=='follow' else 0x42e1e0);h.w(0x4bdc38,0);h.w(0x4bdbb8,0);h.w(0x4bdbe8,0);h.w(0x4bdbd4,0)
 for i,v in enumerate(pose['eye']+pose['target']+pose['up']):h.w(camera_ptr+i*4,v)
 for i,v in enumerate(pose['matrix']):h.w(camera_ptr+56+i*4,v)
 h.actor(actor,{'species':species,'flags':characters[species]['stats_raw'][0],'diameter':0xcf5c,'position':initial_position,'direction':[0,0,0],'speed':0});h.w(actor+0x1c,0x416640 if mode=='follow' else h.r(0x44badc+species*28));h.w(actor+0xe0,0x44d428);h.w(actor+0x800,10);h.w(actor+0x804,0x209000);h.w(actor+0x808,0x20a000);h.u.mem_write(0x209000,b'\0'*160)
 for j in range(10):h.w(0x20900c+j*16,65536)
 h.w(0x209010,mesh_width);h.w(actor+0xcc,initial_phase);initial_sprite_flags=4 if scenario!='edge' else 0xc4;h.w(actor+0xc0,initial_sprite_flags)
 for j,v in enumerate(characters[species]['stats_raw']):h.w(actor+0x544+j*4,v)
 for j in range(4):h.w(0x4e0fe0+j*4,actor if j==0 else 0)
 h.call(0x41d210,[actor+0x800]);initial_projected=[h.r(0x20a000+j*4) for j in range(4)]
 if scenario=='stale':
  initial_projected=[40*65536,35*65536,2*65536,65536]
  for j,v in enumerate(initial_projected):h.w(0x20a000+j*4,v)
 rows=[];initial_tick=0 if mode=='follow' else 240;h.w(0x456728,0);frame_offsets=[h.r(0x44d428+j*4) for j in range(12)]
 for elapsed_tick in range(1000):
  tick=initial_tick+elapsed_tick
  now=5000+(elapsed_tick*1000)//36;h.w(0x44b5a0,tick);h.call(h.r(controller+0x1c),[controller]);stage=names[resolve(h.r(actor+0x1c))];h.call(h.r(actor+0x1c),[actor]);rows.append({'tick':tick,'clock':now,'stage':stage,'nextStage':names[resolve(h.r(actor+0x1c))],'z':h.r(actor+0x814),'quad':[[h.r(actor+0x88+j*8),h.r(actor+0x8c+j*8)] for j in range(4)],'phase':h.r(actor+0xcc),'spriteFlags':h.r(actor+0xc0)&0xffffffff,'step':h.r(actor+0xc8),'visibleRollingFrame':frame_offsets.index(h.r(actor+0x64)) if h.r(actor+0x64) in frame_offsets else None,'rollingFrame':h.r(actor+0x444)+(h.r(actor+0xcc)>>16) if stage in ['rise','depart','place'] else None,'camera':{'eye':[h.r(camera_ptr+j*4) for j in range(3)],'target':[h.r(camera_ptr+12+j*4) for j in range(3)],'matrix':[h.r(camera_ptr+56+j*4) for j in range(16)]},'cameraFrozen':resolve(h.r(controller+0x1c))==0x42dbb0,'animationIndex':h.r(actor+0xcc),'screenPosition':[h.r(actor+0x5c),h.r(actor+0x60)],'decoded_sha256':hashlib.sha256(bytes(h.u.mem_read(h.r(actor+0x4f0),112*112))).hexdigest() if h.r(actor+0x4f0) else None,'lastClock':h.r(actor+0xd4),'finished':bool(h.r(0x4bdbd4))})
  if h.r(0x4bdbd4):break
 else:raise RuntimeError('winner did not finish')
 cases.append({'mode':mode,'scenario':scenario,'initialCamera':pose,'initialPhase':initial_phase,'initialSpriteFlags':initial_sprite_flags,'meshDiameter':mesh_width,'initialTick':initial_tick,'species':species,'file':file,'initialPosition':initial_position,'initialProjected':initial_projected,'loads':list(loads),'paletteCalls':list(palettes),'rows':rows})
report={'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'scope':__doc__,'cases':cases};(root/'analysis/native_winner_sequence.json').write_text(json.dumps(report,indent=2)+'\n');(root/'tests/fixtures/native-winner-sequence.json').write_text(json.dumps(report,separators=(',',':'))+'\n');print([{'species':c['species'],'updates':len(c['rows']),'stages':{s:sum(r['stage']==s for r in c['rows']) for s in names.values()},'palette':c['paletteCalls']} for c in cases])
