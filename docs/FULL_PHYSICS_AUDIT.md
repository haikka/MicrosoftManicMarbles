# Full physics, collision and ability audit — build 0.8.0

> Historical checkpoint report. Its remaining-work statements describe that version, not the current build. See FIDELITY_RECOVERY_STATUS.md and FINAL_FIDELITY_AUDIT.md for the current assessment.


Audited the supplied trial executable against the browser simulation, including movement, charge, jump, all eight available abilities, ordinary/special contacts, projectile lifetime and ownership, capture, floor/platform contacts, arena hazards, elimination and late-round transitions. The audit found substantive errors. This release corrects the supported cases without a general strength boost.

This remains a behavioral reconstruction, not a complete native logic port. The original Windows game has not been run for comparative traces. Static evidence establishes individual constants and branches; browser regression tests establish that our implementation follows the tested interpretation. Neither establishes complete equivalence.

## Evidence and corrections

Addresses below are virtual addresses in `marbles.mmb` (image base 0x400000). Decompiled exports live in `analysis/ghidra/decompiled/`; numerical ambiguities were checked against x86 instructions and data tables. Earlier ABILITY_AUDIT, COLLISION_AUDIT and YARNISH_AUDIT reports describe historical versions.

| Area | Error found / resulting behavior | Original evidence |
|---|---|---|
| Counter-steering | An absolute-speed gate prevented opposing input above the steering threshold. The gate now tests input direction times axis velocity, allowing braking against fast motion. | 0x415a60; species acceleration and steering table |
| Jump | Release did not terminate ascent or shorten the reset counter. Release now applies the recovered counter remainder and upward-velocity cancellation. Holding Space produces a higher jump than tapping. | 0x4175b0; reset/window fields |
| Offense release | All characters waited the full reset even after releasing K. Release caps the remaining counter at reset minus window for Wiggly, Schreck and Bertha; Pete & Bessie retain their counter. Scream/milk stop on release. Wiggly's released attack has a 2-tick remainder rather than a full 42-tick wait. | 0x418570, 0x417170, 0x418d30, 0x418110 |
| Defense | Active duration incorrectly used reset minus window. Defenses now use the 40-tick active window and end on L release; release reset rules vary by species. | Species-specific callbacks and fields 18/19 |
| Enlargement | Schreck grew without activating Enlarge. Growth is now gated by activation, uses step 0x5a1/cap 0x16099, and shrinks toward diameter 0xe666 on exit, including during capture/falling. | Enlargement callbacks and character object size fields |
| Marble contact | Unequal sizes used an incorrect vertical gate; invented mass ratios affected impulses. Contacts now use summed radii. Ordinary approaching normal transfer remains, while enlarged Schreck uses the original doubled effective velocity. | 0x4227d0 |
| Shield vs marble | An invented mass of five moved the shield owner and produced the wrong rebound. A shield holds its owner against contact; the other marble receives reflected normal velocity minus half-speed along the outward normal. | 0x422d70 |
| Spit | Spit followed the floor rather than flying ballistically. It now starts at player height with vertical impulse 0x1999, half gravity, and diameter 0x7333. Impact force remains 23602; no amplification. | 0x432710, 0x4322d0, 0x4325a0, 0x43b740 |
| Projectile validity | Expired/outside shots could still hit on the last update; creator death was ignored. These shots now expire before collision checks. | Projectile update/owner validity callbacks |
| Shield vs projectile | Body radius was used instead of the larger shield radius, and reflection reassigned ownership. Reflection now uses diameter 0x1cccc, reverses direction/vertical velocity and retains original creator immunity. A reflected shot cannot hit its creator. | 0x433a40, 0x433860, 0x4325a0 |
| Bubble | Capture was an arbitrary 95 ticks regardless of flight age; an armed charge survived capture. Capture now uses 90 minus projectile age and clears the charge. Invalid/dead owners release safely. Bubble diameter is 0x9999. | 0x432eb0, 0x433060, 0x43b740 |
| Milk | Milk snapped to terrain, persisted after K release and used a generic circular hit volume. It retains launch height (player z +0x4ccc), requires held offense within its window, and tests the original square XY bounds and vertical interval. | 0x4353b0, 0x435780, 0x418110 |
| Aim / scream | Target acquisition was nearest-first with a wider approximate cone. Directional acquisition now takes the first eligible slot within the recovered direction sector, with a 22.5-degree half-angle; scream uses the original distance-force table. | 0x44c418, 0x416c90, 0x44c3e8 |
| Floors / elevators | Grounded marbles could hover above the floor; raised-platform side contact could enter the platform footprint. Floor settling and padded side separation/reflection now handle these cases. Elevators no longer automatically lower after an invented 100-tick hold; side contact after tick300 or Second Chance input lowers them, at cap 0x4000. | 0x40ccb0, 0x40d420 |
| Projectile/platform contact | Raised platforms were ignored by projectiles. Spit/bubbles expire on side contact; milk reflects at the side. | 0x40ccb0; species surface callback routing |
| Trap Door | Opening increments, threshold and closing rate were invented normalized values. Uses integer raw angle, max 0x380000, threshold 0x1c0000, auto-open 0x30000, closing 0x20000, hold >120, occupancy law/minimum 0x4ccc after grace180. Holding Second Chance J contributes 0x10000 per update. | 0x421240, 0x421930, 0x404420 |
| Nuke | Tick3900 immediately caused an invented radial blast and forced trap opening. Now creates a descending oscillating object with looping TICK; terrain contact triggers BOOM and forced falling with recovered impulses. | 0x436640, 0x436290, 0x4160d0 |
| Round resolution | A sole survivor already falling could receive an immediate win. It now resolves after that fall, allowing a draw. | Browser consistency correction; exact original end-state sequence remains unresolved |

