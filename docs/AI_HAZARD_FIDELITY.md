# AI hazard context — build 0.15.0

The browser now samples recovered arena boundary hazards before CPU decisions and uses the original hazard correction in ordinary steering. This extends build0.14.0's steering translation; it does not complete the root AI state machine.

## What players may notice

An opponent chasing toward a nearby boundary can now counter-steer as its distance to that boundary decreases. Previously the controller supplied a permanent “no nearby hazard” value and relied entirely on the browser's coarse edge-avoidance switch. The ordinary steering flag is now0x12, matching original waypoint, pursuit and approach helpers, rather than flag2 with hazard correction disabled.

The charge/offense held-input helpers still use original flag1. Human keyboard controls, collision impulses, character force values and cooldown constants are unchanged by this pass. CPU decisions can nevertheless change collision frequency and match outcomes.

## Confirmed recovery

- **0x40f480:** copies the old distance to actor+0x52c; resets current distance+0x538 to0x1f0000; searches arena boundaries and up to ten hazard objects; stores the nearest hazard point at+0x530/+0x534. Actors strictly outside the ±8-unit square receive distance0 and their own position as the hazard point. Points exactly on the square edge use the ordinary branches.
- **Arena table0x44b044 + arena*8:** Bumpers uses6 (axis boundary distances), Four Corners uses8 (nearest signed corner), Trap Door uses0 (no static perimeter candidate in this helper). These are AI search flags, not declarations that a physical wall or floor exists there.
- Boundary flag0x10 searches the point `(0, ±8)`. It is translated and tested, although unused by the three supported arena table entries.
- The approximate planar metric is `abs(dx) + abs(dy) − (min(abs(dx),abs(dy)) >> 1)`. This is distinct from the square-root distance used to rank opponent targets.
- **0x40f9d0:** clamps each axis to an object's origin through origin+extent. Object search recognizes0x5001/2/3/4 and0x8001. Other types, including0x1002, are ignored by this search despite0x1002 being collected during AI initialization.
- Types0x5001/4 perform an additional doubled-distance candidate before the ordinary candidate. The translation preserves both calls, strict-less-than tie behavior, scan order and the distance<0x8000 early return. A point inside a rectangle clamps to itself, giving distance0; no invented outward vector is added.
- **0x40efa0:** samples distance/hazard context for all live player slots once per tick before dispatching the root controller. The browser now follows that ordering for its boundary context, including the human actor's data.
- **0x410420:** previously translated decreasing-distance correction is now active in the browser's ordinary chase/avoid steering. Its skill field remains4, consistent with original AI initialization0x40edf0; the browser's difficulty policy is still separate.

## Integration limits and remaining work

The standalone helper supports native object search, but runtime currently supplies an empty object list. Do not mistake tested rectangle arithmetic for recovered live object extents. The native constructors/rendering/collision setup still need tracing to establish the transform origin, fields+0x28/+0x2c, initialization timing and list order for platforms and the Trap Door object. Adding visually inferred rectangles would conceal this gap. In particular, this pass does not claim the CPU now understands the open trap through native object context.

The existing browser edge6.4 and Trap Door avoid goals remain as fallback behavior. Their activation thresholds and geometry are approximations. The combined controller is consequently a hybrid: native boundary context and steering with browser goal selection, action-choice probabilities and retarget timing. Native waypoint traversal, pursuit staging, full0x40fa50 transitions, all RNG scheduling and difficulty mapping remain next priorities.

The original startup initialization of hazard history has not been traced through every allocation path. Browser history starts with distance0 and point(0,0), then preserves actual sampled values. Actor creation, deletion and post-effect scheduling still require original runtime traces to validate whole-frame equivalence.

## Verification

`scripts/emulate_ai_hazards.py` maps the unchanged original PE into the existing memory-only Unicorn harness. It executes0x40f480, its real rectangle helper and then0x410420. No API or gameplay hooks are used. The game executable itself is not launched as a Windows program.

All **400 search results** match the translated helper. Inputs cover exterior and exact-edge positions, boundary flags, mixed object types, multiple rectangles, prior distances/points and scan-order behavior. **394 combined search/steering results** also match exactly.

The other six synthetic combined contexts trigger original x86 signed-division exceptions at0x4105fe,0x410749 or0x4107d1. They combine independently sampled history/current positions and can create very large correction/sector-division values; they do not establish that normal gameplay crashes. Their fault addresses are retained in the evidence, rather than reported as successful steering matches. The harness is recreated after each exception so later samples run in a clean CPU. JavaScript retains its existing finite arithmetic behavior for these cases; reproducing a CPU fault in the browser would not improve playability.

The updated suite has **152 passing tests**, including all-actor sample ordering, history retention and a CPU chase case whose steering reverses while approaching a Bumpers boundary. The **216-scenario** stability matrix completes **21,686,145 checks**, reaches at most4299 ticks, and includes38 late-round nuke scenarios. Match outcomes change with CPU steering; the matrix is not a comparison against original Windows runtime.

Evidence is saved in `analysis/native_ai_hazards.json` and `tests/fixtures/native-ai-hazards.json`. To regenerate:

```sh
work/venv/bin/python scripts/emulate_ai_hazards.py
node --test tests/*.test.mjs
```

## Next experiments

1. Trace object creation and live fields to bind platform/Trap Door hazard extents without guessing; compare ordered lists and every sampled actor context.
2. Translate native waypoint, pursuit and approach states, then connect the recovered root transitions around action helpers.
3. Validate full frame scheduling, RNG calls, animation eligibility and hazard/physics interactions with original Windows tick traces.
