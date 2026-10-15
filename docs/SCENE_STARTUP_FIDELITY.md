# Complete arena startup and bounded scene updates — v0.48.0

This extends the earlier isolated comparisons to actual scene construction and repeated input/list updates. The supplied executable runs in Unicorn with original gameplay routines; this is not a Windows launch or evidence of original wall-clock timing.

## Experiment and scope

`scripts/emulate_scene_startup.py` executes all three original arena constructors (`0x439820`, `0x40c5a0`, `0x420df0`), actual camera/player/playfield/hazard construction, object insertion, AI initialization, global input polling `0x425420` and the real object manager `0x439140`. All four human-character choices are exercised, with the other three species in original slot order. Each case runs240 updates:12 openings /2,880 updates.

Actual CRT RNG executes throughout. A prior shared random sample plus four constructor-time AI deadline draws agree with the browser's initialization. Constructors produce16,11,7 list objects in Bumpers,4 Corners,Trap Door respectively: controller priority`0x40`, playfield`0x60`, four player objects`0x100`, then the arena's default`0x1000` hazards. This bounded initialization contains no additional decorative object constructors consuming unexplained random draws.

Boundaries are explicit: bitmap loading supplies nine valid allocations rather than loading pixels; HUD allocation is supplied; Windows audio/voice, path/debug formatting, palette-table generation and depth-list insertion/reordering/removal are bypassed. Real sprite animation callbacks, transforms/projection, AI, contact callbacks, ability constructors, physics, effect creation, arena control and object traversal execute. Slot0's keyboard device is temporarily replaced with neutral input during polling and restored as a human device before controller updates. No gameplay helper or random return is substituted. The12 initializations/openings account for3,283 recorded CRT draws (plus the supplied prior shared sample for each case).

All2,880 browser updates now match the recorded seed, camera eye/target/matrix, each live actor's XYZ position, direction/scalar, velocity, queued impulse, four action counters, navigation context, heading and cached first projected vertex. Native null player slots are checked against browser elimination. This is a bounded match with neutral human input and one seed; it is not exhaustive whole-game equivalence. Source raw activity flags and every secondary object field are recorded/partially inspected but are not all compared in this regression.

## Corrections exposed by integration

### Glass chips and random consumption

The first Bumpers divergence occurred at update87: impact callback `0x43ac10` creates one chip above speed`0x2666`, another above`0x451e`. Constructor `0x43b320` takes three CRT draws for spin. `nativeGlassImpact` already reported this chip count, but the browser ignored it. That shifted all later shared random values and CPU choices.

The browser now creates retained chip states and consumes those draws immediately at the original contact point. Birth position, XYZ velocity, spin, four-vertex shape, gravity, rotation and deferred removal follow actual constructor/flight `0x43b1f0`. Birth traversal uses the established cached-next rule, including delayed first update from the last player when appropriate. Non-solid chips do not alter body collision forces.

A separate64-constructor /1,088-flight comparison matches those states and all native projected vertices. `camera.mjs` now also contains verified original object rotation/matrix multiplication and mesh projection. The chip pixels are **not yet drawn in gameplay**: the original glass primitive uses a source mask to remap destination palette indices rather than painting the preview's RGB colors. Adding arbitrary colored triangles would misrepresent that effect. Shader/raster recovery remains work.

### CPU neutral input was accidentally auto-aimed

The keyboard helper that aims at a nearby opponent on neutral input had also been applied to CPUs. The original routines have specific neutral behavior:

- Bertha's `0x418c50` rejects neutral acquisition and does not spawn a bubble or reset the offense counter.
- Schreck's `0x416f60` can continue its action without a direction, but has no acquired victim to push. The browser incorrectly substituted a directional sector and hit nearby opponents.
- Wiggly's spit and charge retain the acquisition sentinel angle`-0x10000`; Pete's milk constructor explicitly converts that sentinel to angle0. These are now preserved for CPUs.

The human keyboard convenience remains an explicit adaptation. CPU action outputs are no longer silently transformed into assisted keyboard attacks.

### Schreck's final pulse

Continuation `0x417110` stops only when the offense counter is **less than** reset minus window. Equality still calls the scream pulse. The browser used a separate positive-duration timer and omitted this final update. It now follows the native counter condition, including held continuation and release. This corrects one update of actual force; no force/range multiplier was introduced.

### Charge afterimages affect camera state

`0x417310` emits guided-charge afterimages on even ticks. `0x430b30` keeps the pre-integration pose, copies the previous sprite and shares the owner's transform. Callback `0x430990` projects that historical pose, restores the owner's physical XYZ, and **leaves the shared projected vertices overwritten**. Thus the next ordinary camera update can see an older screen position paired with the owner's current world position.

The browser previously recomputed every cached projection after the entire scene update, erasing this side effect. It now retains afterimage state, birth/deletion timing and LIFO updates, and preserves the overwritten first vertex. Normal player callbacks update their projection at their own presentation stage. This fixes two later4 Corners camera divergences without changing the camera's recovered tracking formula.

Afterimage sprite pixels/brightness remapping are not yet rendered. Their camera side effect is integrated and compared against original full-scene execution. Owner deletion/transform reuse and winner-stage non-player scheduling still require broader testing.

## Reproduction

```
work/venv/bin/python scripts/emulate_glass_shards.py
work/venv/bin/python scripts/emulate_scene_startup.py
node --test tests/glass-shards-fidelity.test.mjs tests/scene-startup-fidelity.test.mjs
```

The scene harness hooks only the listed boundaries and observational RNG return address, rather than every instruction. This keeps expanded native runs practical. Original executable SHA256: `e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46`.

All251 source and portable tests pass. The216 full-match browser scenarios complete17,651,931 stability checks; these are separate from the native comparisons.

## Remaining defensible work

Extend scene updates past these openings, add deliberate human input/ability combinations and multiple seeds, and compare later eliminations/Second Chance/winner/late-round scheduling. Recover glass palette masking, visible afterimages and remaining secondary effects. Original Windows timing, full asset mixing/lighting/rasterization, rare team/draw rules and complete runtime equivalence remain unverified. This checkpoint does not complete the persistent goal.
