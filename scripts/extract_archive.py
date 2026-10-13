#!/usr/bin/env python3
"""Safe extraction without running original code; preserve ZIP hash and per-file hashes."""
import zipfile,pathlib,hashlib,json,sys
root=pathlib.Path(__file__).resolve().parents[1]
p=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '/Users/haik/Downloads/Microsoft Manic Marbles.zip')
with zipfile.ZipFile(p) as z:
 for i in z.infolist():
  name=pathlib.PurePosixPath(i.filename)
  if name.is_absolute() or '..' in name.parts:raise ValueError('Unsafe archive path')
 z.extractall(root/'original')
 rows=[{'path':i.filename,'size':i.file_size,'sha256':hashlib.sha256(z.read(i)).hexdigest()} for i in z.infolist() if not i.is_dir()]
(root/'analysis').mkdir(exist_ok=True)
(root/'analysis/archive_inventory.json').write_text(json.dumps(rows,indent=2))
(root/'analysis/archive_sha256.txt').write_text(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n')
