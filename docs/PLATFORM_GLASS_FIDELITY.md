# Platform and glass fidelity — build 0.13.0

This pass replaces several remaining Four Corners and Bumpers approximations with typed translations of original callbacks. It covers platform tops/sides/state updates and north-facing glass impact/crack/break phase progression. Full native gameplay and rendering have not been run for comparison.

## Four Corners platforms

Constructor0x40d730 creates all five elevator objects with rising callback0x40d1a0. The browser previously left them down until occupancy after tick180. That invented trigger has been removed. Platforms now rise at construction and reach0x24000 in steps capped at0x4000.

The original state transitions are retained:

- Rising sets type0x5004. At full height it selects0x40d370; the next object update sets raised type0x5001.
- A raised platform can select lowering0x40d420 after a side contact beyond tick300. Lowering sets type0x5003 and decrements height by at most0x4000.
- On reaching zero it selects0x40d640; the next update sets lowered type0x5002 and disables the side-collision object flag.
- Standing on a lowered top selects rising immediately through0x40cb00. This top-cell callback remains installed while side collision is disabled. No timed occupancy gate is needed.

The browser runs represented elevator object updates after players/effects. Surface/contact selection changes the later callback phase in that same update; the new height is sampled by players on their next update. This allows standing marbles to ride a rising top according to the source callback sequence.

Top callback0x40cb00 now dispatches its recovered height, snaps grounded actors to it, queues airborne gravity without ordinary friction, and applies the raised-rim pending impulse with original X-before-Y precedence and signed thresholds. It also implements lowered-top re-raise selection.

Side callback0x40ccb0 selects faces from normalized direction and position. The old browser chose whichever face had least overlap after movement. The translated callback runs before player movement and reproduces the source's directional precedence, reflection and repositioning. The lowering gate is strictly `tick > 300`, and only raised type0x5001 selects it. Rising and lowering sides still collide but do not reselect lowering there. High enough airborne actors clear the side check.

The generic immediate floor snap/bounce used by the browser is removed for Four Corners, as it was for Trap Door in the previous pass. Native integration clamps against the earlier sampled floor and the next surface callback handles the new location. Keeping the browser correction would override the recovered side/top behavior.

Second Chance elevator controls still use the existing keyboard pair mapping and a browser toggle policy. Their complete native held-button/control-object rules have not been translated in this pass.

## Bumpers glass

Original0x43ac10 measures damage from the current full speed scalar rather than browser planar velocity magnitude. It checks player height relative to the sampled floor, the segment's extended overlap interval, and the recovered wall coordinate. Multiple neighboring panels may therefore receive contacts in the native list order.

The represented north-facing panels now run before player integration, in reverse creation order, before the bumper objects. Each contact repositions the marble at the wall radius boundary. Damage, speed-dependent deformation amplitude and cosmetic shard-count thresholds follow the source. Enlarged Schreck uses the recovered double-speed damage term and larger offset.

Below cumulative damage0x13334, glass reflects direction through0x422d70 and queues force factor0x3333 for a later player update. It no longer immediately scales/reverses raw velocity with a browser restitution factor. At or above the damage threshold, the native contact routine stops reflecting; the panel still has a collision callback until its animation disables that flag. Consequently an actor can begin crossing a breaking panel before its visual removal. The browser preserves this distinction rather than treating visible glass as an invariant solid wall.

Original crack/break phase0x43a970 advances by0x4000 per represented object update, capped at phase0,1 or2 according to damage. Breaking allows phase to progress to frame index4, at which point collision participation and the active animation are disabled. This replaces instant removal at the damage threshold. Crack drawing now follows the phase rather than displaying a new crack immediately when damage changes. Source event assignments provide GLASS for crack texture transitions and YIKES at disable.

The original indexed glass animation/deformation mesh, fragment objects and their extra random calls are not ported. Existing translucent panel/crack drawing is adapted. This pass records the native fragment-count decisions but does not add invented fragment physics. Full perimeter surface-cell/fall dispatch still differs; the contact routine match alone does not establish all edge/fall sequencing. Only the north-facing panels present in the supplied Bumpers arena are integrated here.

## Native evidence and validation scope

`scripts/emulate_platform_glass.py` executes the original PE in the existing Unicorn harness and records its SHA-256. It writes `analysis/native_platform_glass.json` and `tests/fixtures/native-platform-glass.json`.

The fixture groups are:

| Original code | Cases | Checked results |
|---|---:|---|
|0x40cb00, including real0x427c30 →0x40cab0 height dispatch|40|Top position, floor, pending impulses and re-raise callback selection|
|0x40ccb0|192|Directional side/corner contacts, high clearance and lowering gate|
|0x40d1a0 /0x40d420|10|Height, object type and delayed completion callbacks|
|0x43ac10|36|Height eligibility, damage, reflection, pending forces, deformation parameters and shard counts|
|0x43a970|16|Crack/break phase and collision-disable threshold|

Three presentation helpers—render reprioritization0x4239a0, projection0x41d210 and quad projection0x41a0a0—return through harness hooks. Cosmetic fragment constructor0x43b320 is also replaced by a recording return hook because it allocates/render-initializes unrelated shard objects. Its call count is verified. No original gameplay instructions or original distribution files are patched. Sound handles are null and source sound functions return normally.

The 294 cases match the translations. Hooked presentation/shard effects are outside the verification scope. This is stronger evidence for the sampled calculations and transitions than browser-only assertions, but it is not a complete game-equivalence claim.

135 tests pass, including native fixtures and integrated startup, ride/re-raise, delayed glass removal, weak/strong reflection and lowering-gate checks. The 216-scenario stress matrix completes with 31,349,257 integer/finite/state checks and 52 nuke scenarios. Historical tests relying on the old instantaneous post-movement contact or target-height control have been updated to the recovered callback semantics.

## Remaining priorities

1. Translate general AI navigation, attack policy, hazard prediction, difficulty and random-call ordering. Defensive selection is partially recovered; the rest remains hybrid.
2. Finish perimeter/fall surface grids, platform and bumper projectile contacts, glass deformation/fragment objects and their ordering.
3. Recover action animation transitions and collision eligibility during activation/exit.
4. Collect original Windows tick traces to measure cadence and compare combined movement, collisions, rendering and scoring.

The executable contains further code for these items. They remain investigation and integration work; they have not been established as unrecoverable.
