#!/usr/bin/env python3
"""Copy final reports/manifests into the user-facing outputs directory."""
from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1];out=root/'outputs';out.mkdir(exist_ok=True)
for p in (root/'docs').glob('*.md'):shutil.copy2(p,out/p.name)
for name in ['asset_manifest','frame_manifest','character_tables','sound_ids','validation']:
 shutil.copy2(root/f'analysis/{name}.json',out/f'{name.upper()}.json')

# Structured manifest for the independently decoded in-game winner animations.
if (root/'analysis/native_winner_animation.json').exists():
 shutil.copy2(root/'analysis/native_winner_animation.json',out/'WINNER_ANIMATION_MANIFEST.json')

if (root/'analysis/winner_browser_assets.json').exists():
 shutil.copy2(root/'analysis/winner_browser_assets.json',out/'WINNER_BROWSER_ASSETS.json')
