#!/usr/bin/env python3
"""Losslessly archive six completed native traces, checking fixture provenance.

Preview by default. --apply creates/verifies gzip archives before removing raw
copies; --restore restores verified raw copies without deleting their archives.
No original files, tools, credentials, generated fixtures or other work files
are selected. Gzip CRC and uncompressed SHA-256 are checked in full.
"""
from pathlib import Path
import argparse,gzip,hashlib,json,os,shutil,subprocess,tempfile
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__);mode=parser.add_mutually_exclusive_group();mode.add_argument('--apply',action='store_true');mode.add_argument('--restore',action='store_true');args=parser.parse_args()
def digest(path,compressed=False):
 total=0;sha=hashlib.sha256()
 with (gzip.open(path,'rb') if compressed else path.open('rb')) as source:
  for block in iter(lambda:source.read(1024*1024),b''):sha.update(block);total+=len(block)
 return sha.hexdigest(),total
def originals():
 sha=hashlib.sha256()
 for path in sorted((root/'original').rglob('*')):
  if path.is_file() and not path.is_symlink():sha.update(str(path.relative_to(root/'original')).encode()+b'\0'+bytes.fromhex(digest(path)[0]))
 return sha.hexdigest()
expected={}
for fixture,prefix in [('native-winner-scenes','native-winner-scene'),('native-nuke-scenes','native-nuke-neutral')]:
 for case in json.loads((root/f'tests/fixtures/{fixture}.json').read_text())['cases']:expected[root/f"work/{prefix}{case['arena']}.json"]=case['traceSha256']
assert len(expected)==6
before=originals();head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root).decode().strip();rows=[]
for raw,sha in expected.items():
 archive=Path(str(raw)+'.gz');assert raw.parent==root/'work' and not raw.is_symlink() and not archive.is_symlink();assert subprocess.run(['git','check-ignore','-q',str(raw.relative_to(root))],cwd=root).returncode==0
 if raw.is_file():raw_sha,size=digest(raw);assert raw_sha==sha,(raw,'differs from existing fixture provenance')
 else:raw_sha,size=digest(archive,True);assert raw_sha==sha
 if archive.exists():assert digest(archive,True)==(sha,size),(archive,'does not match uncompressed trace')
 if args.apply:
  if not archive.exists():
   temp=None
   try:
    with tempfile.NamedTemporaryFile(dir=raw.parent,prefix=raw.name+'.archive-',suffix='.tmp',delete=False) as target:
     temp=Path(target.name)
     with raw.open('rb') as source,gzip.GzipFile(filename='',mode='wb',compresslevel=6,fileobj=target,mtime=0) as compressed:shutil.copyfileobj(source,compressed)
    assert digest(temp,True)==(sha,size);os.replace(temp,archive);temp=None
   finally:
    if temp is not None:temp.unlink(missing_ok=True)
  assert digest(archive,True)==(sha,size)
  if raw.exists():raw.unlink()
 if args.restore and not raw.exists():
  assert digest(archive,True)==(sha,size)
  with raw.open('xb') as target,gzip.open(archive,'rb') as source:shutil.copyfileobj(source,target)
  assert digest(raw)==(sha,size)
 rows.append({'rawPath':str(raw.relative_to(root)),'archivePath':str(archive.relative_to(root)),'uncompressedSha256':sha,'uncompressedBytes':size,'archiveBytes':archive.stat().st_size if archive.exists() else None,'archiveSha256':digest(archive)[0] if archive.exists() else None,'rawPresent':raw.exists(),'archivePresent':archive.exists()})
assert originals()==before;assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=root).decode().strip()==head
report={'scope':__doc__,'mode':'apply' if args.apply else 'restore' if args.restore else 'preview','originalTreeSha256Unchanged':before,'gitHeadUnchanged':head,'traces':rows}
if args.apply or args.restore:(root/'analysis/research_trace_archive.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'mode':report['mode'],'traces':len(rows),'rawMiB':round(sum(r['uncompressedBytes'] for r in rows)/1024**2,1),'archiveMiB':round(sum(r['archiveBytes'] or 0 for r in rows)/1024**2,1),'rawCopiesPresent':sum(r['rawPresent'] for r in rows),'originalsAndGitHeadUnchanged':True},indent=2))
