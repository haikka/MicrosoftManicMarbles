# Charge afterimage rendering

Checkpoint v0.52.0. This restores the ordinary-play charge trail's recovered mask and destination-palette effect. It does not add a translucent copy of the character. Original executable SHA256 remains `e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46`.

## Recovered behavior

- Actual constructor `0x430b30` copies the previous primary sprite frame, rectangle, scale values and scale-enable flag. It keeps the pre-integration world position and shares the owner's transform. The new object starts at age4 and brightness64.
- Callback `0x430990` increments age, reduces brightness by2, marks removal below32, projects at the saved world position using the current owner mesh width and camera, restores position/vertex count, and leaves the shared projected buffer overwritten. That physical/camera side effect was already integrated; rendering now consumes the retained visual state too.
- A constructor-created sprite can be drawn before its first manager callback. A deferred newborn therefore uses its **copied previous rectangle and brightness64**, not a newly projected rectangle or a missing frame. Constructor copies are now retained explicitly.
- Raster `0x41a790` with flag0x100 treats nonzero source pixels as a mask and replaces each destination palette index with `shade[brightness*256+destination]`. Zero source pixels leave the destination unchanged. Source color is not alpha-blended into the destination.
- Tables come from complete original `0x4058a0` execution with the three original roster293 arena palettes, including native nearest-color search. All49,920 entries match an independent integer translation. Brightness32 is RGB identity; row63 is forcibly white; row64 retains the computed +64 mapping. The full source tables remain in analysis/native_shade_palettes.json.

The full original character atlases are packaged as four exact-black/nonblack masks in native stored-row order. Frame offsets come from the existing executable-backed frame manifests, including action frames. Original `0x41e990` reserves cached key0 for exact RGB black, forces nonblack colors out of key0, and forces nonzero cache keys away from palette index0. Thus this mask is independent of palette/RGB555 cache color collisions. Original distribution files are unchanged.

## Ordering and integration

The constructor uses fixed draw priority `(((savedY+0x100000)&0xfffff804)|4)<<7`. Ordinary primary sprite priorities are computed by `0x423b00` from quantized pre-integration Y/Z, retaining the low priority bits. Normal bodies use0x3c; flatten uses10 and restores0x3c on release. Falling callbacks set priority100 or0x80000000; nuke flight updates priority after movement.

The browser retains those primary/ghost keys at their callback stages and uses them to interleave ghost shading and body drawing. Equal-priority ghost insertion is newest first, matching native sprite-list insertion. Consecutive ghosts share one framebuffer read/write, and nearest-palette RGB lookups are cached. This corrects the former Y-only body ordering for these items. Bumper mesh face ordering, rails, projectiles and other arena passes remain partly adapted; **this is not a complete native draw-list port**.

The current RGB canvas is quantized to the nearest arena palette color under each nonzero mask pixel, then receives the exact native table remap. This quantization is a **browser adaptation** required by the current RGB base renderer. On native-palette RGB input, its result matches native indexed output in all sampled rasters. Arbitrary Canvas anti-aliased/interpolated colors, hand-drawn rails and other non-native base pixels cannot establish original framebuffer identity.

Winner presentation retains its existing separate implementation. This checkpoint does not emit/update/render the original winner afterimage objects or unfreeze other scene objects during that ending. Glass fragment lifecycle/projection and palette evidence are available, but glass-fragment pixels remain a separate recovery task.

## Native verification

`scripts/emulate_afterimage_objects.py` executes64 actual births and1,088 callbacks. Only allocation is supplied; source field copies, sprite-list insertion, projection, brightness/age and transform restoration execute original instructions. Fixtures validate copied frame/rectangle/scale/scale bit, draw priority, all subsequent quads/projected vertices, lifetime and restored position/vertex count. Another128 unhooked `0x423b00` calls verify primary depth keys and retained bits.

`scripts/emulate_afterimage_raster.py` executes147 unhooked rasters with patterned indexed framebuffers and a patterned64×64 mask. It covers the17 ghost brightnesses for each arena plus96 scale/clipping/X-flip cases. Browser indexed output matches every framebuffer hash: **11,289,600 bytes compared**. A separate RGB-adapter test checks all resulting RGB/alpha values for arena-palette input. These are selected synthetic mask rasters, not full original Windows frames. Extreme unsafe source/destination accesses outside the original allocated bitmap/framebuffer are bounded in browser arrays rather than reproduced as arbitrary memory reads/writes.

Reproduce asset/raster evidence:

```
work/venv/bin/python scripts/emulate_shade_palettes.py
work/venv/bin/python scripts/emulate_afterimage_objects.py
work/venv/bin/python scripts/emulate_afterimage_raster.py
work/venv/bin/python scripts/emulate_sprite_asset_loading.py
work/venv/bin/python scripts/build_afterimage_assets.py
node --test tests/afterimage-objects-native.test.mjs tests/indexed-effects-native.test.mjs
```

The ordinary asset builder also invokes the new afterimage asset packager. Checked-in runtime tables and PNGs allow play without extracting original files or running native tools.

## Browser inspection and limits

outputs/AFTERIMAGE_BROWSER_PROOF.png shows identical frozen physical states with the effect hidden on the left and enabled on the right, for all three arenas. Its explicit comparison page measured approximately4–6ms per full rendered frame in repeated frozen-scene samples on this machine. That is a local rendering probe, not a general performance guarantee or evidence of original game cadence.

Remaining work includes full mesh/sprite draw-list equivalence, expanded primary/special-sprite sampling, capture/other auxiliary shaders, glass raster integration, winner ghost scheduling and whole-frame palette changes. Geometry/physics are unchanged by this visual implementation; existing native scene regression tests remain required. The original game has still not been run through a complete Windows gameplay session here.

The same checkpoint also ports the primary transparent sprite sampler and native-layout color atlases. See PRIMARY_SPRITE_RASTER_FIDELITY.md for27 original bitmap loads,138 real-sprite rasters, retained display-frame pointers and the remaining load-order/color-cache limitation.

## Checkpoint validation

All268 source tests and268 portable-source tests pass. The216-scenario stability matrix completes17,690,444 checks with the same physical outcomes as the preceding build. The browser comparison confirms12/12 PNG-decoded atlas RGBA hashes exactly match the native loader outputs. Standalone module syntax passes. The served packaged game reaches gameplay and accepts charge/attack controls without browser console errors. Direct file-protocol launch was blocked by the browser tool's HTTP/HTTPS-only URL policy and is not claimed as verified.
