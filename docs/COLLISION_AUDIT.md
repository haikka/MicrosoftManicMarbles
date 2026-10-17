# Collision and launch audit — build 0.7.4

> Historical checkpoint report. Its remaining-work statements describe that version, not the current build. See FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for the current assessment.


> Historical audit of the pre-0.8 browser model. The current mechanics and corrections are documented in [FULL_PHYSICS_AUDIT.md](FULL_PHYSICS_AUDIT.md). Measurements below describe the earlier implementation.

## Reproduced browser defects

Compared against the retained Git tag v0.7.3 using `node scripts/audit_collisions.mjs`. Results are saved in `analysis/collision_audit.json` and `outputs/COLLISION_AUDIT.json`.

| Controlled case | Before | After |
|---|---:|---:|
| One-tick movement after injecting a three-times-cap incoming impulse | 1.34790 world units | 0.45000 units |
| Velocity after correcting a right-wall penetration while already moving inward | +8,000 (outward) | -10,000 (inward preserved) |
| Remaining right-wall penetration after a marble contact | 0.23512 units | 0 |

These are deterministic browser fixtures, not measurements from the original game.

Corrections:

- Apply the existing planar speed limit before integrating movement and after the contact/projectile phase. Previously collision/attack velocity changes could exceed the limit until after the following movement.
- Recheck solid boundaries after contact separation. Previously the collision solver could separate a marble through a protected wall after that tick's wall checks had finished.
- Reflect only velocity pointing out through a solid boundary. Correct an already inward-moving penetration without reversing it outward again.
- During the post-contact boundary check, avoid extra glass damage; normal outward wall impacts still accumulate glass damage. Open arena edges, broken glass and late-round reconstructed nuke boundaries remain open as before.

The planar limit is 0x7333, an originally recovered speed constant. Its exact original application to speed versus pending impulses differs from this browser implementation. The new phase/order is a browser consistency fix, not a claim to have ported the original integrator exactly.

## Why a bump can look weak

The current normal solver resolves overlap and exchanges closing velocity along the contact normal. A direct equal-size hit into a stationary target transfers that normal momentum; tangential motion is retained. In a controlled glancing case (attacker velocity 10,000/-8,000 into a diagonal normal), target speed is below 1,500 even though attacker speed is much larger. Co-moving or separating overlaps do not add a fresh kick.

Flattened Wiggly skips normal marble contact; large vertical separation skips it too. Enlarged Schreck and shielded Bertha use stronger resistance in the adapted model. A low-speed or glancing contact is therefore not expected to behave like a direct charge.

The audit does not prove that every perceived weak hit was correct: projected sprites can appear to overlap without their planar/vertical collision volumes intersecting, and special original callbacks are only partly implemented. No general collision-force multiplier was added.

## Other launch sources

- Bumpers deliberately send a marble away; browser speed .36 units/tick is an approximation.
- Spit, milk and scream can change velocity during a crowded contact. Added impact provenance identifies the latest processed source, not a complete causal history.
- Second Chance can move a bumper or tilt/open the arena.
- The browser nuke at tick3900 applies an outward/vertical impulse and opens boundaries. At36Hz this is about108 active seconds; pausing and alternate clock settings change wall-clock timing. The original scheduled creation is confirmed, but these implemented consequences remain reconstructed and may account for apparently unprovoked late-round launches.

The HUD now briefly reports the last collision/bumper/ability/nuke source; normal closing contacts have a small flash. These diagnostics are new browser feedback and do not change impulse strength.

## Original-code comparison

- `0x421d70`/`0x422150`: planar distance plus broad X/Y/Z overlap based on half summed sizes.
- `0x421e40`: separation with clearance0x83; repositions one object relative to the other, handles flags and descending contact, then dispatches normal response.
- `0x4227d0`: direction/speed reconstruction, relative-normal projection, enlarged-species branches and shield reflection branches. The browser uses a symmetric elastic response with approximate mass multipliers2/5, which is not this complete routine.
- `0x4155b0`/`0x415e20`: normalized speed/direction, pending impulses, floor-relative integration and later speed clamping. The browser uses direct velocity accumulation with a different ordering.
- `0x439d30`/`0x439b50`: bumper contact, separation/reflection, height-dependent effects and sound selection. The browser's radial kick is still a simplified model.

Remaining gaps include descending impacts, exact shield/flatten/enlarge exceptions, original ordered separation, contact scheduling, floor/camera geometry and pending-impulse combination. Runtime recordings/traces are still needed to judge original feel. These fixes improve demonstrable browser defects; they do not establish full physical fidelity.

## Validation

All **33 tests pass**. Nine new collision groups cover speed-bound movement, inward wall correction, wall-adjacent collision separation, head-on momentum/tangent behavior, co-moving/separating contacts, multi-marble bounded stepping, open Bumpers edges/protected walls, glancing contacts, and flatten/airborne exceptions. Existing ability, glass, hazard, reproducibility and all12 arena/character completion checks still pass.
