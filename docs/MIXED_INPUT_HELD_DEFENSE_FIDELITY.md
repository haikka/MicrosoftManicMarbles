# Mixed charge aim and held-defense continuation

Checkpoint v0.39.0. Extended scripts/emulate_player_controls.py now executes64 sequences/2,041 complete original0x415e20 callbacks across all four trial characters. The experiment includes mixed offense/charge inputs, changing directional windup, long defense holds through counter exhaustion, release, grounded/airborne starts and the previous movement/jump/cooldown cases. Original action constructors execute; no child manager/AI/Windows startup is run. Projection/depth/drawing and auxiliary sprites are bypassed. Fresh source state and the original primary animation/physics/counter/flag writes execute. The fixture and script are preserved with the PE hash.

## Stored charge angle is distinct from attack aim

Charge windup0x4171b0 writes the release angle at actor+0x1b0. Release0x417270 reads that stored field; offense targeting does not overwrite it. The browser used a shared aim field. A concrete failing native sequence presses offense in a new direction while holding an unready charge, then releases charge exactly when its counter reaches zero. The original releases along its retained charge angle; the browser incorrectly used the offense direction. A dedicated chargeAngle now preserves the source field, including initialization to zero. Direction changes during a genuine windup still update it. Neutral keyboard auto-aim remains the existing documented adaptation.

The full trace now compares stored charge angle in addition to position, normalized direction/scalar, last velocity, pending force, four counters, collision diameter/contact membership, raw charging/windup/jump-start flags, defense activity, ordinary animation state and sound requests. This correction does not increase charge strength.

## Wiggly's continued held input after unfolding

Continuation0x4183c0 zeroes normalized XY and sets defense activity while the key is held and the counter is nonzero, except during the closing-flag interval. At the exact reset-minus-window counter it restores contact and starts unfolding. The primary exit callback later clears the closing/active bits and performs the existing exit hop. A subsequent still-held continuation can therefore zero XY/set the raw active bit again while the normal sprite callback remains installed. It does not restart flatten animation or clear contact membership.

The browser had equated the timer/pose with all continued defense behavior. It now preserves that distinction: continued held input limits planar momentum after unfolding, while ordinary input's temporary acceleration still applies. The raw flattenActive field is separate from the animation object and timer. Releases clear it. These long-hold cases exposed a different normal frame/velocity trajectory before the fix; they now match the source.

## Pete's braking continues beyond the visible active window

Activation0x417ee0 queues half the prior integrated XY velocity as opposing pending force, sets the counter and raw active bit. Held continuation0x417f70 keeps queuing that deceleration on even reset-minus-counter updates while its counter is nonzero, including below the visible active-window threshold. The raw active bit is retained between those even callbacks; on even callbacks it depends on the threshold and nonzero scalar speed. Release0x418040 clears activity and caps the jump counter. The original does not stop all deceleration merely because the nominal defense timer has ended.

The browser now applies those continuation and release rules and retains a separate brakesActive bit for native state, rather than deriving it from a presentation timer. The activation callback remains distinct from continuation, so starting brakes at zero speed does not accidentally clear its initial raw active bit. No braking coefficient or cooldown was strengthened beyond the original writes.

## Limits

These are complete actor callbacks in a controlled flat/empty-contact scene, not a whole-game recording. Child effects, contacts, arena geometry, spawning and forced motion have separate fixtures; their every possible combination is not established here. Raw acquisition/target handles, additional initially-unready/overlapping action combinations, native renderer/cadence and full-game RNG remain open. Easy/Hard AI and neutral-input aiming remain browser adaptations.
