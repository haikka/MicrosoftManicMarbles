"""Memory-only x86 helper harness; no Windows imports or game startup."""
import struct
import pefile
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EAX,UC_X86_REG_EIP
class NativeHarness:
 def __init__(self,exe):
  self.pe=pefile.PE(str(exe));self.u=Uc(UC_ARCH_X86,UC_MODE_32);base=self.pe.OPTIONAL_HEADER.ImageBase
  self.u.mem_map(base,(self.pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095);self.u.mem_write(base,self.pe.get_memory_mapped_image());self.u.mem_map(0x100000,4096);self.u.mem_write(0x100000,bytes.fromhex('dbe390'));self.u.mem_map(0x200000,0x20000)
 def w(self,address,value):self.u.mem_write(address,struct.pack('<I',value&0xffffffff))
 def r(self,address):return struct.unpack('<i',self.u.mem_read(address,4))[0]
 def reset_fpu(self):self.u.emu_start(0x100000,0x100002)
 def call(self,entry,args=()):
  self.reset_fpu();self.w(0x21f000,0x100010)
  for n,a in enumerate(args):self.w(0x21f004+n*4,a)
  self.u.reg_write(UC_X86_REG_ESP,0x21f000);self.u.emu_start(entry,0x100010,count=2000000)
  if self.u.reg_read(UC_X86_REG_EIP)!=0x100010:raise RuntimeError(f'Native call {entry:#x} did not return within instruction limit')
  value=self.u.reg_read(UC_X86_REG_EAX);return value if value<0x80000000 else value-0x100000000
 def trig(self):
  self.call(0x43b610);self.reset_fpu();self.w(0x44fe2c,0);self.u.reg_write(UC_X86_REG_ESP,0x21f000);self.u.emu_start(0x41d6c9,0x41d735,count=2000000)
  return {'sine':list(struct.unpack('<1024i',self.u.mem_read(0x4f20a0,4096))),'angles':list(struct.unpack('<4096i',self.u.mem_read(0x4f30b0,16384)))}
 def raster_tables(self):
  # Isolated original startup range: integer/float reciprocals and screen row offsets.
  self.reset_fpu();self.w(0x44fe2c,0);self.u.reg_write(UC_X86_REG_ESP,0x21f000);self.u.emu_start(0x41d629,0x41d6c9,count=2000000)
  if self.u.reg_read(UC_X86_REG_EIP)!=0x41d6c9:raise RuntimeError('Native raster table initialization did not finish')
 def actor(self,address,actor):
  self.u.mem_write(address,b'\0'*0x600);transform=address+0x800;self.u.mem_write(transform,b'\0'*0x100);self.w(address+0x24,transform)
  self.w(address+0x14,actor.get('species',0));self.w(address+0x28,actor.get('diameter',0xe666-0x170a));self.w(address+0x544,actor.get('flags',0));self.w(address+0x10,actor.get('active',0))
  for n,v in enumerate(actor['direction']):self.w(address+0x19c+n*4,v)
  self.w(address+0x1a8,actor['speed']);self.w(address+0x554,actor.get('friction',137));self.w(address+0x1ac,actor.get('floor',0))
  for n,v in enumerate(actor.get('position',[0,0,0])):self.w(transform+0xc+n*4,v)
  for n,v in enumerate(actor.get('temporary',[0,0,0])):self.w(address+0x178+n*4,v)
 def state(self,address):
  return {'speed':self.r(address+0x1a8),'direction':[self.r(address+0x19c+n*4) for n in range(3)],'velocity':[self.r(address+0x184+n*4) for n in range(3)],'temporary':[self.r(address+0x178+n*4) for n in range(3)],'pending':[self.r(address+0x190+n*4) for n in range(3)]}
