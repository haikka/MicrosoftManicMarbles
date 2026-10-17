# Original arena raster references — v0.58.0

> Historical checkpoint report. Its remaining-work statements describe that version, not the current build. See FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for the current assessment.


The original executable now produces complete arena raster reference frames in memory emulation. This is a substantial improvement in available evidence, not a claim that the browser already uses the complete original renderer or that the original Windows game has been run.

## Recovered path

`scripts/emulate_scene_startup.py --draw-list` executes original draw-list insertion, reprioritization and removal, depth calculations and quad binding. `--render-tick` executes actual traversal `0x423b90` and its raster callbacks. The original startup range `0x41d629..0x41d6c9` initializes reciprocal tables and framebuffer row offsets; the actual original palette/shade tables and converted bitmap indices supply the renderer inputs.

Observed paths include transparent textured quads (`0x407010`), opaque textured quads (`0x407ef0`), destination-palette masks (`0x408e10`) and primary sprite/mask/warp rasterization (`0x41a790`). Opaque quad rendering is not per-vertex lighting; zero-valued source pixels still overwrite the destination. This distinction matters when reproducing floors, walls and panels.

The saved data includes 27 original-converted bitmap buffers (three arenas, human-first roster 5/0/2/8), full playfield atlases, source offsets, UV pairs, flags, sorted draw nodes, camera/actor state and raw object meshes. Observed geometry bindings record the actual projected-buffer addresses and vertex indices used by indexed quads, direct quads and billboards. Meshes include the 81-vertex floor and separate platform, bumper, glass and door geometry. These supply a defensible route to replacing the browser's approximate arena polygons.

## Controlled references

Three later-round mixed-input scenes, seed 213, Bertha human, update 90:

| Arena | Native draw nodes | Visible nodes |
|---|---:|---:|
| Bumpers | 118 | 103 |
| 4 Corners | 110 | 85 |
| Trap Door | 96 | 77 |

`outputs/NATIVE_RENDER_REFERENCES.html` displays the three frames. The scene's sampled gameplay/AI/RNG/camera state still agrees with the browser for all 270 updates; reports are `analysis/native_render{1,5,8}_state_check.json`. Raster frames and their original-index inputs are preserved in `tests/fixtures/native-scene-render-{frames,bitmaps}.json`, with executable and buffer hashes. `analysis/native_scene_render_recovery.json` records the reference metadata. `scripts/publish_native_render_references.py` reproduces the PNGs and verifies raw-index and RGB hashes without the PE.

## Reproduction

Use the project analysis virtual environment (Unicorn/Pillow/pefile):

```sh
work/venv/bin/python scripts/emulate_sprite_asset_loading.py --human-first 5 --dump-indices --output work/native-bitmapbank5.json
work/venv/bin/python scripts/emulate_scene_startup.py --arena 1 --character 5 --seed 213 --ticks 90 --round-count 1 --input mixed --draw-list --trace-effects --bitmap-bank work/native-bitmapbank5.json --render-tick 90 --output work/native-render1.json
```

Repeat the second command for arenas 5 and 8, changing the output names accordingly. Then run `python3 scripts/build_native_render_fixture.py` and `work/venv/bin/python scripts/publish_native_render_references.py`.

## Limits and next work

Platform services are supplied by harness boundaries; resource/HUD/audio handling remains partial. These are controlled original-code rasters, not Windows runtime observations or complete game screenshots. The browser still uses approximate arena composition and shadows. Next: port and compare the fixed-point quad raster against these saved complete framebuffer references, bind the recovered meshes to live camera/arena state, and preserve native draw-list ordering. Winner secondary scheduling and other effect births require additional traces. Original frame pacing, display scaling, device behavior and final audio timing still need runtime evidence.
