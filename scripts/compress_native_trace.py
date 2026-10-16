#!/usr/bin/env python3
"""Wrap an unchanged native JSON trace in a small hash-checked test fixture."""
from pathlib import Path
import sys,json,zlib,base64,hashlib
if len(sys.argv)!=3:raise SystemExit('Usage: python3 scripts/compress_native_trace.py INPUT.json OUTPUT.json')
source=Path(sys.argv[1]).read_bytes();json.loads(source)
Path(sys.argv[2]).write_text(json.dumps({'encoding':'zlib-base64','decodedSha256':hashlib.sha256(source).hexdigest(),'data':base64.b64encode(zlib.compress(source,9)).decode()},separators=(',',':'))+'\n')
