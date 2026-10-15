# Attack construction and cached-next traversal

Checkpoint v0.36.0. This pass corrects always-immediate attack flight and a missing bubble-construction movement. It does not claim a complete original object-manager port.

## Evidence

- scripts/emulate_spawn_traversal.py:72 cases execute original allocation0x4392b0, insertion/reprioritization and manager0x439140. A small, explicitly synthetic x86 callback creates one object through those routines, then changes itself to a recording callback. The tests vary spawning player, existing200/1000 nodes and new priority. Only malloc is supplied. Six new objects are deferred in these cases; every object runs on the second traversal.
- scripts/emulate_live_attack_spawn.py:36 cases execute four real player0x415e20 callbacks, real offense entry/constructors and the real manager. Cases cover spit/milk/bubble in each of four slots with zero/one/two existing priority200 nodes. Flat terrain and an inert1000 scene node are supplied. Allocation uses fresh zeroed scratch memory; projection/depth/drawing and auxiliary-only sprite dispatch are bypassed. AI and Windows startup do not run. Three new shots are deferred. Browser integration matches age, position, normalized direction/scalar and pending force in every case.
- scripts/emulate_passive_effects.py:16 sequences/50 actual scream-wave0x433d00 and milk-attachment0x435360 callbacks establish their counters, deletion marks and particle-request decisions. Projection/depth and emitted milk-particle construction are bypassed; lifetime branches run unchanged.

Fixtures are in tests/fixtures/native-spawn-traversal.json, native-live-attack-spawn.json and native-passive-effects.json, with the original executable hash and scope.

## Recovered behavior

0x439140 caches an object's next pointer before dispatch. A child inserted before that saved successor is not visited through that edge. With the live player/effect priorities represented here, a child made by the last player waits when no existing priority200 node follows that player. Earlier player spawns normally become reachable through later player successors. Existing200 nodes provide a path through new200/default1000 children, including when a prior node is already deletion-marked. Newly created nodes cannot retroactively change the spawning callback's cached edge.

World now computes the relevant spawn context at each player entry. Attack flight and newly created Second Chance initialization honor the resulting first eligible update. Direct helper calls outside World.step retain their explicit test/update semantics; the36 integrated comparisons exercise World.step itself.

Bubble constructor0x433500 performs one complete XYZ move/normalization using its initial0x4a3d speed before setting contact membership and returning. This does not increment flight age. The browser previously started it at the actor's origin. That constructor movement and quantization now execute through the recovered motion helper, independently of whether its first manager flight is deferred.

Non-solid scream waves and attached milk objects remain priority200 list members even though they do not contribute ordinary marble forces. The browser now retains their recovered lifetimes as passive simulation objects, so their presence can affect later spawn traversal. A wave starts at scale0x51e and adds0xa3d until greater than0x8000; deletion occurs at its next manager turn. Milk's retained attachment increments age, requests visual particles while age<8 with a present target, then marks deletion. The browser preserves the node/counter; original particle drawing is still incomplete. These are source-derived list objects, not additional attacks or forces.

## Remaining limits

Arbitrary list mutation, all arena/default1000 node interleaving, every omitted decorative node, capture expiration cleanup and nuke/attachment combinations are not fully verified. The generic traversal experiment is not itself a gameplay trace; it is corroborated here by scoped actual player/constructor cases. The tests do not establish complete startup, RNG sequence, wall-clock cadence or rendered equivalence. Original squeeze/particle/raster behavior remains separately documented.
