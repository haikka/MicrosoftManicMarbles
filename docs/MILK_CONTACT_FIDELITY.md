# Milk flight and projectile contact recovery

Checkpoint v0.21.0. Evidence: original `marbles.mmb` SHA256 e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46. This is isolated original x86 execution, not a Windows whole-game trace.

## Confirmed and integrated

- Milk flight0x4353b0 combines fixed-point normalized direction×scalar speed with pending XYZ, moves, normalizes velocity through0x40b580, and clears pending. The old browser kept ideal planar speed, losing this quantization. Pending Z is now retained as direction Z after normalization.
- On odd global updates, target tracking happens after motion/contact. Assembly0x4353cc loads the transform,0x4353cf establishes EDI as its position;0x4353d2 saves the raw mesh pointer.0x4355e2 restores that pointer. The origin passed to0x40b710 is position plus the first **raw** mesh vertex, not a rotated sprite coordinate or simply its center.0x4359c0 constructs that mesh from0x44e2b8, whose first XY is(-29491,+29491). Turns above raw0x2a0000 remain rejected. This resolves the prior decompiler `unaff_EDI` uncertainty without guessing.
- The same odd-update branch compares the acquired target's Z to projectile Z. It adds trunc(gravity/4)=-606 to the **target's pending Z** when below the projectile, subtracts it when above, and leaves equal height alone. It is not milk homing vertically toward the opponent. The force is small and does not require a hit. This native quirk is preserved.
- Release marks the milk object for deletion but still runs that callback's motion/tracking. The browser now permits its final update.
- Actual impact callbacks0x4325a0(spit) and0x435780(milk) **replace** target pending XY with stored-heading×creator offense force; they do not accumulate it. Pending Z survives. No hit-force increase or hitbox expansion was introduced.
- Native projectile boundary checks call the arena-selected predicate with object+0x28 (the full stored diameter), then remove when any low byte bit is set. This occurs after contact. The browser now uses0x439520/0x40c700/0x427ab0, including Corners open edges and Bumpers exit bits, instead of a universal center-outside8 test. Floor contact still deletes spit; bubbles still follow the floor.
- Spit/milk direct contact callbacks do not exclude live actors because their update callback has changed to falling. The browser exclusion was removed. Removal and full list order remain separate concerns.

## Validation

`scripts/emulate_milk_flight.py` executes240 complete0x4353b0 callbacks with actual movement, normalization, player lookup, boundary predicates and tracking/force writes. Only projection, sprite/depth-sort presentation are bypassed; the collision list is empty. Fixtures cover all three arena predicates, odd/even updates, tracked/untracked targets, above/equal/below target height, nonzero pending XYZ and release flags. Compare every resulting position, speed, direction, pending, heading, removal bit and target pending force.

`scripts/emulate_projectile_hits.py` executes240 actual0x4325a0/0x435780 impacts with no hooks. Live browser contact tests match hit/miss and pending XYZ, including preexisting force and fallen actors. The source/portable regression suite has178 tests.

## Limits and next investigations

These fixtures do not prove full object-list ordering, platform/shield combined contacts or whole-frame execution. The native milk hit becomes an attached object0x435360 for seven updates and emits particles0x434ff0. Browser hit graphics remain a generic effect. Original collision-list membership can expose callbacks in more than one order; the browser still runs player and effect passes separately. Pending overwrite is proven but the exact surrounding order may change which force survives.

Spit/bubble motion, release animation eligibility, initial action acquisition, remaining arena callbacks, live AI hazard construction, difficulty mapping and the wall-clock cadence require further work. Original audio remains unchanged in this checkpoint. This checkpoint is not completion of the persistent recovery goal.

The omitted particle presentation described above is superseded in v0.71.0. Native droplets, sprite sampling and cached-next birth scheduling are integrated; see MILK_PARTICLE_FIDELITY.md for the exact verified scope.
