#!/usr/bin/env python3
"""Inventory immutable source tree, extract PE resources and render lossless previews."""
from pathlib import Path
import hashlib,json,struct,io,wave,collections,re
import pefile
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'; ANA=ROOT/'analysis'; OUT.mkdir(exist_ok=True); ANA.mkdir(exist_ok=True)
p=pefile.PE(str(ROOT/'original/Mmarbles/App/marbles.mmb'))
def writejson(path,obj):path.write_text(json.dumps(obj,indent=2))
def digest(b):return hashlib.sha256(b).hexdigest()
def image_info(path,record):
 try:
  im=Image.open(path);im.load();record.update(width=im.width,height=im.height,mode=im.mode)
  if path.suffix.lower()=='.bmp':record['bits_per_pixel']=struct.unpack_from('<H',path.read_bytes(),28)[0]
  dst=OUT/'previews'/Path(record['path']).with_suffix('.png');dst.parent.mkdir(parents=True,exist_ok=True);im.convert('RGB').save(dst); record['preview']=str(dst.relative_to(ROOT))
 except Exception as e:record['decode_error']=str(e)
def wav_info(b,record):
 try:
  with wave.open(io.BytesIO(b)) as w:record.update(channels=w.getnchannels(),sample_rate=w.getframerate(),sample_width=w.getsampwidth(),frames=w.getnframes(),duration_seconds=w.getnframes()/w.getframerate())
 except Exception as e:record['decode_error']=str(e)
resources=[]
for t in p.DIRECTORY_ENTRY_RESOURCE.entries:
 typ=str(t.name or t.id)
 for n in t.directory.entries:
  name=str(n.name or n.id)
  for l in n.directory.entries:
   d=l.data.struct;b=p.get_data(d.OffsetToData,d.Size);ext='.wav' if typ=='WAV' else '.dib' if typ=='2' else '.bin'
   dst=OUT/'resources'/typ/(re.sub(r'[^\w.-]','_',name)+'_'+str(l.id)+ext);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
   r={'type':typ,'name':name,'language':l.id,'rva':hex(d.OffsetToData),'file_offset':p.get_offset_from_rva(d.OffsetToData),'size':len(b),'sha256':digest(b),'path':str(dst.relative_to(OUT))}
   if typ=='2':
    hs=struct.unpack_from('<I',b)[0];bpp=struct.unpack_from('<H',b,14)[0];used=struct.unpack_from('<I',b,32)[0] if hs>=40 else 0
    offset=14+hs+(used or (1<<bpp) if bpp<=8 else used)*4
    if hs==40 and struct.unpack_from('<I',b,16)[0]==3:offset+=12
    bmp=dst.with_suffix('.bmp');bmp.write_bytes(struct.pack('<2sIHHI',b'BM',14+len(b),0,0,offset)+b);r['bmp']=str(bmp.relative_to(ROOT));image_info(bmp,r)
   if typ=='WAV':wav_info(b,r)
   resources.append(r)
external=[]
for path in sorted((ROOT/'original/Mmarbles/App').rglob('*')):
 if not path.is_file():continue
 b=path.read_bytes();r={'path':str(path.relative_to(ROOT/'original')),'size':len(b),'sha256':digest(b)}
 if path.suffix.lower()=='.bmp':image_info(path,r)
 if path.suffix.lower()=='.wav':wav_info(b,r)
 if path.suffix.lower()=='.pal':r.update(header_hex=b[:18].hex(),tail_hex=b[-16:].hex())
 external.append(r)
writejson(ANA/'asset_manifest.json',{'resources':resources,'external_app_files':external})
writejson(ANA/'pe_metadata.json',{'image_base':hex(p.OPTIONAL_HEADER.ImageBase),'entry_point':hex(p.OPTIONAL_HEADER.ImageBase+p.OPTIONAL_HEADER.AddressOfEntryPoint),'timestamp':p.FILE_HEADER.TimeDateStamp,'machine':hex(p.FILE_HEADER.Machine),'sections':[{'name':s.Name.rstrip(b'\0').decode(),'rva':hex(s.VirtualAddress),'virtual_size':s.Misc_VirtualSize,'raw_size':s.SizeOfRawData,'file_offset':s.PointerToRawData} for s in p.sections],'imports':{d.dll.decode():[{'name':i.name.decode() if i.name else i.ordinal,'address':hex(i.address)} for i in d.imports] for d in p.DIRECTORY_ENTRY_IMPORT}})
strings=[]
for s in p.sections:
 if s.Name.startswith((b'.text',b'.rdata',b'.data')):
  for m in re.finditer(rb'[\x20-\x7e]{5,}',s.get_data()):strings.append({'va':hex(p.OPTIONAL_HEADER.ImageBase+s.VirtualAddress+m.start()),'text':m.group().decode()})
writejson(ANA/'strings_addressed.json',strings)
for name,items in [('embedded',resources),('external',external)]:
 imgs=[r for r in items if 'preview'in r]; cols=5; page=40
 for k in range(0,len(imgs),page):
  rows=imgs[k:k+page]; sheet=Image.new('RGB',(1200,((len(rows)+cols-1)//cols)*190),'#252630');draw=ImageDraw.Draw(sheet)
  for i,r in enumerate(rows):
   im=Image.open(ROOT/r['preview']);im.thumbnail((230,158));x=(i%cols)*240;y=(i//cols)*190;sheet.paste(im,(x+(230-im.width)//2,y));draw.text((x+5,y+160),r.get('name',Path(r['path']).name)[:35],fill='white');draw.text((x+5,y+174),f"{r['width']} x {r['height']}",fill='white')
  dest=OUT/'contact_sheets'/f'{name}_{k//page+1}.jpg';dest.parent.mkdir(exist_ok=True);sheet.save(dest,quality=92)
print('resources',collections.Counter(r['type'] for r in resources),'external',len(external),'errors',[(r['path'],r['decode_error']) for r in resources+external if 'decode_error'in r])
