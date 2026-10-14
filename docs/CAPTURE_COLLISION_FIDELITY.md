# Capture, collisions and control audit — build 0.8.3

This pass replaces several earlier browser assumptions with executable-guided rules. In particular, the earlier claim that capture cancels the victim's charge or disables its controller was not supported by the attachment routines. Those behaviors have been removed. This is still a partial semantic translation, not a native-equivalence claim.

## Scheduling and pending impulses

The original object creator at 0x414a00 assigns players priority 0x100. Bubble creation at 0x433500 assigns priority 0x200. Insertion/reprioritization at 0x4235f0 / 0x423690 keeps ascending priority; 0x439140 walks that list and executes update callbacks. Thus players update before bubble effects.

At the beginning of player update 0x415e20, fields +0x190/+0x194/+0x198 are copied into temporary impulse fields +0x178/+0x17c/+0x180, then cleared. The motion routine 0x4155b0 combines these with the current normalized velocity. Offense forces written after a victim's update are consumed at its next update. A scream from an earlier-updated player may reach a later player's update within the same global frame.

The browser now represents those pending XYZ fields separately. Spit/milk/scream **replace** the pending planar fields, matching the assignment instructions, rather than accumulating arbitrary force from multiple hits in the same phase. Capture steering/lift **adds** to pending fields, matching 0x432eb0. Prior-velocity friction runs before the pending planar impulse is combined.

This fixes timing and excessive same-phase stacking. Ground collision responses still directly change normalized/current velocity as before; this is not a blanket one-tick delay for all contacts.

## Bubble attachment and movement

| Native source | Recovered behavior | Browser change |
|---|---|---|
| 0x4333f0 | Records the victim handle and switches the bubble callback to 0x433060 | Creates a capture attachment with owner/victim and retained flight age |
| 0x433060 | Sets victim sprite flag 0x80; changes bubble callback to 0x432eb0 | Keeps an attachment transition before steering begins |
| 0x432eb0 | Uses owner's direction flags to add ±0x28f (655) to victim pending X/Y | Replaces direct 0.065-unit position displacement with queued momentum |
| 0x432eb0 | Adds vertical impulse 0xa3d (2621) below victim floor+0x20000 | Replaces invented 2.2-unit target height and fixed ascent steps |
| 0x432eb0 | Above that height, subtracts three quarters of normalized vertical direction | Quarters represented vertical velocity instead of teleporting to a height |
| 0x432eb0 / 0x4334a0 | Ends on invalid owner/victim or age >90; clears sprite capture flag | Releases attachment without zeroing existing velocity |

Neither the attachment callback nor the regular player update substitutes a frozen victim controller. The capture flag is in the sprite record (+0xc0); regular movement/action dispatch and body-collision dispatch do not test it. Accordingly, victims now retain movement, charge, jump, attack and defense, with Bertha's steering/lift layered on top. Capture no longer clears an already-armed charge.

Body and projectile contacts remain possible while attached; altitude and normal ability defenses govern eligibility. This removes the browser's invented capture immunity. Multiple capture objects can remain attached to one victim and contribute impulses. The browser HUD displays the latest owner; native sprite-bit cleanup when multiple attachments expire is not fully reproduced.

The browser counts the attachment transition separately from flight age, queues carry impulses after players, and consumes them on the next player update. Capture forces expire after their remaining age budget. Deleting the owner releases the victim while preserving momentum. Nuke forced-fall removes attachments and pending carry impulses.

### Remaining capture limitations

Original damping operates on a three-dimensional normalized direction component and speed scalar. The browser's vector representation applies the equivalent quarter operation to vertical velocity; the rest of native normalization/friction is not yet ported. The browser batches projectile and attachment effects rather than reproducing the exact mixed-object linked-list order. Cases where a newer projectile overwrites an older bubble's pending steering within one update can therefore differ.

For an open Trap Door gap, the browser uses -3 units as the carry-floor proxy, supported by the void-floor helper 0x427dc0; exact rotated-cell selection remains an inference. Outside/falling surfaces and capture graphics remain partial. These limits should be resolved with a typed surface-grid/normalization port and native traces.

## Descending marble contacts

0x421e40 sends contact to 0x422490 when either actor has a negative vertical direction and is above its floor. This branch happens before ordinary planar separation and exchange.

The higher actor receives pending impulses along the lower-to-higher contact heading. With planar contact distance `d`, the magnitudes are:

- planar: `(d + 1) >> 3`
- vertical: `(0xffff - d) >> 3`

The lower actor receives the negatives. No normal ground-momentum exchange or immediate positional separation occurs in this branch. The new browser branch reproduces these pending quantities and uses the recovered heading/trig helpers.

A regression example with `d = 0x8000` produces planar4096 and vertical4095. Rising contacts continue through the ordinary path. Native direction normalization, distance approximation and repeated/order-dependent contacts remain incomplete; our distance gate still uses JavaScript hypot.

## Jump and floor timing

0x417510 adds the jump impulse before floor integration. 0x427d40 applies gravity only when the **pre-movement** height is above the floor, not merely because jump was activated. The browser previously applied gravity immediately on a floor jump, reducing its first impulse from19005 to16581 for Wiggly.

A floor jump now begins with19005, with gravity starting on the following airborne update. The +0x3333 jump-eligibility tolerance remains, but it no longer suppresses gravity above the floor. Low airborne marbles are no longer snapped to the floor solely because they are inside that eligibility tolerance. Floor penetration still resolves to the floor.

## Shield and controls

Bertha's actual release routine 0x418be0, and held-expiry branch 0x418b40, cap her **offense** counter at reset minus window (170−130=40). This interaction was missing. It now applies when her shield ends; it does not shorten every character's offense counter.

The browser pause/reset helper previously cancelled every actor's armed charge, including CPUs. It now clears only the human's charge input/state. Cancelling the human's charge on pause remains a browser safety/usability adaptation to avoid an unintended release launch; preserving CPU state fixes the unintended side effect.

Clicking Sound on/off during play now returns focus to the canvas. Previously the header button retained focus, and the gameplay key handler intentionally ignored focused buttons; movement/attacks could appear to stop until the canvas was clicked. This focus repair is a browser control adaptation, not an original mechanic.

## Verification

88 tests pass. Sixteen new regression groups cover pending replacement/consumption, capture staging and forces, victim controls/contacts, simultaneous attachments, age/death release, descending versus rising contact, exact-floor gravity, first-jump impulse, shield/offense counter interaction and CPU charges through human input reset. Older immediate-force/frozen-capture expectations were updated to test the recovered semantics.

The 216-scenario deterministic stress script now also checks pending XYZ fields and live attachment owner/victim/age validity. Reports are in FULL_PHYSICS_MATRIX.json. Binary instruction windows and executable digest are recorded by scripts/audit_projectile_sources.py in analysis/projectile_source_evidence.json.

Tests demonstrate internal behavior and bounded stability, not equivalence to the Windows game. Native timing remains unmeasured; AI, full three-dimensional normalization, mixed-object ordering, ground separation, special surface callbacks and effect rendering remain the main fidelity gaps.

## Follow-up 0.9.0

MOTION_CORE_FIDELITY.md supersedes the direct-vector friction/damping and immediate airborne-gravity interpretation in this report. The original 3D normalization helper has been translated and checked against isolated x86 executions. Capture now modifies normalized vertical direction with its speed scalar retained. Projectile/capture callbacks run in shared creation order. Braking and gravity enter next-update pending fields; native body collision iteration and surface coverage remain incomplete.
