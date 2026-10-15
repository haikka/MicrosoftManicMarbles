# Player/projectile contact and effect order

Checkpoint v0.33.0. Earlier reports established isolated flight/hit formulas but put the live player hit test in the wrong phase. This pass corrects that interpretation.

## Evidence and behavior

scripts/emulate_player_projectile_order.py runs54 actual0x439140 manager updates, with two priority100 players running0x415e20 and a pre-existing spit/milk/bubble. The real0x421d10 walker, hit callback and subsequent flight/attachment transition execute. Cases vary approach offset and stationary/moving targets. Flat terrain and original stats are initialized. Projection/depth, auxiliary animation, milk attachment drawing and destructor cleanup are omitted; no Windows startup occurs. Fixture traces identify callback order and resulting target/projectile positions and pending force.

Players precede projectiles in the update list. Their contact walker invokes the later projectile's hit callback **before that player's integration**. A projectile's own later walker does not walk backward to the players. The browser now dispatches those hits in the player contact phase, using the projectile's current pre-flight position. Hit force is queued after that player's pending force has been copied, so it is consumed by its next normal update. A hit spit is deleted at its manager turn before flight; milk/bubble change to attachment callbacks and do not fly again on the hit update. The54 combined cases match browser positions, target selection and queued forces.

This removes an artificial second player-contact opportunity after flight. It also retains the bubble's actual pre-flight age for the capture budget. A bubble can capture during the player phase before its age61 expiry callback would run. The previous test calling this a phantom hit was based on the browser's wrong phase, not the original walker.

Spit sets its deletion flag without clearing0x20000000. The contact walker checks solid membership, not deletion. Therefore later player walks can still invoke the same spit before its removal turn. Milk/bubble clear contact membership at their first hit. All360 isolated impact fixtures now record these flags as well as force and sound requests. Forced-fall and nuke player callbacks do not initiate their own contact walks; present-but-falling eligibility in a directly invoked hit callback does not prove that live path is reached. Ordinary actors can still contact falling body actors through their own walker.

scripts/emulate_effect_order.py runs80 original allocation/insertion/reprioritization/manager traversals with synthetic recording callbacks. Milk, bubble, captures and Second Chance controllers use priority200 and preserve creation order after reprioritization. Spit remains at default priority1000; equal-priority insertion puts newer spit first. Browser effect updates and projectile contact traversal now honor this distinction. Earlier statements that all effects share priority200 are superseded.

## Deliberate limits

This is not a full object-manager port. New-object insertion during a cached-next traversal, omitted visual/control nodes, arbitrary list mutations, removal-marked shots retained until the following frame, arena/effect interleaving and complete attachment-particle states remain open. The54 cases start with an existing projectile and do not establish same-frame spawn scheduling. Browser out-of-arena/age removal is still eager after flight, while the original manager may leave a solid deletion-marked object until its next turn. These are documented remaining recovery tasks, not permission to invent different forces. Original rendering and wall-clock cadence remain separate approximations.

Manual tests now explicitly run player contact walks before flight, or invoke the isolated callback under comparison. They no longer treat updateProjectiles as a complete global simulation phase.
