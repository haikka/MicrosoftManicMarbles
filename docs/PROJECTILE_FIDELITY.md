# Projectile and fall fidelity — build 0.8.2

Continued executable-guided recovery after the physics/cooldown audits. This checkpoint adds the original planar tracking rules for Bertha's bubble and Pete & Bessie's milk, lookup-based aiming/direction vectors, projectile impact-heading semantics, and Trap Door's separate forced-fall callback. It does not claim the remaining capture/AI/surface behavior is a complete port.

## Verified dispatch and source evidence

`scripts/audit_projectile_sources.py` reads the actual species callback table from the PE and records instruction windows and embedded math constants in `analysis/projectile_source_evidence.json`. It requires the existing optional pefile/Capstone environment. Virtual addresses refer to image base 0x400000.

| Trial species | Offense start | Projectile creation | Flight update |
|---|---|---|---|
| Wiggly (0) | 0x4184e0 | 0x432710 | 0x4322d0 |
| Schreck (2) | 0x4170d0 | No projectile: held scream | 0x417110 |
| Bertha (5) | 0x418c50 | 0x433500 | 0x4330c0 |
| Pete & Bessie (8) | 0x418080 | 0x4359c0 | 0x4353b0 |

This dispatch check matters: similarly shaped routines for locked characters also exist. Their behavior cannot automatically be assigned to the trial roster.

## Changes implemented

### Bubble flight

0x418c50 sets the acquisition flag (0x20000) when 0x416c90 finds an opponent in the requested direction sector. The player's low two flag bits hold that slot. 0x4330c0 re-aims toward the owner's selected slot every eighth global update, provided the acquisition flag is set.

The new heading is accepted only when its **raw** difference from the previous stored heading is at most 0x2a0000 (59.0625 degrees). This is rejection, not a capped turn rate. The comparison does not compute the shortest wrapped-angle difference; the browser retains that quirk. Invalid/dead targets are not silently replaced by another opponent.

Bubble speed is replaced each update with `0x2852 + (frameRandom & 0x1fff)`, a range of 10322–18513 fixed-point units/update. The constructor's 0x4a3d is therefore not its sustained flight speed. Original 0x41dc90 samples one CRT random value into 0x4e146c per global update; the browser now samples one value per simulation update and shares it across bubbles. The reconstructed AI's random calls still prevent original random-sequence equivalence.

Flight exists while age <61; capture uses the same age budget established in earlier analysis. After its contact pass, a flying bubble follows the terrain height from 0x427c30. It no longer retains an arbitrary elevated flight height.

### Milk tracking

0x4359c0 stores an acquired target slot, or -1 when none is selected. 0x4353b0 updates its planar heading **after movement/contact on odd global updates**, using the same raw 0x2a0000 rejection threshold. Milk still requires held K and retains its full cooldown on release. Neutral auto-aim in the browser remains a keyboard adaptation and does not confer a homing lock; directional acquisition is required.

The formerly unresolved milk tracking/vertical branch has now been recovered and integrated. See MILK_CONTACT_FIDELITY.md for native fixtures, raw-mesh tracking coordinates and target vertical force. Full attachment rendering and combined object scheduling remain incomplete.

### Reflection and impact heading

Shield callback 0x433860 reverses the normalized flight vector and assigns the target handle to the creator. It does not change the stored heading at +0x170. Spit and milk impact callbacks (0x4325a0 / 0x435780) obtain force direction from that **stored heading**, rather than from current flight velocity. The browser now preserves that distinction, even when a reflected shot travels in the opposite direction. Milk's homing target becomes its creator after shield reflection; creator immunity remains in place.

These quirks are retained as recovered behavior rather than replaced by a more intuitive reflection model. Shared/deferred impulse ordering and complete shield-contact bookkeeping are still reconstructed.

### Angle math

New `outputs/browser/fixed-math.mjs` implements the structure of:

- 0x40aef0: axis thresholds of 0x100, shift/reduce vector magnitudes to a 64×64 arctangent table, then quadrant reconstruction.
- 0x40b000 / 0x40b020: 1024-entry sine/cosine lookup, no interpolation.
- 0x43b610: sine table generated with scale 65536 and embedded step 0.006135923151367188.
- 0x41d5c0: arctangent table generated with embedded angular scale 2670176.857796755.

The original literals and assembly multiply/index instructions were verified directly. Projectile acquisition headings and direction vectors now use these helpers. The rest of the simulation still uses some JavaScript normalization/trigonometry. JavaScript-generated tables replace x87 initialization; near-boundary differences from extended precision are possible. This is a structural translation, not an instruction-exact floating-point emulator.

### Trap Door fall

0x427dd0 changes the player callback to 0x4169b0 once it enters the fall state. That routine sets a deep floor sentinel, applies **twice gravity**, and removes the object below **-0xa0000 (-10 units)**. The browser now distinguishes trap falls from perimeter/nuke falls and applies these rules to trap falls. Its previous universal one-gravity/-7 rule was incorrect here.

Entry into the browser's fall state still uses reconstructed gap geometry and a provisional threshold; it is not a full translation of the rotated surface grid. Nuke and perimeter callbacks retain their existing separate approximations.

## Validation and limits

72 automated tests pass. New regression tests exercise quadrant/axis/table behavior, directional locks, update parity, speed samples, rejected turns, dead-target handling, retained-height versus floor-following projectiles, flight expiry, stored impact direction and trap/nuke fall separation. The 216-scenario stress script also checks each active projectile's integer/finite state.

The source and standalone bundles include the new math module. Regression tests and stress runs validate the implementation; no original-runtime comparison has been performed.

## Capture follow-up still required

0x432eb0 supplies directional pending impulses of ±0x28f (655), lift impulse 0xa3d while the victim is less than 2 units above its floor, and vertical-direction damping above that height. It marks sprite flag 0x80 through 0x433060 and retains the victim object rather than substituting an entirely new player-update callback. Our current direct displacement of 0.065 units/update and target height 2.2 remain approximations.

Those new findings are recorded for the next integration-order work. Replacing the capture block requires tracing how pending impulses, the still-running victim controls, direction normalization, object iteration and multiple bubble attachments combine. Simply inserting the recovered numbers into the existing teleport-style block would not reproduce the original mechanism. Current capture movement, victim-control suppression and contact exclusions are not newly certified by this checkpoint.

## Follow-up 0.8.3

The capture mechanism described as pending work above has now been partially translated. CAPTURE_COLLISION_FIDELITY.md records queued steering/lift, retained victim controls and contacts, release momentum, stacked attachments and remaining integration limits. Projectile/scream impact force now writes pending fields rather than immediately changing velocity.
