#!/usr/bin/env python3
"""Read original PE audio tables and inventory every supplied WAV; no guesses from filenames."""
from pathlib import Path
import json,struct,hashlib,wave,html,base64
import pefile
root=Path(__file__).resolve().parents[1]
p=pefile.PE(str(root/'original/Mmarbles/App/marbles.mmb'))
def ints(va,n):return list(struct.unpack('<'+'I'*n,p.get_data(va-p.OPTIONAL_HEADER.ImageBase,n*4)))
def strings(va,n):return [p.get_string_at_rva(v-p.OPTIONAL_HEADER.ImageBase).decode('ascii') for v in ints(va,n)]
tables={'gui_0x44ded0':strings(0x44ded0,9),'species_to_gui_0x44def8':ints(0x44def8,9),'species_win_0x44dea0':strings(0x44dea0,9),'species_intro_0x44de08':strings(0x44de08,9),'gameplay_0x44de30':strings(0x44de30,26)}
m=json.loads((root/'analysis/asset_manifest.json').read_text())
records=[]
for r in m['resources']:
 if r['type']!='WAV':continue
 record=dict(r);record['origin']='embedded';record['source']='assets/'+r['path'];records.append(record)
for r in m['external_app_files']:
 if r['path'].lower().endswith('.wav'):
  record=dict(r);record.update(name=Path(r['path']).name,origin='external',source='original/'+r['path']);records.append(record)
for r in records:
 with wave.open(str(root/r['source']),'rb') as w:
  r['pcm_sha256']=hashlib.sha256(w.readframes(w.getnframes())).hexdigest()
for r in records:
 r['pcm_matches']=[q['name'] for q in records if q is not r and q['pcm_sha256']==r['pcm_sha256']]
 if r['origin']=='external':r['assignment']='External supplied sample; no active menu mapping established. Do not assign by filename.'
 elif r['name']=='GUISONG':r['assignment']='GUI loop: title, setup and post-game; 0x4269c0, 0x42d5b0, 0x405410.'
 elif r['name'].endswith('_WIN_VOCAL'):r['assignment']='Winner voice: round score after 2000 clock units; victory after 1000. 0x41ef40, 0x41bc50, 0x42d780.'
 elif r['name'].endswith('_VOCAL'):r['assignment']='Character confirmation (0x41f540/0x42d430); also original camera introduction (0x42e7e0/0x42d6b0).'
 elif r['name']=='CLACK':r['assignment']='Menu focus navigation, 0x42b770/0x42b800; also gameplay table ID15.'
 elif r['name']=='SPIT':r['assignment']='Automatic/CPU selection roulette 0x41f540/0x42ad90; also gameplay ID6.'
 elif r['name']=='BUMPER1':r['assignment']='Field selection exit, 0x42ad90; also gameplay ID11.'
 elif r['name']=='YIKES':r['assignment']='Rejected unavailable/duplicate character, 0x41f540; also gameplay ID3.'
 elif r['name']=='SELECT':r['assignment']='Embedded resource, not in recovered GUI or gameplay tables. No active audio call established; SELECT string at 0x4378e0 is a keyboard label, not proof of playback.'
 else:
  idx=tables['gameplay_0x44de30'].index(r['name']);r['assignment']=f'Gameplay table ID{idx}; not evidence of a menu role.'
report={'binary_sha256':hashlib.sha256((root/'original/Mmarbles/App/marbles.mmb').read_bytes()).hexdigest(),'tables':tables,'embedded_count':sum(r['origin']=='embedded' for r in records),'external_count':sum(r['origin']=='external' for r in records),'files':records}
(root/'analysis/audio_audit.json').write_text(json.dumps(report,indent=2)+'\n')
(root/'outputs/AUDIO_MANIFEST.json').write_text(json.dumps(report,indent=2)+'\n')
parts=['<!doctype html><html lang="en"><meta charset="utf-8"><title>Marbles audio audit</title><style>body{font:16px system-ui;max-width:1000px;margin:40px auto;background:#171c22;color:#eee;padding:20px}article{padding:18px 0;border-top:1px solid #52606f}audio{width:100%}small{color:#b8c4cc}h2{margin-bottom:8px}</style><h1>Original audio: 65 WAV files</h1><p>36 embedded resources and 29 external samples. These are unmodified recordings. Assignments below distinguish code evidence from unassigned samples. No automatic playback.</p>']
for r in records:
 data=base64.b64encode((root/r['source']).read_bytes()).decode()
 parts.append(f'<article><h2>{html.escape(r["name"])}</h2><small>{r["origin"]} · {r["duration_seconds"]:.3f}s · {r["sample_rate"]}Hz · {r["channels"]} channel(s) · {r["sample_width"]*8}-bit</small><p>{html.escape(r["assignment"])}</p><audio controls preload="none" src="data:audio/wav;base64,{data}"></audio></article>')
parts.append('</html>');(root/'outputs/AUDIO_CATALOG.html').write_text('\n'.join(parts))
print('Audited',len(records),'files; external PCM matches:',[(r['name'],r['pcm_matches']) for r in records if r['origin']=='external' and r['pcm_matches']])
print('Durations:',[(r['name'],round(r['duration_seconds'],3)) for r in records if r['name'] in ['GUISONG','SONG1','SONG2','SONG3']])
