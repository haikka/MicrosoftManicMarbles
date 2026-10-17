#!/usr/bin/env python3
"""Execute original score/victory/draw loops with supplied platform boundaries.

Original scene construction, score/exit transitions, RNG, restart decisions and424b20 sprite callbacks
execute unchanged. Resource creation, audio requests, input/DirectDraw presentation
and millisecond clocks are supplied.51ms is the score/victory limiter's minimum;
draw has no such limiter, so two supplied presentation cadences are recorded.
This does not execute Windows, decode audio or establish native runtime pacing.
"""
from pathlib import Path
import hashlib,json,struct
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb'
def run(kind,winner,seed,period,steps=400):
 h=NativeHarness(exe);h.u.mem_map(0x300000,0x100000);heap=0x300000;elapsed=0;rows=[];art={};voices=[];background=[];texts=[];ids=[0,2,5,8]
 def alloc(size):
  nonlocal heap
  ptr=heap;heap+=(size+15)&~15;h.u.mem_write(ptr,bytes(size));return ptr
 def string(p):return bytes(h.u.mem_read(p,100)).split(b'\0')[0].decode('ascii')
 def ret(pop,value=0):
  sp=h.u.reg_read(UC_X86_REG_ESP);h.u.reg_write(UC_X86_REG_EAX,value&0xffffffff);h.u.reg_write(UC_X86_REG_ESP,sp+4+pop);h.u.reg_write(UC_X86_REG_EIP,h.r(sp)&0xffffffff)
 def capture():
  nodes=[];p=h.r(0x479f68)
  while p:
   a=h.r(p+0x24);nodes.append({'name':art[a]['name'],'flags':h.r(p),'last':h.r(p+0x30),'frame':h.r(p+0x34),'rect':[h.r(a+0x24+i*4) for i in range(4)]});p=h.r(p+0x2c)
  rows.append({'elapsed':elapsed,'rng':h.r(0x44fe3c)&0xffffffff,'voices':len(voices),'banner':next((a['name'] for a in art.values() if a['name'] in ['VIC_GOVER','VIC_WINNER'] and a['visible']),None),'nodes':nodes})
 # Present boundary calls the actual dispatcher, then returns to the actual loop.
 trampoline=0x210100;h.u.mem_write(trampoline,b'\xe8'+struct.pack('<i',0x424b20-trampoline-5)+b'\xc2\x04\x00')
 pops={0x42a190:4,0x403670:24,0x403730:4,0x4035f0:8,0x403b40:32,0x403ba0:4,0x4294e0:4,0x42d780:4,0x42d740:4,0x42d770:4,0x43bdc0:0,0x43bb40:0,0x4247e0:4,0x424800:0,0x4297d0:4,0x403c10:4,0x4249d0:4,0x424a60:4,0x4037a0:4,0x403820:4,0x4019bf:0}
 def boundary(uc,a,size,user):
  nonlocal elapsed
  if a==trampoline+5:
   capture()
   if len(rows)==steps:h.w(0x44d400,1)
   elif kind=='draw':elapsed+=period
   return
  sp=uc.reg_read(UC_X86_REG_ESP);args=[h.r(sp+4+i*4)&0xffffffff for i in range(8)];v=0
  if a==0x42a190:v=alloc(args[0])
  elif a==0x403670:
   v=alloc(0x60);name=string(args[0]);art[v]={'name':name,'position':args[1:3],'size':args[3:5],'visible':True}
   for off,x in {8:args[1],12:args[2],16:args[3],20:args[4],0x2c:args[3],0x30:args[4]}.items():h.w(v+off,x)
  elif a==0x403730:v=args[0];h.w(v,h.r(v)|8)
  elif a==0x4035f0:art[args[0]]['visible']=bool(args[1])
  elif a==0x403b40:v=alloc(0x60);texts.append({'text':string(args[0]),'position':args[1:3],'foreground':args[6],'background':args[7]})
  elif a==0x4294e0:background.append(string(args[0]))
  elif a==0x42d780:v=0x123000+args[0]
  elif a==0x42d740:voices.append(elapsed)
  elif a==0x43bdc0:v=10000+elapsed
  elif a==0x43bb40:
   s=str(args[2]).encode();h.u.mem_write(args[0],s+b'\0');v=len(s)
  elif a==0x424800:elapsed+=period
  elif a==0x4297d0:
   h.w(0x483f90,100000+elapsed);uc.reg_write(UC_X86_REG_EIP,trampoline);return
  ret(pops[a],v)
 for a in [*pops,trampoline+5]:h.u.hook_add(UC_HOOK_CODE,boundary,begin=a,end=a)
 for slot,species in enumerate(ids):
  for offset,value in [(0,slot),(8,slot),(12,species),(16,1)]:h.w(0x4f70c0+slot*52+offset,value)
 for address,value in [(0x44b17c,-1 if kind=='draw' else winner),(0x44b190,0),(0x484010,0),(0x456728,0),(0x456724,winner+1 if winner%2 else 99)]:h.w(address,value)
 h.w(0x44fe3c,seed);h.reset_fpu();h.w(0x21f000,0x100010);h.u.reg_write(UC_X86_REG_ESP,0x21f000)
 try:h.u.emu_start({'score':0x41ef40,'victory':0x41bc50,'draw':0x423160}[kind],0x100010,count=20000000)
 except Exception as error:raise RuntimeError(f'{kind} {winner} frames={len(rows)} EIP={h.u.reg_read(UC_X86_REG_EIP):x} ESP={h.u.reg_read(UC_X86_REG_ESP):x}') from error
 if h.u.reg_read(UC_X86_REG_EIP)!=0x100010 or len(rows)!=steps:raise RuntimeError(f'{kind}: only {len(rows)} frames, EIP {h.u.reg_read(UC_X86_REG_EIP):x}')
 # Actual424c00 position changes are read after construction, not inferred.
 for p,info in art.items():info['position']=[h.r(p+8),h.r(p+12)]
 return {'kind':kind,'winner':winner,'ids':ids,'seed':seed,'period':period,'background':background,'art':list(art.values()),'texts':texts,'voiceTimes':voices,'completedGames':h.r(0x44b190),'scores':[h.r(0x4f70c0+slot*52) for slot in range(4)],'matchTargetMet':bool(winner%2),'exitState':h.r(0x44d3cc),'previousState':h.r(0x44d3d0),'roundCount':h.r(0x484010),'rows':rows}
cases=[run(kind,winner,1996+winner*977,51) for kind in ['score','victory'] for winner in range(4)]
cases += [run('draw',0,2996,period) for period in [16,51]]
report={'scope':__doc__,'executableSha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
(root/'tests/fixtures/native-result-screens.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
print({'cases':len(cases),'frames':sum(len(c['rows']) for c in cases),'voices':sum(len(c['voiceTimes']) for c in cases)})
for c in cases:print(c['kind'],c['winner'],c['period'],c['background'],c['voiceTimes'],[(a['name'],a['position']) for a in c['art']])
