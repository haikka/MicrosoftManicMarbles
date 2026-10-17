# Winner scene continuation — v0.68.0

The winner celebration now keeps the original secondary updates running: arena mechanisms, retained projectiles/effects and afterimages. It adds the original rising-character trail every fourth global update during rise/departure. Winner movement, animation clock gates and final hold keep their recovered rules; no artificial spinning delay is added.

## Recovered scheduling

The actual scene controller changes the surviving actor's callback to `0x416640`, followed by `0x416530`, screen placement and the external bitmap animation. The object manager `0x439140` keeps traversing its list. It does not freeze arena/effect callbacks when a winner is selected.

Rise and departure call afterimage constructor `0x430b30` when `(tick & 3) == 0`. The copy uses the newly projected position/rectangle but the primary source frame from before its subsequent rolling-animation callback. Rise first resets scale fields to 256; the projection may update those fields, but the winner then clears the scaling flag before copying. The copied UV flags matter: the first trail may retain ordinary flag 4; later trails copy cleared flags. Rendering every copy with flag 4 was incorrect for this path.

The existing native afterimage updater fades brightness by two, reprojects the stored position through the owner's retained mesh, and preserves its shared-projection side effect. A new image updates immediately while a following priority-200 controller still makes it reachable. After those controllers disappear, insertion before the manager's cached next pointer defers its first callback. When rise passes Z=20, `0x404630` marks Second Chance objects `0x4000..0x4009` for removal. The browser now removes their scheduled bindings at that point.

Primary draw depth is sampled before movement during rise, after movement during departure, and set to `0x10000000` for placement. The first ordinary-controller handoff uses the preceding cached projected vertex, including possible afterimage residue. A new controlled stale-projection case verifies this handoff instead of silently recomputing the point.

## Related corrections

`0x40efa0` continues polling a sole surviving CPU: it chooses a waypoint using the shared frame random, sets navigation state `0x1000`, and consumes one CRT random for a tick+90..153 deadline. The browser's early return omitted these writes/random consumption. Ninety-six actual native wrapper cases verify the replacement. It produces a neutral input mask; this is not a stronger opponent or a balance change.

Full scene phases exposed a separate integration mistake: the browser used rolling-history scale `0x28f` for Bumpers. The supplied arena constructor `0x439820` uses `0x41df30`'s `0x20`. The previously attributed initializer `0x426180` belongs to a different surface path. Correcting the selected scale fixes animation drift beginning at update 3, without changing physical acceleration, collision forces or cooldowns. See ROLLING_ANIMATION_FIDELITY.md.

The browser can continue keyboard Second Chance controls during the early celebration while the original controller still exists. After the winner clears its action flags, its own milk projectile is released even if the raw attack key is held. Sound events from continuing arena callbacks are forwarded through the existing audio interface.

## Evidence and limits

Three original complete mixed-input runs cover all trial arenas: 4667 updates, including 1009 winner updates and 1945 retained afterimage observations. The state comparison performs 163,740 assertions; its report records the current browser-module hashes in analysis/native_winner_scene_checks.json. Tests compare ordinary positions, motion, queued forces, cooldowns, targeting/capture flags, AI navigation and cached projections in addition to seeds and rolling phases; then winner position/phase/flags/quad/priority/camera, completion, copied ghost frame/flags/scales/brightness/age/depth/rectangle, and continued platform, bumper, glass and Trap Door state.

Seven actual Renderer arena/primary/trail RGBA frames match original node-order raster replay. Arena-only replay first matches the saved native framebuffer hashes. These references include the winner primary sprite and its trails; other auxiliary overlays/HUD and arbitrary global tie-history combinations are outside the pixel proof.

The existing controlled winner/camera fixture expands to 13 cases / 4460 original updates, including a stale projected vertex at handoff. CRT clock is explicitly supplied. The complete scene experiment supplies a clock of `5000 + floor(tick*1000/36)` and actual external winner bitmap bytes at the file-loader boundary; allocator, bitmap-loading and sound/DirectDraw boundaries retain the existing harness limits. This is actual x86 scene-manager execution, not a complete Windows runtime or proof of original wall-clock cadence.

Global palette changes on remaining geometry during the final bitmap phase, unusual winner/nuke overlap, arbitrary auxiliary/global draw ordering and draw/nuke presentation retain their documented limits. These comparisons do not establish arbitrary full-game framebuffer identity.

## Reproduction

`scripts/emulate_scene_startup.py --ending` enables the controlled clock and winner-file boundary, records extra primary/effect fields and stops on the original completion flag. It requires explicit output, arena, character and draw-list options, preserving baseline fixtures. Exact run configurations are retained in the raw `work/native-winner-scene{1,5,8}.json` reports.

Run `scripts/build_winner_scene_fixture.py`, then `node scripts/compare_winner_scene.mjs` or the portable `tests/winner-scenes-native.test.mjs`. `scripts/emulate_solo_cpu.py` reproduces the surviving-CPU wrapper cases. `scripts/emulate_winner_sequence.py` reproduces the expanded camera/primary sequence fixture.

## Release validation

All 323 source tests and all 323 portable-package tests pass. The 216-scenario browser stability matrix also passes (17,723,812 finite-state checks, 34 draws and 17 nuke scenarios); it is not an original-runtime equivalence proof. The rebuilt standalone module passes its syntax check. Real Canvas matches all seven winner reference frames without warnings/errors. Standalone startup, keyboard selection, an entire default round through the draw result, next-round navigation, and a natural Bertha victory through the original result artwork with exactly one point awarded also ran without console warnings/errors. Originals retain their recorded SHA-256 hashes.

Superseded portable and syntax test copies were removed, retaining one current copy. The three new raw winner traces are active research evidence, rather than redundant per-checkpoint test copies.
