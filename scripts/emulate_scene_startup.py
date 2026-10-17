#!/usr/bin/env python3
"""Original three arena constructors with supplied asset-load/platform boundaries.

Executes actual player/camera/playfield/hazard constructors, list insertion and
AI initialization and configurable global input/list updates per roster/arena.
Default240-update neutral runs preserve the opening fixture; --input scripted
polls the actual native keyboard branch through a GetAsyncKeyState shim. Real RNG
and sprite/mesh projection execute. Optional --render-tick runs actual raster
callbacks with a supplied original-index bitmap bank; no Windows runtime.
"""
from pathlib import Path
import json,hashlib,zlib,base64,argparse
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ESP,UC_X86_REG_EIP
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';cases=[]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ticks',type=int,default=240)
parser.add_argument('--arena',type=int,choices=[1,5,8])
parser.add_argument('--character',type=int,choices=[0,2,5,8])
parser.add_argument('--seed',type=int,default=1996)
parser.add_argument('--input',choices=['neutral','scripted','mixed'],default='neutral')
parser.add_argument('--output',type=Path)
parser.add_argument('--trace-effects',action='store_true')
parser.add_argument('--draw-list',action='store_true',help='Execute original draw-list insertion/reprioritization/removal and record its nodes')
parser.add_argument('--render-tick',type=int,help='Render one original draw-list frame; requires --draw-list, --bitmap-bank, --arena and --character')
parser.add_argument('--bitmap-bank',type=Path)
parser.add_argument('--render-ticks',help='Comma-separated original raster sample ticks')
parser.add_argument('--arena-raster-only',action='store_true',help='Restrict the controlled raster sample to mesh-bound non-character arena nodes')
parser.add_argument('--round-count',type=int,default=0)
parser.add_argument('--stop-at-winner',action='store_true')
parser.add_argument('--trace-tick',type=int)
parser.add_argument('--neutral-humans',action='store_true',help='Controlled reference: configure all four actors as neutral human inputs, keeping AI out of the late-round scheduling experiment')
parser.add_argument('--record-from',type=int,default=1,help='Simulate the complete prefix but retain rows only from this update; requires explicit output')
parser.add_argument('--ending',action='store_true',help='Supply controlled CRT clock and actual external winner bitmap bytes; stop on original completion flag')
args=parser.parse_args()
if args.neutral_humans and (args.input!='neutral' or args.output is None):parser.error('--neutral-humans requires neutral input and explicit output')
if not 1<=args.record_from<=args.ticks or args.record_from!=1 and args.output is None:parser.error('--record-from must be within the run and requires explicit --output')
if args.ending and (not args.draw_list or args.output is None or args.arena is None or args.character is None or args.stop_at_winner):parser.error('--ending requires --draw-list, --output, --arena and --character; cannot stop at winner handoff')
render_ticks={int(t) for t in args.render_ticks.split(',')} if args.render_ticks else set()
if args.render_tick is not None:render_ticks.add(args.render_tick)
if render_ticks and (not args.draw_list or args.bitmap_bank is None or args.arena is None or args.character is None or any(not 1<=tick<=args.ticks for tick in render_ticks)):parser.error('--render-tick requires --draw-list, --bitmap-bank, --arena, --character and a tick within --ticks')
if any(t<args.record_from for t in render_ticks):parser.error('--render-ticks must be at or after --record-from')
if args.arena_raster_only and not render_ticks:parser.error('--arena-raster-only requires raster sample ticks')
if args.ticks<1 or args.round_count<0:parser.error('ticks must be positive and round count nonnegative')
if (args.ticks!=240 or args.arena or args.character is not None or args.seed!=1996 or args.input!='neutral' or args.round_count or args.stop_at_winner or args.trace_effects or args.draw_list or args.trace_tick is not None) and not args.output:parser.error('custom runs require --output to preserve baseline fixtures')
def input_mask(tick):
 if args.input=='neutral' or tick<=56:return 0
 t=tick-57
 if args.input=='mixed':
  direction=[0,0x800,0xa00,0x200,0x600,0x400,0x500,0x100,0x900][(t//17)%9]
  return direction|(1 if t%83<9 else 0)|(2 if t%67<11 else 0)|(4 if t%31<17 else 0)|(32 if 47<=t%97<75 else 0)
 direction=[0x800,0x200,0x400,0x100][(t//40)%4]
 return direction|(4 if t%90<35 else 0)|(1 if 40<=t%110<50 else 0)|(2 if 55<=t%100<62 else 0)|(32 if 70<=t%130<85 else 0)

for arena,entry in [(1,0x439820),(5,0x40c5a0),(8,0x420df0)]:
 if args.arena and arena!=args.arena:continue
 for character in [0,2,5,8]:
  if args.character is not None and character!=args.character:continue
  h=NativeHarness(exe);h.trig();h.u.mem_map(0x2000000,0x4000000);heap=0x2000000;assets=0x3000000;trace=[];boundaries=[];draws=[];human_mask=0;stage_trace=[]
  virtual_keys=[0x26,0x28,0x25,0x27,0x4a,0x20,0x4b,0x4c];key_bits=[0x100,0x200,0x400,0x800,1,2,4,32]
  skip={0x423900:4,0x4058a0:4,0x43bb40:0,0x41d4f0:4,0x4238e0:8,0x4239a0:8,0x4239d0:8,0x41a2a0:8,0x405770:12,0x42d560:4,0x423b00:8,0x42d6b0:4,0x42d6f0:0,0x43be90:0,0x42d530:4,0x42d590:4}
  if args.draw_list:
   for address in [0x423900,0x4238e0,0x4239a0,0x4239d0,0x423b00,0x41a2a0]:skip.pop(address)
  bitmap_files=[];geometry_bindings={}
  def cstring(ptr):return bytes(h.u.mem_read(ptr,512)).split(b'\0',1)[0].decode('latin1')
  def finish(u,sp,pop,value=0):u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
  trace_stages={0x415e20,0x415a60,0x416a70,0x415290,0x427b40,0x421d10,0x4155b0,0x419220,0x419830,0x432eb0,0x417310,0x417270,0x416f60,0x4353b0,0x4330c0}
  def hook(u,a,size,data):
   global heap
   if args.ending and a in [0x43bdc0,0x41e2f0]:
    sp=u.reg_read(UC_X86_REG_ESP)
    if a==0x43bdc0:finish(u,sp,0,5000+h.r(0x44b5a0)*1000//36)
    else:
     name=cstring(h.r(sp+4)).replace('\\','/').split('/')[-1];files={p.name.lower():p for p in (root/'original/Mmarbles/App/marbles').glob('*Victory.bmp')};bitmap=files[name.lower()].read_bytes();u.mem_write(h.r(sp+12),bitmap[14:54]);u.mem_write(h.r(sp+16),bitmap[54:1078]);offset=int.from_bytes(bitmap[10:14],'little');u.mem_write(0x3a00000,bitmap[offset:]);finish(u,sp,16,0x3a00000)
    return
   if args.draw_list and a==0x419fa0:
    sp=u.reg_read(UC_X86_REG_ESP);transform=h.r(sp+4);poly=h.r(sp+8);projected=h.r(transform+8);geometry_bindings[poly-12]={'kind':'gridQuad','entry':'0x419fa0','projectedAddress':projected,'indices':[0,1,2,3],'projectedPoints':[[h.r(projected+i*16+j*4) for j in range(4)] for i in range(4)]};return
   if args.draw_list and a in [0x41a0a0,0x41a2a0,0x419e90,0x419f20]:
    sp=u.reg_read(UC_X86_REG_ESP);poly=h.r(sp+4);geometry_bindings[poly-12]={'kind':'gridQuad' if a==0x419f20 else 'indexedQuad' if a==0x41a0a0 else 'directQuad' if a==0x41a2a0 else 'billboard','projectedAddress':h.r(sp+8),'indices':[(h.r(sp+8+j*4)-h.r(sp+8))//16 for j in range(4)] if a==0x419f20 else [h.r(h.r(sp+12)+j*4) for j in range(4)] if a==0x41a0a0 else [0,1,2,3] if a==0x41a2a0 else [0,1]}
    binding=geometry_bindings[poly-12];binding['projectedPoints']=[[h.r(binding['projectedAddress']+index*16+j*4) for j in range(4)] for index in binding['indices']]
    return
   if args.trace_tick is not None and a in trace_stages and h.r(0x44b5a0)==args.trace_tick:
    ptr=h.r(u.reg_read(UC_X86_REG_ESP)+4);transform=h.r(ptr+0x24);stage_trace.append({'entry':hex(a),'species':h.r(ptr+0x14),'actor':ptr,'position':[h.r(transform+12+j*4) for j in range(3)],'floor':h.r(ptr+0x1ac),'flags':h.r(ptr+0x10),**h.state(ptr)})
   trace.append(a)
   if len(trace)>40:trace.pop(0)
   if a==0x43bbe9:draws.append({'caller':hex(h.r(u.reg_read(UC_X86_REG_ESP))),'seed':h.r(0x44fe3c)&0xffffffff,'value':u.reg_read(UC_X86_REG_EAX)})
   if a not in [0x43be10,0x438170,0x41eca0,0x43bbf0,0x42ab30,0x100100,*skip]:return
   sp=u.reg_read(UC_X86_REG_ESP)
   if a==0x100100:
    key=h.r(sp+4);down=key in virtual_keys and bool(human_mask&key_bits[virtual_keys.index(key)]);finish(u,sp,4,0x8000 if down else 0);return
   if a==0x43be10:
    n=h.r(sp+4);p=heap;heap+=(n+15)&~15;assert heap<0x2f00000;u.mem_write(p,b'\0'*n);finish(u,sp,0,p)
   elif a==0x438170:finish(u,sp,12,0x2f00000+h.r(sp+4)*0x100)
   elif a==0x43bb40 and args.draw_list and h.r(sp+8) in [0x44b11c,0x44ad70]:
    fmt=cstring(h.r(sp+8));values=(cstring(h.r(sp+12)),h.r(sp+16),h.r(sp+20)) if h.r(sp+8)==0x44b11c else (cstring(h.r(sp+12)),cstring(h.r(sp+16)))
    rendered=(fmt%values).encode('latin1');u.mem_write(h.r(sp+4),rendered+b'\0');finish(u,sp,0,len(rendered))
   elif a==0x41eca0:
    if args.draw_list:
     names=h.r(sp+4);index=0
     while h.r(names+index*4):bitmap_files.append(cstring(h.r(names+index*4)));index+=1;assert index<32
    out=h.r(sp+8)
    for i in range(9):h.w(out+i*4,assets+i*0x40000)
    boundaries.append('supplied nine bitmap allocations');finish(u,sp,8,1)
   elif a==0x43bbf0:u.mem_write(h.r(sp+4),b'\0');finish(u,sp,0,h.r(sp+4))
   elif a==0x42ab30:
    if h.r(h.r(sp+4)+0x88):return
    finish(u,sp,8)
   else:finish(u,sp,skip[a],100 if a==0x423b00 else 0)
  for address in [0x43bbe9,0x43be10,0x438170,0x41eca0,0x43bbf0,0x42ab30,0x100100,*skip]:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
  if args.ending:
   for address in [0x43bdc0,0x41e2f0]:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
  if args.draw_list:
   for address in [0x41a0a0,0x419e90,0x419f20,0x419fa0]:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
   h.u.hook_add(UC_HOOK_CODE,hook,begin=0x41a2a0,end=0x41a2a0)
  if args.trace_tick is not None:
   for address in trace_stages:h.u.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
  h.u.mem_write(0x100100,b'\xc2\x04\x00');h.w(0x4f962c,0x100100);h.w(0x4db34c,0x20d000)
  for i,key in enumerate(virtual_keys):h.w(0x20d000+i*4,key)
  h.call(0x414760);h.call(0x4123c0,[arena]);h.w(0x44b190,args.round_count);h.w(0x44fe3c,args.seed);h.w(0x4e146c,h.call(0x43bbc0));draws.clear()
  for slot,species in enumerate([character]+[c for c in [0,2,5,8] if c!=character]):h.w(0x4f70cc+slot*52,species);h.w(0x4f70d0+slot*52,1 if args.neutral_humans else ((5 if args.input!='neutral' else 1) if slot==0 else 7))
  try:h.call(entry)
  except Exception:
   print('arena',arena,'last boundaries',*[hex(a) for a in trace]);raise
  if render_ticks:
   bank=json.loads(args.bitmap_bank.read_text());assert bank['roster']==[character]+[c for c in [0,2,5,8] if c!=character]
   for index,name in enumerate(bitmap_files):
    key=f'{arena}/'+name.replace('\\','/').split('/')[-1].lower();entry=bank['bitmaps'][key];pixels=zlib.decompress(base64.b64decode(entry['indicesZlibBase64']));assert len(pixels)<=0x40000 and hashlib.sha256(pixels).hexdigest()==entry['indexSha256'];h.u.mem_write(assets+index*0x40000,pixels)
   shade=next(c for c in json.loads((root/'analysis/native_shade_palettes.json').read_text())['cases'] if c['arena']==arena);h.u.mem_write(0x4c31c0,bytes(shade['table']));h.u.mem_write(0x4e1058,b''.join(bytes((b,g,r,0)) for r,g,b in shade['palette']));h.raster_tables();h.w(0x451960,0x4606f0)
  objects=[];ptr=h.r(0x4bdc38)
  while ptr:
   objects.append({'address':ptr,'priority':h.r(ptr+8),'type':h.r(ptr+0x14),'callback':hex(h.r(ptr+0x1c)&0xffffffff),'position':[h.r(h.r(ptr+0x24)+12+j*4) for j in range(3)] if h.r(ptr+0x24) else None});ptr=h.r(ptr)
   assert len(objects)<100
   if args.draw_list:
    transform=h.r(objects[-1]['address']+0x24)
    if transform and 0<h.r(transform)<=1024 and h.r(transform+4):objects[-1]['mesh']={'transformAddress':transform,'rawAddress':h.r(transform+4),'projectedAddress':h.r(transform+8),'position':[h.r(transform+12+j*4) for j in range(3)],'rotation':[h.r(transform+24+j*4) for j in range(3)],'vertices':[[h.r(h.r(transform+4)+n*16+j*4) for j in range(4)] for n in range(h.r(transform))]}
  initial_draw_list=[]
  if args.draw_list:
   node=h.r(0x479f48)
   while node:initial_draw_list.append({'address':node,'priority':h.r(node+8)&0xffffffff});node=h.r(node)
  rows=[];initial_draws=list(draws)
  for tick in range(1,args.ticks+1):
   draws.clear();h.w(0x44b5a0,tick);frame=h.call(0x43bbc0);h.w(0x4e146c,frame);human_mask=input_mask(tick);h.w(0x4f70d0,5 if args.input!='neutral' else 0)
   if args.neutral_humans:
    for slot in range(4):h.w(0x4f70d0+slot*52,0)
   try:
    h.call(0x425420);h.w(0x4f70d0,5 if args.input!='neutral' else 1)
    if args.neutral_humans:
     for slot in range(4):h.w(0x4f70d0+slot*52,1)
    h.call(0x439140)
   except Exception:
    print('update fault arena',arena,'tick',tick,'trace',*[hex(a) for a in trace]);raise
   if tick<args.record_from:
    if args.ending and h.r(0x4bdbd4):break
    if args.stop_at_winner and sum(bool(h.r(0x4e0fe0+i*4)) for i in range(4))<=1:break
    continue
   actors=[]
   for slot in range(4):
    ptr=h.r(0x4e0fe0+slot*4)
    actors.append(None if not ptr else {'position':[h.r(h.r(ptr+0x24)+12+j*4) for j in range(3)],**h.state(ptr),'spriteFlags':h.r(ptr+0xc0)&0xffffffff,'inputMask':h.r(h.r(ptr+0x440)+0x24),'floor':h.r(ptr+0x1ac),'cool':[h.r(ptr+0x564+j*16) for j in range(4)],'heading':h.r(ptr+0x4c8),'projected':[h.r(h.r(h.r(ptr+0x24)+8)+j*4) for j in range(4)],'callback':hex(h.r(ptr+0x1c)&0xffffffff),'active':h.r(ptr+0x10)&0x3fffffff,'navigation':{'state':h.r(ptr+0x514),'index':h.r(ptr+0x510),'target':h.r(ptr+0x520),'goal':[h.r(ptr+0x524),h.r(ptr+0x528)],'deadline':h.r(ptr+0x51c)}})
   camera=h.r(0x4e0b3c);rows.append({'tick':tick,'humanMask':human_mask,'frameRandom':frame,'seed':h.r(0x44fe3c)&0xffffffff,'randomCalls':list(draws),'actors':actors,'camera':{'eye':[h.r(camera+j*4) for j in range(3)],'target':[h.r(camera+12+j*4) for j in range(3)],'matrix':[h.r(camera+56+j*4) for j in range(16)]}})
   if args.ending:
    for slot,a in enumerate(actors):
     if a is None:continue
     ptr=h.r(0x4e0fe0+slot*4);a['phase']=h.r(ptr+0xcc);a['frameSource']=h.r(ptr+0x64);a['spriteQuad']=[[h.r(ptr+0x88+i*8+j*4) for j in range(2)] for i in range(4)];a['spriteScale']=[h.r(ptr+0x5c),h.r(ptr+0x60)];a['drawPriority']=h.r(ptr+0x58)&0xffffffff
    rows[-1]['endingFinished']=bool(h.r(0x4bdbd4));rows[-1]['clock']=5000+tick*1000//36
   if args.draw_list:
    nodes=[];node=h.r(0x479f48)
    while node:
     callback=h.r(node+0x6c)&0xffffffff;code=h.u.mem_read(callback,5) if callback else b'';target=callback+5+int.from_bytes(code[1:],'little',signed=True) if code and code[0]==0xe9 else callback
     nodes.append({'address':node,'binding':geometry_bindings.get(node),'priority':h.r(node+8)&0xffffffff,'callback':hex(target),'flags':h.r(node+0x70)&0xffffffff,'source':h.r(node+0x14)&0xffffffff,'strideLog2':h.r(node+0x68),'scale':[h.r(node+0xc),h.r(node+0x10)],'brightness':h.r(node+0x74),'vertexBrightness':[h.r(node+0x58+j*4) for j in range(4)],'uv':[[h.r(node+0x18+j*8),h.r(node+0x1c+j*8)] for j in range(4)],'quad':[[h.r(node+0x38+j*8),h.r(node+0x3c+j*8)] for j in range(4)]});node=h.r(node);assert len(nodes)<500
    assert all(a['priority']<=b['priority'] for a,b in zip(nodes,nodes[1:]));rows[-1]['drawList']=nodes
   if args.trace_effects and arena==8:
    ptr=next(o['address'] for o in objects if o['type']==32769)
    rows[-1]['trapVisuals']={'tilt':h.r(0x4deb0c),'angle':h.r(ptr+0x148),'state':h.r(ptr+0x10),'hold':h.r(ptr+0x3c)}
   if args.trace_effects and arena==1:
    rows[-1]['bumperVisuals']=[]
    for obj in objects:
     if obj['type']!=4097:continue
     ptr=obj['address'];transform=h.r(ptr+0x24);raw_mesh=h.r(transform+4);callback=h.r(ptr+0x1c);code=bytes(h.u.mem_read(callback,5));target=callback+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else callback
     rows[-1]['bumperVisuals'].append({'position':[h.r(transform+12+j*4) for j in range(3)],'flags':h.r(ptr+0x10)&0xffffffff,'counter':h.r(ptr+0x4b0),'width':h.r(raw_mesh+32),'height':h.r(raw_mesh+8),'callback':hex(target),'facePriorities':[h.r(ptr+0xf0+i*0x78+8)&0xffffffff for i in range(8)]})
   if args.trace_effects and arena==1:
    rows[-1]['glassVisuals']=[]
    for obj in objects:
     if obj['type']!=4098:continue
     ptr=obj['address'];transform=h.r(ptr+0x24);raw_mesh=h.r(transform+4);normal=h.r(ptr+0xfc);axis=1 if normal in [0x400000,0xc00000] else 0
     rows[-1]['glassVisuals'].append({'position':[h.r(transform+12+j*4) for j in range(3)],'normal':normal,'amplitude':h.r(ptr+0xf4),'wobbleStep':h.r(ptr+0xf8),'offsets':[h.r(raw_mesh+axis*4),h.r(raw_mesh+16+axis*4)],'brightness':h.r(ptr+0xc4),'damage':h.r(ptr+0xf0),'phase':h.r(ptr+0xcc),'active':bool(h.r(ptr+0xc)&0x20000000)})
   if tick in render_ticks:
    rows[-1]['objectMeshes']=[]
    live_addresses=set();current=h.r(0x4bdc38)
    while current:live_addresses.add(current);current=h.r(current)
    for obj in objects:
     if obj['address'] not in live_addresses or 'mesh' not in obj:continue
     ptr=obj['address'];transform=h.r(ptr+0x24)
     if transform and 0<h.r(transform)<=1024 and h.r(transform+4) and h.r(transform+8):rows[-1]['objectMeshes'].append({'address':ptr,'type':obj['type'],'transformAddress':transform,'rawAddress':h.r(transform+4),'projectedAddress':h.r(transform+8),'position':[h.r(transform+12+j*4) for j in range(3)],'rotation':[h.r(transform+24+j*4) for j in range(3)],'vertices':[[h.r(h.r(transform+4)+n*16+j*4) for j in range(4)] for n in range(h.r(transform))],'projected':[[h.r(h.r(transform+8)+n*16+j*4) for j in range(4)] for n in range(h.r(transform))]})
    from PIL import Image
    original_links={};original_head=h.r(0x479f48)
    if args.arena_raster_only:
     arena_meshes=[m for m in rows[-1]['objectMeshes'] if m['type'] not in [0,2,5,8]];selected=[n for n in nodes if n['binding'] and any(m['projectedAddress']<=n['binding']['projectedAddress']<m['projectedAddress']+len(m['vertices'])*16 for m in arena_meshes)];rows[-1]['arenaDrawList']=[n['address'] for n in selected];h.w(0x479f48,selected[0]['address'] if selected else 0)
     for i,n in enumerate(selected):original_links[n['address']]=h.r(n['address']);h.w(n['address'],selected[i+1]['address'] if i+1<len(selected) else 0)
    h.u.mem_write(0x4606f0,b'\0'*76800);h.reset_fpu();h.w(0x21f000,0x100010);h.u.reg_write(UC_X86_REG_ESP,0x21f000);h.u.emu_start(0x423b90,0x100010,count=100000000);assert h.u.reg_read(UC_X86_REG_EIP)==0x100010
    for address,next_address in original_links.items():h.w(address,next_address)
    h.w(0x479f48,original_head)
    pixels=bytes(h.u.mem_read(0x4606f0,76800));image=Image.frombytes('P',(320,240),pixels);image.putpalette([v for color in shade['palette'] for v in color]);image=image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGB');destination=args.output.with_suffix(f'.arena{arena}.tick{tick}.png');image.save(destination);index_destination=destination.with_suffix('.indices.bin');index_destination.write_bytes(pixels);rows[-1]['render']={'path':str(destination),'indexPath':str(index_destination),'indexSha256':hashlib.sha256(pixels).hexdigest(),'rgbSha256':hashlib.sha256(image.tobytes()).hexdigest(),'nonzeroPixels':sum(bool(v) for v in pixels),'rasterIntegerTableSha256':hashlib.sha256(bytes(h.u.mem_read(0x4deb30,8192))).hexdigest(),'rasterFloatTableSha256':hashlib.sha256(bytes(h.u.mem_read(0x4c72d0,8192))).hexdigest(),'scope':'Original draw-list traversal and raster callbacks with original-index bitmap bank and native shade tables; existing resource/HUD/platform boundaries remain.'}
   if args.trace_effects:
    extra=[];ptr=h.r(0x4bdc38)
    while ptr:
     if h.r(ptr+8)>=0x200:
      transform=h.r(ptr+0x24);transform=transform if 0x2000000<=transform<heap else 0;extra.append({'address':ptr,'priority':h.r(ptr+8),'type':h.r(ptr+0x14),'age':h.r(ptr+0x10),'callback':hex(h.r(ptr+0x1c)&0xffffffff),'position':[h.r(transform+12+j*4) for j in range(3)] if transform else None,'floor':h.r(ptr+0x1ac),'target':h.r(ptr+0x16c),'angle':h.r(ptr+0x170),'direction':[h.r(ptr+0x19c+j*4) for j in range(3)],'flags':h.r(ptr+0xc)&0xffffffff,'inputMask':h.r(h.r(ptr+0x24)+0x24) if 0x4000<=h.r(ptr+0x14)<0x4009 else None});
     ptr=h.r(ptr)
    rows[-1]['effects']=extra
    if args.ending:
     for e in extra:
      ptr=e['address']
      if 0x5001<=e['type']<=0x5004:e['platformHeight']=h.r(h.r(h.r(ptr+0x24)+4)+8)
      if e['callback']!='0x401361':continue
      e['storedPosition']=[h.r(ptr+0x28+j*4) for j in range(3)]
   if args.ending:
    rows[-1]['nuke']=None;rows[-1]['nukeEnd']=None
    for e in rows[-1].get('effects',[]):
     ptr=e['address'];callback=int(e['callback'],16);code=bytes(h.u.mem_read(callback,5));target=callback+5+int.from_bytes(code[1:],'little',signed=True) if code[0]==0xe9 else callback
     if target==0x436290:
      t=h.r(ptr+0x24);rows[-1]['nuke']={'address':ptr,'position':[h.r(t+12+j*4) for j in range(3)],'amplitude':h.r(ptr+0x3c),'removePending':bool(e['flags']&0x80000000),'drawNodes':[h.r(ptr+0x1c4)+i*0x78 for i in range(33)],'projected':[[h.r(h.r(t+8)+i*16+j*4) for j in range(4)] for i in range(35)]}
     if target in [0x436030,0x436010]:rows[-1]['nukeEnd']={'phase':h.r(ptr+0x10),'delay':e['flags']&0xffff,'closing':target==0x436010,'finished':bool(h.r(0x4bdbd4))}

   if args.ending and h.r(0x4bdbd4):break
   if args.stop_at_winner and sum(a is not None for a in actors)<=1:break
  print('completed',arena,character,len(rows),flush=True)
  cases.append({'executedTicks':tick,'character':character,'initialSeed':args.seed,'roundCount':args.round_count,'stageTrace':stage_trace,'arena':arena,'objects':objects,**({'initialDrawList':initial_draw_list,'bitmapFiles':bitmap_files,'bitmapBankSha256':hashlib.sha256(args.bitmap_bank.read_bytes()).hexdigest() if args.bitmap_bank else None} if args.draw_list else {}),'randomCalls':initial_draws,'seed':initial_draws[-1]['seed'],'boundaries':boundaries,'rows':rows})
report={'scope':__doc__,'configuration':{'ticks':args.ticks,**({'recordFrom':args.record_from} if args.record_from!=1 else {}),'seed':args.seed,'input':args.input,**({'neutralHumans':True} if args.neutral_humans else {}),'roundCount':args.round_count,'stopAtWinner':args.stop_at_winner,**({'ending':True,'clock':'5000+tick*1000//36; provisional cadence'} if args.ending else {}),'drawList':args.draw_list,**({'renderTicks':sorted(render_ticks),'arenaRasterOnly':args.arena_raster_only} if render_ticks else {})},'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'arenas':cases};targets=[args.output] if args.output else [root/'analysis/native_scene_startup.json',root/'tests/fixtures/native-scene-startup.json']
for target in targets:target.write_text(json.dumps(report,separators=(',',':'))+'\n')
print([{'arena':c['arena'],'objects':len(c['objects']),'draws':len(c['randomCalls'])} for c in cases])
