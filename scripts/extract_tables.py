#!/usr/bin/env python3
from pathlib import Path
import pefile,struct,json,itertools
root=Path(__file__).resolve().parents[1];p=pefile.PE(str(root/'original/Mmarbles/App/marbles.mmb'))
def data(a,n):return p.get_data(a-0x400000,n)
def u(a):return struct.unpack('<I',data(a,4))[0]
def s(a):return data(a,200).split(b'\0')[0].decode('ascii') if a else None
def dest(a):return hex(a+5+struct.unpack('<i',data(a+1,4))[0]) if 0x401000<=a<0x402300 and data(a,1)==b'\xe9' else hex(a)
rows=[]
for i,name in enumerate(['Wiggly Squiggly','Sumo','The Schreckster','Ocu-Tron','Flu','Bertha Burp','Sherri Bomb','Ashley Char','Farmer Pete and Bessie']):
 base=0x44bad0+28*i;meta=[u(base+4*k) for k in range(7)];stats=list(struct.unpack('<21i',data(meta[4],84)));abilities=[dest(u(0x44bbd0+i*48+4*k)) for k in range(12)]
 r={'id':i,'name':name,'trial_playable':i in [0,2,5,8],'descriptor_va':hex(base),'sprite':s(meta[0]),'icon':s(meta[1]),'victory':s(meta[2]),'update':dest(meta[3]),'stats_va':hex(meta[4]),'stats_raw':stats,'stats_by_object_offset':{hex(0x544+4*k):v for k,v in enumerate(stats)},'ability_callbacks':dict(zip(['charge_start','charge_hold','charge_release','jump_start','jump_hold','jump_release','offense_start','offense_hold','offense_release','defense_start','defense_hold','defense_release'],abilities))};rows.append(r)
(root/'analysis/character_tables.json').write_text(json.dumps(rows,indent=2))
sets=[]
for d in sorted((root/'original/Mmarbles/App/levels').glob('level*')):
 if not d.is_dir():continue
 found={int(f.stem.split('_')[-1]) for f in d.glob('*.pal') if f.stem.split('_')[-1].isdigit()};expected={sum(1<<i for i in c) for c in itertools.combinations(range(9),4)}
 sets.append({'level':d.name,'count':len(found),'all_four_character_masks_present':expected<=found,'extra_masks':sorted(found-expected),'trial_mask':293,'trial_palette_present':293 in found})
(root/'analysis/palette_sets.json').write_text(json.dumps(sets,indent=2))
# Resolve every five-byte relative jump in the linker thunk region.
thunks={}
for a in range(0x401000,0x402300):
 if data(a,1)==b'\xe9':
  b=a+5+struct.unpack('<i',data(a+1,4))[0]
  if 0x402300<=b<0x449000:thunks[hex(a)]=hex(b)
(root/'analysis/thunks.json').write_text(json.dumps(thunks,indent=2))
print(sets)
# Gameplay resource-name table, ending before the GUI voice table.
sounds=[]
for i in range(26):
 a=0x44de30+4*i
 sounds.append({'id':i,'name':s(u(a)),'table_va':hex(a)})
(root/'analysis/sound_ids.json').write_text(json.dumps(sounds,indent=2))
