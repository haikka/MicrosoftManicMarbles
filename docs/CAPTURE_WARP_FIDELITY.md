# Captured-character sine warp — v0.55.0

## Recovered presentation

The original captured-character effect is sprite flag `0x80`, handled by `0x41a790`. It copies nonzero source pixels into a destination displaced by two sine functions. Horizontal displacement depends on global update count and the current source V; vertical displacement depends on update count, source column and horizontal displacement. Amplitude derives from the clipped/scaled raster dimensions divided by eight. Original lookup quantization, signed fixed multiplication, strict local-coordinate gates and framebuffer row reversal are preserved.

The browser now uses this effect on the character's actual roster-remapped source sheet and native primary rectangle. The blue captured-character ellipse was a browser stand-in and is removed. Capture physics, steering, duration, force and cooldown are unchanged.

This does not yet recover the flying bubble's full native projected rectangle or all scene-object depth composition. Its source routine also uses the warp flag, but the flight renderer remains separately incomplete. No arbitrary replacement shader was added to that path.

## Independent evidence

- `scripts/emulate_capture_warp_raster.py` executes unhooked original `0x41a790` with original trig tables. **96 full indexed rasters / 7,372,800 framebuffer bytes** cover six phases, scaling, clipping, X flip and patterned transparent/nontransparent source pixels. Translated indexed and RGBA outputs match all native hashes.
- `scripts/emulate_capture_warp_flags.py` executes original attach `0x433060`, expiry `0x432eb0` and destruction `0x4334a0`. **28 callbacks** verify the shared sprite bit, including multiple overlapping attachments. List unlink/free/presentation helpers are bypassed for this isolated flag experiment; flag writes execute original code.
- An attachment sets the bit. Expiry or destruction clears it even when another attachment remains. The renderer therefore tracks the bit independently from the presence of any live capture controller. The existing **432 native manager updates** now assert that visual bit through normal motion, falling, nuke, expiry and owner removal.
- **2,666 original mixed-input scene updates** also match physical/AI/RNG/camera/temporary-force fields and capture-bit state. This contains **170 captured actor samples**. These finite comparisons do not prove every list mutation or complete framebuffer equivalence.

The shared sampler still bounds unsafe visible-buffer/source accesses in the browser. Indexed source copy is represented in RGBA; other palette-changing effects and whole-scene indexed composition remain separate work.

## Mixed-input comparison and keyboard adaptation

`emulate_scene_startup.py --input mixed` supplies diagonal/neutral directions and independently overlapping charge, jump, offense and defense keys. The Bertha / seed213 / later-round1 run stops after 673 Bumpers, 793 4 Corners and 1200 Trap Door updates.

Neutral human keyboard aim assistance is a deliberate browser adaptation. For example, original `0x418c50` rejects a bubble press with no direction, while the browser's human controls permit it. The replay API now accepts `keyboardAssistance:false` to check original controls without removing the default keyboard convenience. Tests cover both modes. This diagnostic option is not a new in-game setting or a claim that assisted neutral input matches the original.

Reproduce:

```
work/venv/bin/python scripts/emulate_scene_startup.py --character 5 --seed 213 --ticks 1200 --round-count 1 --input mixed --stop-at-winner --output work/native-bertha-mixed213.json
node scripts/compare_native_scene.mjs work/native-bertha-mixed213.json analysis/native_scene_bertha_mixed213_check.json --native-controls
```

The compressed fixture preserves the raw native trace SHA256 and is verified before replay. The comparison report explicitly records assistance disabled, trace hash and capture sample count. Existing scripted comparisons retain their prior defaults; the CLI never silently selects a different control mode based on profile.

## Browser verification

`python3 scripts/build_capture_warp_proof.py` builds an explicit frozen comparison from the current modules. Its button recreates the actual mixed-input states at Bumpers110 and Trap Door260, drawing each with distortion disabled/enabled. Browser verification rendered both captured sprites without warnings/errors, with warm frame averages approximately6 ms. `outputs/CAPTURE_WARP_BROWSER_PROOF.png` records the result. These are reconstructed browser scenes, not original Windows screenshots.

Remaining work includes native flying-bubble projection/warp, capture-overlay ordering against other objects, other special sprite flags, glass fragments, full mesh/depth rendering, winner secondary scheduling and original runtime cadence. The persistent goal remains active.

## Checkpoint gates

277 source tests and277 portable-source tests pass. The216-scenario stability matrix passes17,729,476 checks with unchanged outcomes from v0.54.0. Standalone module syntax passes. Browser capture proof shows both actual captured states and no warnings/errors. Original source sheets/palette inputs are unchanged; native capture raster/flag fixtures are independently generated from the preserved executable. Direct file-protocol launch remains unverified because the available browser tool permits HTTP/HTTPS only.
