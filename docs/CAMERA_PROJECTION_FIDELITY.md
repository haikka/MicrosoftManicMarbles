# Camera projection recovery — v0.40.0

The browser now projects arena geometry with the original fixed-point look-at matrix and perspective calculation. This replaces the hand-tuned `12.4 / (1 - y*.023)` projection. The normal opening pose shows a larger field, stronger perspective and depth-dependent height scaling. Gameplay state and collision coordinates are unchanged.

## Evidence

`scripts/emulate_camera_projection.py` executes the supplied executable in Unicorn using the shared memory-only harness. Allocation for the camera constructor is supplied; camera/math/projection routines run their original instructions. No Windows startup or complete native scene is run.

- `0x414760`: camera construction, identity matrix, up vector and focal value `0x1e00000` (480 in16.16).
- `0x41d5c0` setup sequence: eye `(0,15,22)`, target zero, then `0x420ba0` and `0x41c9d0`.
- `0x42eec0`: scene eye `(0,20,19)`, target `(0,1,0)`, two `0x420d10` calls, matrix update, then up-vector update. The order matters: the retained up vector differs from the matrix's normalized vertical basis.
- `0x42e690`: the introductory camera returns to eye `(0,20,19)` and target zero before ordinary play. This pose is used by the browser. Introductory camera movement is not implemented.
- `0x41c9d0`: integer look-at construction. Camera normalization takes the truncated square root of a fixed-point squared sum, shifts it left8, takes an integer reciprocal and multiplies each component separately. It is distinct from velocity normalization.
- `0x420c30`: perspective table, denominator starting `0x1040`, advancing `0x8000`, entries shifted left6.
- `0x41d030`, `0x40b230`, `0x40da20`, `0x41d210`: actual zero-rotation mesh transform and projection. The table-byte-offset mask is `0xfffffe7f`; ordinary continuous `focal / depth` does not reproduce its quantization. Out-of-table depths use signed division with a wrapped `depth <<10` denominator and a final left shift10.
- `0x4050e0` calls `0x41dd40` for the320×240 software buffer. The copy starts at source row239 and walks backward into the DirectDraw destination. A separately executed4×3 copy returns rows `[8..11], [4..7], [0..3]`, confirming reversal. Browser point coordinates use `239 - nativeY /65536`.

`tests/fixtures/native-camera-projection.json` records the executable hash, constructor/setup state,24 poses,2,736 projected vertices,20 boundary/slow-path vertices and the row-copy result. Tests compare every matrix element and projected integer. Negative/near-zero depths are math tests only; they do not establish native clipping behavior. The full rasterizer still truncates/clips polygons differently from Canvas.

## Integration and limits

`outputs/browser/camera.mjs` provides the verified non-orbital camera matrix and projection helpers. `render.mjs` uses the recovered normal opening matrix for floor tiles, platforms, bumpers, rails, actors and effects. The sprite size normalization remains the previous browser adaptation in this checkpoint. At greater height, perspective now changes scale as well as position.

This is not an exact native rendering port. Remaining work includes:

- Translate tracking/pan/zoom (`0x42e1e0`, `0x42d9e0`, `0x42e0c0`) using the original stored projected player vertices and pre-player callback ordering. The source tracks the first mesh vertex; substituting a newly projected browser sprite corner would be a different algorithm.
- Intro, victory and nuke camera motion, including screen shake.
- Original player rectangle generation (`0x419220`/`0x419e90`), sprite deformation, depth sorting and secondary layers.
- Exact arena mesh variations and transforms, clipping, texture orientation, raster edge rules, lighting and parallax.

The comparison image in `outputs/CAMERA_PROJECTION_COMPARISON.png` contains identical frozen browser scenes before/after, not screenshots from the running original. Some outer arena geometry is clipped at the opening pose; no artificial fit-to-field zoom was added to hide this. Native scene camera motion may change the visible field later.
