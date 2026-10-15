# Forced-state enlargement and orphan projectiles

Checkpoint v0.35.0. Original executable SHA256: e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46.

## Enlargement continues through forced movement

Both forced-fall0x4169b0 and nuke-player0x415fc0 call visual/size updater0x419830. Nuke entry0x4160d0 replaces motion and animation callbacks but does not clear enlargement's active flag. These paths do not run ordinary input/cooldown updates.

scripts/emulate_forced_enlarge.py executes48 states/144 complete forced callbacks, covering growth, reset-window equality, shrink, caps and inactive states. Original sizing and physics execute; projection/depth/sprite presentation are bypassed, and rand returns0. The browser now runs its recovered enlargement update in both forced paths, after motion, with the frozen defense counter. Previously its early returns left the diameter frozen. Fixture comparisons verify diameter, active state and counter at every sampled callback. A still-active high counter can therefore keep growing to the cap while falling; a low frozen counter can finish shrinking. No added acceleration or force is involved.

## Owner removal cannot provide stale offense force

The360 native projectile-hit cases now include absent creators for spit and bubble. Spit0x4325a0 still records a target and marks removal, but only writes force when creator lookup succeeds. Bubble0x4333f0 can record a target but initializes no capture and does not clear contact membership without a creator. The browser previously used its cached force/creator slot regardless of owner availability. It now matches the sampled absent-owner results, including contact/deletion flags and unchanged pending force.

Milk0x435780 dereferences the resolved creator in its hit branch without the equivalent null check. This pass does not claim safe native behavior there or deliberately reproduce an invalid access in the browser. Browser milk contacts with a missing owner are explicitly ignored and the existing effect cleanup removes the orphan. This is a safety adaptation, not recovered milk behavior. Full original owner-destructor/slot-reuse scheduling remains unverified. The tests distinguish a callback recording a target from a visible hit/capture.

## Limits

These changes do not resolve all cached-next insertion/removal details, omitted visual nodes, attachment-particle rendering, measured runtime cadence or rare match rules. Full native Windows startup remains unavailable in the current environment, as documented in RUNTIME_FEASIBILITY.md.
