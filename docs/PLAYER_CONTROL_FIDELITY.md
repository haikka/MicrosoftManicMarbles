# Combined native player-control verification — v0.28.0

This pass executes **complete original0x415e20 player callbacks**, rather than only independently sampled math/ability helpers. Projection/depth presentation is bypassed and flat-floor/empty-contact state is supplied; the original control, primary animation, surface, integration, normalization and enlargement branches execute.

## Fixes from combined traces

1. **Charge release uses the last held aim.** The browser called aimAt while J had just been released, so a new movement direction on that update could redirect the charge. Native release uses its retained held aim, then includes the release update's ordinary directional acceleration. The browser now reacquires aim only while J is held. No charge speed or impulse was increased.
2. **Flatten animation belongs inside the player callback.**0x415e20 calls0x415a60 input,0x42ab30 primary animation,0x427b40 surface,0x421d10 contacts and0x4155b0 integration, in that order. Actual entry traces verify this. The earlier v0.27 placement before global input was incorrect.0x423b90 dispatches drawing, not this animation.
3. Consequently flatten clears collision membership on its activation update; release advances unfolding immediately; a fully folded phase53 needs nine closing updates **including the release update**. Tapping L can unfold into the exit hop on the release update. Forced-fall callbacks do not call0x42ab30 and no longer advance this animation. The generated mesh/body distinction and original images remain intact.
4. The auxiliary hidden bit is retained through unfolding. The browser shadow is suppressed during this animation rather than remaining under the flattened sprite. The original renderer and lighting are still only partly reconstructed.

## Native evidence

`scripts/emulate_flatten_player.py` runs five held/released/expired Wiggly sequences:171 callbacks. Only projected geometry/depth helpers are skipped; actual input/defense callbacks, primary animation dispatch, flat surface, empty collision walk, integrator and native normalization run. It records entry order and resulting physics/flags/phase/counters.

`scripts/emulate_player_controls.py` runs24 sequences/576 callbacks across Wiggly, Schreck, Bertha and Pete/Bessie. Cases begin grounded or two units airborne; exercise directional combinations, a held/released charge, held/released jump and each defense. A bounded allocator supplies shield/indicator objects. Secondary sprite dispatch is skipped, but the primary0x42ab30 executes. Sound handles are null through the original sound helper; no Windows input or complete original startup runs.

Live browser comparisons match all sampled positions, stored velocities, normalized direction/scalar speed, pending XYZ, four action counters, collision diameter, defense-active and solid/contact state. Wiggly flat-phase/order and all171 trajectories also match. Ordinary rolling animation phase, projected coordinates, secondary object callbacks and UI/audio output are not included in that equivalence claim.

200 regression tests pass. All216 browser stability scenarios finish with17,719,947 checks, maximum4373 updates,21 nuke cases. Source and portable tests plus standalone syntax checks supplement the native fixtures.

## Remaining limits

This is a memory-only original-code test with constructed actor state and presentation stubs. It does not prove whole-game engine equivalence. Neutral keyboard aim remains an intentional browser adaptation. Real collisions, arena hazards, projectile/capture overlaps and list mutation require combined traces beyond these empty-contact samples. Nuke/non-solid combinations, rolling animation timing, camera projection, secondary effects, complete audio mixing, score transitions and native wall-clock timing remain on the persistent recovery ledger. A Git checkpoint does not finish the goal.
