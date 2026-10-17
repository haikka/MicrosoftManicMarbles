#!/usr/bin/env python3
"""Remove only recognized, reproducible copies in the ignored work directory.

Dry run by default. Keeps the newest portable test extraction and standalone
syntax snapshot. Never selects original/, outputs/, Git, credentials, virtual
environments, native traces, decompiler projects or the installed Ghidra tools.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,shutil,subprocess
root=Path(__file__).resolve().parents[1];work=root/'work'
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true');parser.add_argument('--prune-expanded-wine',action='store_true',help='Remove the failed experimental Wine app only when its verified original installer is retained');args=parser.parse_args()
def size(path):
 if path.is_symlink():return path.lstat().st_size
 if path.is_file():return path.stat().st_size
 return sum(p.lstat().st_size for base,dirs,files in os.walk(path,followlinks=False) for p in [*(Path(base)/n for n in files),*(Path(base)/n for n in dirs if (Path(base)/n).is_symlink())])
def digest_original():
 digest=hashlib.sha256()
 for p in sorted((root/'original').rglob('*')):
  if p.is_file() and not p.is_symlink():digest.update(str(p.relative_to(root/'original')).encode()+b'\0'+hashlib.sha256(p.read_bytes()).digest())
 return digest.hexdigest()
candidates=[];kept=[];skipped=[]
portable=sorted((p for p in work.glob('portable-v*') if p.is_dir() and not p.is_symlink()),key=lambda p:p.stat().st_mtime,reverse=True)
retained_portable=False
for p in portable:
 if {q.name for q in p.iterdir()}!={'README.md','marbles-browser','tests'}:skipped.append({'path':str(p.relative_to(root)),'reason':'Unrecognized contents'});continue
 if not retained_portable:kept.append(str(p.relative_to(root)));retained_portable=True;continue
 candidates.append((p,'Obsolete extracted portable test package'))
snapshots=sorted((p for p in work.glob('standalone-v*.mjs') if re.fullmatch(r'standalone-v[0-9]+[a-z-]*\.mjs',p.name) and p.is_file() and not p.is_symlink()),key=lambda p:p.stat().st_mtime,reverse=True)
if snapshots:kept.append(str(snapshots[0].relative_to(root)))
candidates.extend((p,'Obsolete generated standalone syntax snapshot') for p in snapshots[1:])
ghidra_zip=work/'ghidra.zip';ghidra=work/'tools/ghidra_12.1.4_PUBLIC'
if ghidra_zip.is_file() and not ghidra_zip.is_symlink() and (ghidra/'ghidraRun').is_file() and (ghidra/'Ghidra/Features/Decompiler/os/mac_x86_64/decompile').is_file():candidates.append((ghidra_zip,'Redundant installer; working Ghidra and built decompiler retained'))
if args.prune_expanded_wine:
 archive=work/'wine-runtime/wine-stable.tar.xz';app=work/'wine-runtime/Wine Stable.app'
 if archive.is_file() and hashlib.sha256(archive.read_bytes()).hexdigest()=='b50dc50ec7f41d58b115a6b685d4d1315ba3c797bd3aa0f49213f2703cb82388' and app.is_dir() and not app.is_symlink():
  candidates.append((app,'Unused expanded Wine experiment; verified installer, failure logs and metadata retained'));kept.append(str(archive.relative_to(root)))
 else:skipped.append({'path':str(app.relative_to(root)),'reason':'Missing or unverified restoration archive'})
report={'scope':__doc__,'applied':args.apply,'projectBytesBefore':size(root),'keptNewestCopies':kept,'skipped':skipped,'candidates':[{'path':str(p.relative_to(root)),'bytes':size(p),'reason':reason} for p,reason in candidates]};report['candidateBytes']=sum(c['bytes'] for c in report['candidates'])
if args.apply:
 original_before=digest_original();head_before=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root).decode().strip()
 for p,reason in candidates:
  assert p.parent==work or p==work/'wine-runtime/Wine Stable.app';assert not p.is_symlink();assert subprocess.run(['git','check-ignore','-q',str(p.relative_to(root))],cwd=root).returncode==0
  if p.is_dir():shutil.rmtree(p)
  else:p.unlink()
 original_after=digest_original();assert original_after==original_before;assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=root).decode().strip()==head_before
 report.update(originalTreeSha256Before=original_before,originalTreeSha256After=original_after,gitHeadUnchanged=head_before,projectBytesAfter=size(root));destination=root/'analysis/workspace_cleanup.json'
 if destination.exists():
  previous=json.loads(destination.read_text());history=previous.pop('previousRuns',[]);report['previousRuns']=[*history,previous]
 destination.write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'applied':args.apply,'candidateCount':len(candidates),'candidateMiB':round(report['candidateBytes']/1024**2,1),'projectMiBBefore':round(report['projectBytesBefore']/1024**2,1),'projectMiBAfter':round(report.get('projectBytesAfter',report['projectBytesBefore'])/1024**2,1),'kept':kept,'skipped':skipped},indent=2))
