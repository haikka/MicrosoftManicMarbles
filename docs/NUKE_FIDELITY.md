# Nuke flight, actor motion and round end — build 0.19.0

The late-round nuke no longer routes all actors through the browser's generic gravity fall/removal path. Native flight math, blast-entry direction/speed, post-blast actor motion and the separate scene-ending delay now have original-code fixtures and runtime translations.

## Recovered behavior

- Round manager0x42e1e0 creates the nuke at tick3900. Constructor0x436640 starts its height at0xa0000, amplitude at0x11a9 and, on Trap Door, Y at0x40000. The existing browser startup values agree.
- Flight0x436290 uses the original sine lookup at `tick << 18`, multiplies by amplitude with signed fixed-point truncation, and moves X by that result. Vertical movement is `abs(dx) − 0xe14`. At a zero-X movement sample, amplitude decreases by its truncated quarter. The browser's floating sine/rounding was replaced.
- Impact tests the object's **current height** minus0x20000 against floor query(0,0), before movement. The old browser tested after movement. The source stops its warning loop and suppresses the blast when fewer than two players remain (or a team win is already established; browser teams are unsupported).
- Blast entry0x4160d0 assigns a deep floor sentinel−99 units, scalar speed0xa147, planar direction components equal to the same cosine result of heading(positionX, positionY), and vertical **direction** `0x3333 + (rand & 0x1fff)`. The equal X/Y component quirk is source behavior. The old browser treated the vertical direction value as velocity directly, omitted prior temporary impulses and used floating heading/cosine.
- Post-blast callback0x415fc0 invokes original integrator0x4155b0 without ordinary input/collision/normalization dispatch. Direction and speed remain fixed; the old temporary XYZ fields are reused each update. Gravity is accumulated in pending Z, but this callback does not promote it into temporary fields. Thus generic falling acceleration was incorrect here.
- That callback also uses forced rolling animation rate0x16666. The browser uses the recovered phase increment with its existing frame-base mapping; exact projection/tile/lighting presentation is not certified.

## Scene-ending lifecycle

The blast creates a separate radial lighting controller.0x436030 runs11 phase-table updates, then changes callback to0x436010 and sets a low-word object delay of90. Actual list walker0x439140 decrements that delay rather than calling the object. The next callback sets scene-stop flag0x4bdbd4 through0x42d880.

The fixture executes the real phase controller, list walker and final stop callback: **completion occurs on the103rd scheduled update**. The browser begins that controller on the update after blast creation. It retains blasted actors until the scene ends, rather than choosing a winner from arbitrary falling/removal times. This path reports a draw with no added win, consistent with no survivor-award calls in the blast path; original whole-scene scoring and scheduler timing still need runtime validation.

The old regression expected a gravity-induced finish within100 updates; it now verifies the recovered103-update controller. Player inputs and further pending hit impulses do not replace the forced nuke actor motion.

## Evidence and verification

`scripts/emulate_nuke_physics.py` executes real0x4160d0 and0x415fc0, including real fixed-point integrator0x4155b0 and transform movement. Only CRT random returns and presentation helpers (projection, sprite animation and depth ordering) are supplied/skipped. Stack cleanup for those presentation calls was checked against their calling conventions. No gameplay position, speed, direction, gravity or normalization routine is substituted.

**160 entries and480 actor updates** match the translation, including axes/near-zero headings, varied prior impulses and repeated motion. The sampled native callback confirms that queued gravity grows while its physical velocity stays fixed.

`scripts/emulate_nuke_lifecycle.py` checks **128 bomb flight samples**, using the real floor query and flat terrain callback while bypassing projection/shading helpers. It also runs103 actual list updates for the scene-ending controller, bypassing only lighting rasterization. Phase, delay and completion match exactly. This verifies controller scheduling, not the lighting pixels.

The updated suite has **168 passing tests**. The **216-scenario** matrix completes **23,012,439 checks**, reaches at most4372 ticks and includes44 nuke scenarios. Longer late rounds reflect the corrected scene timing; the matrix remains stability evidence rather than a complete original-game comparison.

Evidence is saved in `analysis/native_nuke_physics.json`, `analysis/native_nuke_lifecycle.json` and corresponding test fixtures.

```sh
work/venv/bin/python scripts/emulate_nuke_physics.py
work/venv/bin/python scripts/emulate_nuke_lifecycle.py
node --test tests/*.test.mjs
```

## Residual approximations

The renderer still uses its existing nuke outline/ring effect rather than native mesh deformation, radial lighting and camera flight. The captured-character cleanup at blast remains a browser adaptation; combined bubble, milk, shield and forced-actor object scheduling is not fully reconstructed. The frame base is inherited from the browser's prior animation state. Team gating, original round exit/scoring and exact placement of newly created objects relative to all callbacks remain to be compared with original runtime traces.

Perimeter and non-nuke fall callbacks, remaining projectile/arena contacts, live hazard-object extents and other entries in FIDELITY_RECOVERY_STATUS.md remain active work. This checkpoint is not completion of the persistent goal.
