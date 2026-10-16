#!/usr/bin/env python3
"""Real0x41e990 bitmap loader/remapper and0x41a790 primary sprite raster.

Only FILE open/read/close, allocation and diagnostic formatting/logging are
supplied. Raw BMP bytes, RGB555 shared cache, nearest palette matching and every
pixel remap execute original instructions. No Windows startup.
"""
from pathlib import Path
import json,hashlib,struct,zlib,base64,argparse
from PIL import Image
from native_harness import NativeHarness
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_EIP,UC_X86_REG_EAX
root=Path(__file__).resolve().parents[1];exe=root/'original/Mmarbles/App/marbles.mmb';h=NativeHarness(exe);h.u.mem_map(0x1800000,0x10000);h.u.mem_map(0x2000000,0x4000000);cache=0x1800000;heap=0x2000000;data=b'';cursor=0;cases=[];primary_rasters=[];atlases={};bitmaps={};frames=json.loads((root/'analysis/frame_manifest.json').read_text())+json.loads((root/'analysis/action_frame_manifest.json').read_text());chars=[(0,'wiggly.bmp'),(2,'shreck.bmp'),(5,'burp.bmp'),(8,'bessie.bmp')]
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--human-first',type=int,choices=[0,2,5,8],default=0);parser.add_argument('--output',type=Path);parser.add_argument('--dump-indices',action='store_true');args=parser.parse_args()
if args.dump_indices and args.output is None:parser.error('--dump-indices requires --output')
if args.human_first!=0 and args.output is None:parser.error('noncanonical load orders require --output to preserve canonical fixtures')
chars=sorted(chars,key=lambda item:(item[0]!=args.human_first,item[0]))
def finish(u,sp,pop,value=0):u.reg_write(UC_X86_REG_EIP,h.r(sp));u.reg_write(UC_X86_REG_ESP,sp+4+pop);u.reg_write(UC_X86_REG_EAX,value)
def hook(u,a,size,user):
 global cursor,heap
 sp=u.reg_read(UC_X86_REG_ESP)
 if a==0x43bf90:cursor=0;finish(u,sp,0,0xf00d)
 elif a==0x43cd40:
  dest=h.r(sp+4);size=h.r(sp+8);count=h.r(sp+12);chunk=data[cursor:cursor+size*count];u.mem_write(dest,chunk);cursor+=len(chunk);finish(u,sp,0,len(chunk)//size)
 elif a==0x43be10:
  size=h.r(sp+4);result=heap;heap+=(size+15)&~15;assert heap<0x3000000;u.mem_write(result,b'\0'*size);finish(u,sp,0,result)
 else:finish(u,sp,4 if a==0x41d4f0 else 0)
for a in [0x43bf90,0x43cd40,0x43be10,0x43beb0,0x43bb40,0x41d4f0]:h.u.hook_add(UC_HOOK_CODE,hook,begin=a,end=a)
def call_long(entry,args):
 h.reset_fpu();h.w(0x21f000,0x100010)
 for i,arg in enumerate(args):h.w(0x21f004+i*4,arg)
 h.u.reg_write(UC_X86_REG_ESP,0x21f000);h.u.emu_start(entry,0x100010,count=50000000);assert h.u.reg_read(UC_X86_REG_EIP)==0x100010,hex(h.u.reg_read(UC_X86_REG_EIP));return h.u.reg_read(UC_X86_REG_EAX)
for arena in [1,5,8]:
 folder=root/f'original/Mmarbles/App/levels/level{arena:02}';palette_file=next(p for p in folder.glob('*.pal') if p.stem.lower()==f'level{arena:02}_293');pal=palette_file.read_bytes();rgb=[tuple(pal[i:i+3]) for i in range(0,1024,4)];h.u.mem_write(0x4e1058,b''.join(bytes((b,g,r,0)) for r,g,b in rgb));h.w(0x479f28,cache);h.u.mem_write(cache,b'\0'*32768);heap=0x2000000
 files=[(None,folder/f'playfield{arena:02}.bmp')]
 for species,name in chars:
  parent=root/'original/Mmarbles/App/marbles';files.append((species,next(p for p in parent.iterdir() if p.name.lower()==name)));files.append((None,next(p for p in parent.iterdir() if p.name.lower()==name[:-4]+'icon.bmp')))
 for species,path in files:
  data=path.read_bytes();width,height=struct.unpack_from('<ii',data,18);assert struct.unpack_from('<I',data,30)[0]==0;h.u.mem_write(0x20b000,str(path).encode()+b'\0');ptr=call_long(0x41e990,[0x20b000]);pixels=bytes(h.u.mem_read(ptr,width*height));source=Image.open(path).convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM);mask=bytes(0 if color==(0,0,0) else 1 for color in source.get_flattened_data());assert bytes(bool(v) for v in pixels)==mask
  native=Image.frombytes('P',(width,height),pixels);native.putpalette([v for c in rgb for v in c]);preview=Image.open(root/f'assets/palette_previews/level{arena:02}'/path.with_suffix('.png').name).convert('RGB');converted=native.convert('RGB').transpose(Image.Transpose.FLIP_TOP_BOTTOM);same=converted.tobytes()==preview.tobytes();record={'arena':arena,'source':str(path.relative_to(root)),'species':species,'indexSha256':hashlib.sha256(pixels).hexdigest(),'maskSha256':hashlib.sha256(mask).hexdigest(),'previewRgbMatches':same,'differentRgbPixels':sum(a!=b for a,b in zip(converted.get_flattened_data(),preview.get_flattened_data()))}
  if args.dump_indices:bitmaps[f'{arena}/{path.name.lower()}']={'width':width,'height':height,'indexSha256':record['indexSha256'],'indicesZlibBase64':base64.b64encode(zlib.compress(pixels)).decode()}
  if species is not None:
   out=root/f'work/native-atlases/human{args.human_first}/level{arena}';out.mkdir(parents=True,exist_ok=True);native.convert('RGB').save(out/f'char{species}.png');frame=next(f for f in frames if f['character_id']==species and f['frame_index']==0);poly=0x200000;h.u.mem_write(poly,b'\0'*128);h.w(poly+8,ptr+frame['source_byte_offset']);h.call(0x419d60,[poly,55*65536,55*65536]);h.w(poly+0x5c,9);h.w(poly+0x64,4)
   for i,point in enumerate([[32,104],[88,104],[88,48],[32,48]]):
    for j,value in enumerate(point):h.w(poly+0x2c+i*8+j*4,value)
   h.u.mem_write(0x4606f0,b'\0'*76800);h.call(0x41a790,[poly]);screen=bytes(h.u.mem_read(0x4606f0,76800));im=Image.frombytes('P',(320,240),screen);im.putpalette([v for c in rgb for v in c]);crop=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).crop((32,136,88,192));crop.convert('RGB').save(out/f'frame0-{species}.png');runtime=Image.open(root/f'outputs/browser/assets/level{arena}/char{species}.png').convert('RGB').crop((0,0,56,56));flipped=runtime.transpose(Image.Transpose.FLIP_TOP_BOTTOM);record['frame0Differences']={'currentRuntime':sum(a!=b for a,b in zip(crop.convert('RGB').get_flattened_data(),runtime.get_flattened_data())),'flippedRuntime':sum(a!=b for a,b in zip(crop.convert('RGB').get_flattened_data(),flipped.get_flattened_data()))};record['frame0RgbSha256']=hashlib.sha256(crop.convert('RGB').tobytes()).hexdigest()
  if species is not None:
   native_rgba=native.convert('RGBA');native_rgba.putalpha(Image.frombytes('L',(width,height),bytes(255 if value else 0 for value in pixels)));record['atlasRgbaSha256']=hashlib.sha256(native_rgba.tobytes()).hexdigest();atlases[f'{arena}_{species}']={'width':width,'height':height,'rgbaZlibBase64':base64.b64encode(zlib.compress(native_rgba.tobytes())).decode(),'rgbaSha256':record['atlasRgbaSha256']}
   for f in [f for f in frames if f['character_id']==species and f['frame_index'] in [0,12,24,36,48,49,50,51,52,53,54,55,56]]:
    frame_index=f['frame_index'];nominal=[28,56,38][frame_index%3];scale=[[256,256],[310,202],[224,288]][frame_index%3];quad=[[80,40+nominal],[80+nominal,40+nominal],[80+nominal,40],[80,40]];h.u.mem_write(poly,b'\0'*128);h.w(poly,scale[0]);h.w(poly+4,scale[1]);h.w(poly+8,ptr+f['source_byte_offset']);h.call(0x419d60,[poly,55*65536,55*65536]);h.w(poly+0x5c,9);h.w(poly+0x64,0x44)
    for i,point in enumerate(quad):
     for j,value in enumerate(point):h.w(poly+0x2c+i*8+j*4,value)
    h.u.mem_write(0x4606f0,b'\0'*76800);h.call(0x41a790,[poly]);screen=Image.frombytes('P',(320,240),bytes(h.u.mem_read(0x4606f0,76800)));screen.putpalette([v for color in rgb for v in color]);output=screen.transpose(Image.Transpose.FLIP_TOP_BOTTOM).convert('RGBA').tobytes();primary_rasters.append({'arena':arena,'species':species,'frame':frame_index,'geometry':{'quad':quad,'scale':scale,'scaled':True,'flags':4,'uvMax':55*65536,'offset':f['source_byte_offset'],'stride':512},'outputRgbaSha256':hashlib.sha256(output).hexdigest()})
  cases.append(record);print('loaded',arena,path.name,'preview matches',same,record.get('frame0Differences'),flush=True)
report={'humanFirst':args.human_first,'roster':[item[0] for item in chars],'primaryRasters':primary_rasters,'scope':__doc__,'executable_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':cases}
if args.dump_indices:report['bitmaps']=bitmaps
if args.output:report['atlases']=atlases;args.output.write_text(json.dumps(report,separators=(',',':'))+'\n')
else:
 (root/'analysis/native_sprite_asset_loading.json').write_text(json.dumps(report,indent=2)+'\n')
 (root/'tests/fixtures/native-primary-real-sprites.json').write_text(json.dumps({'atlases':atlases,'cases':primary_rasters},separators=(',',':'))+'\n')
print({'realSpriteRasters':len(primary_rasters),'nativeAtlases':len(atlases)})