The nuke's horizontal impulse deliberately uses the same cosine-derived component on both axes. The executable calls the cosine helper twice at 0x4160d0; replacing one with sine would silently “correct” an original quirk. Its vertical impulse is 0x3333 plus a masked random value. Exact CRT random-call ordering remains unrecovered.

Previously fixed pre/post-contact speed limiting and solid-wall correction are retained. Separated marbles cannot be pushed through a solid wall and launch on the following update solely because separation left them outside it. Contact/ability/bumper/nuke feedback and outgoing projectile-hit text are browser UI additions.

## Eight-ability coverage

| Character | Offense | Defense | Remaining major caveat |
|---|---|---|---|
| Wiggly Squiggly | Ballistic Yarnish spit, original speed 0x6147/force 23602, corrected size/owner/release | Held flatten, immobility and immunity in browser contact paths | Full original surface routing, attack animation scheduling and flatten geometry/art |
| Schreck | Held scream, original distance-force lookup, sector/slot selection | Activation-gated size growth/shrink and enlarged contact velocity | Vertical target eligibility, exact descending contact response and pending-impulse order |
| Big Bertha | Bubble capture using total-age budget and charge cancellation | Larger projectile-reflection shield and special marble reflection | Native homing/attachment, captured lift/steering and release animation |
| Pete & Bessie | Held milk flight, original speed 0x570a/force 15728, retained height and square contact | Held brakes with alternating counter-parity half-velocity impulses | Native milk homing, surface dispatch and exact scheduling |

The new CPU controller previously generated one-update defense/milk taps, cancelling its own active abilities under the corrected release rules. It now sustains them through their windows. This is a repair to the browser AI, not recovery of native AI decisions.

The prior Yarnish force measurement was valid for the old browser model, but its conclusion did not establish correctness of the whole ability. This audit found trajectory, radius and release-timing errors despite the correct force. Increasing strength or hit area before correcting those errors would have masked them. Play the corrected version before deciding whether to add an explicitly non-original balance option.

## Validation

- `node --test tests/*.test.mjs`: **61 passing tests**, including 27 new audit regression groups. The initial audit subset exposed 14 failures before fixes. Existing tests that encoded wrong milk/shield/growth assumptions were corrected rather than preserved as a false specification.
- `node scripts/audit_physics_matrix.mjs`: **216 deterministic scenarios** covering every arena and human character, three CPU difficulties, three seeds, CPU-only and scripted-input modes. Checks integer/finite positions and velocities, valid radii/counters, speed caps outside forced falling, door range, round completion and winner validity. Detailed output is `analysis/full_physics_matrix.json`, copied to `outputs/FULL_PHYSICS_MATRIX.json`.
- Audio tests cover independently looping TICK and cleanup, without disturbing survivor music.
- Standalone/source bundles are rebuilt from the editable modules. Browser smoke verification checks menu-to-game flow, controls/help and console errors; it cannot prove the original collision feel.

These are bounded regression and stability checks, not exhaustive state exploration or native equivalence tests. Draws after nuke are possible; no arbitrary winner or timeout winner has been inserted to make scenarios pass.

## What still needs original-runtime comparison or a fuller port

1. **Clock and update order:** 36 Hz remains provisional. Native fixed-point normalization, delayed impulses, object-list order and random-call sequence differ. Symmetric marble separation replaces the original ordered-object handling; special airborne/descending collision branches are incomplete.
2. **Capture and homing:** Bertha's captured lift target of 2.2 units and directional displacement of 0.065 units/update remain invented. Bubble random steering and milk homing are not ported. Projectile flight limits and contact suppression bookkeeping are simplified.
3. **Arena surfaces:** The full indexed surface grid and rotated Trap Door slope/collision callbacks are not translated. Cosine-derived opening geometry is an inference. Bumper rebound, glass removal delay, platform launch, tilt acceleration, falling gravity/death thresholds and some Second Chance bounds remain approximations.
4. **Late round:** The nuke object/impulses now follow recovered code, but terrain deformation, camera movement, rendering and exact forced-death/scoring sequencing remain incomplete. The browser waits for a falling last survivor as a consistency choice.
5. **AI and presentation:** CPU policy/difficulty remain a new seek/avoid controller. Animation/effect scheduling, effect drawings, camera/rasterizer and sound mixing remain reconstructed. A correct constant does not certify the enclosing algorithm.

The efficient next step is a controlled native run: record per-frame position/velocity, held/released input, object callbacks and contact impulses for isolated head-on/glancing/airborne collisions and each ability, then trap/platform/nuke sequences. Measure the scheduler first. Those traces can replace the remaining behavioral approximations with typed ports; adding general knockback now is not justified as a fidelity fix.

## Follow-up 0.8.1

COOLDOWN_AUDIT.md corrects a species-dispatch mistake in this audit: milk release had been attributed to 0x4187b0, but trial species 8 uses 0x418110. Its cooldown is now preserved. Wiggly’s two-tick release remainder is supported by both its actual callback table and release routine.

## Follow-up 0.8.2

PROJECTILE_FIDELITY.md documents recovered bubble/milk planar homing, per-update bubble speed samples, quantized angle/vector helpers, stored impact direction and Trap Door forced-fall gravity/deletion. The current suite has 72 tests. Capture dynamics and deferred-impulse integration remain unresolved; earlier homing/fall limitations in this historical audit are narrowed by that follow-up.

## Follow-up 0.8.3

CAPTURE_COLLISION_FIDELITY.md supersedes the earlier capture-freeze/charge-cancellation assumptions and newly translates capture steering/lift impulses, victim controls/contacts, descending collision forces, jump/floor gravity timing and Bertha's shield/offense-counter interaction. The current suite has 88 tests.
