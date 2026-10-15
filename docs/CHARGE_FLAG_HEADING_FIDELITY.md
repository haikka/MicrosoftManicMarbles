# Charge flags, cooldown boundary inputs and steering reference

Checkpoint v0.38.0. Original-code traces now compare AI-visible action bits as well as positions/counters. Earlier motion-only comparisons did not establish these bits.

## Evidence

- Extended scripts/emulate_player_controls.py:40 sequences/947 complete0x415e20 callbacks across the four trial species. Added held-through-cooldown and release-on-zero inputs. Outputs include0x80 charging,0x40 windup and0x100 jump-start bits. Existing motion, diameter, defense/contact, animation and audio comparisons remain.
- scripts/emulate_charge_player.py:192 complete tracked-charge player updates with independently supplied stored heading, current motion direction, target bearing and remaining counter. Target is present but outside body contact; original charge/primary animation/surface/integration/normalization execute. Projection/depth/auxiliary sprite presentation is bypassed.
- scripts/emulate_forced_action_flags.py:42 actual fall/nuke-entry/nuke-flight callbacks record action bits and frozen counters. Presentation is bypassed and rand returns0. Browser comparisons cover charge/windup/jump-start bits, target slot and cooldowns; this does not mean every raw bit has a browser representation.

Each fixture records original PE SHA256 e737e7ab7b004b58de60f226edd562d47c71157c7850cf88d943f3903ae89f46 and its execution scope. No Windows startup or full AI/arena scene runs in these experiments.

## Corrections

1.0x415a60 clears transient charge0x80 on each ordinary input update.0x417310 sets it again only when a non-self target lookup succeeds within the charge window. The release callback0x417270 sets it on the release update even for an unguided charge. The browser previously retained a true charging flag throughout an unguided cooldown, presenting a false threat to opponents and the later body-contact cleanup. The flag now matches sampled native updates.

2. Continuation is dispatched while the charge counter remains nonzero; it is not gated by the preceding0x80 bit. The browser therefore continues evaluating the counter/target even when the preceding update advertised no charge. Losing the flag does not mean bypassing the native counter/window logic.

3. Holding J while initially unready starts winding up when the decremented counter reaches zero. Releasing J on that exact zero boundary can dispatch the release callback even without an intervening windup update. The browser's prior keydown-only start/windup-required release missed these paths. The new full sequences verify the resulting counters, sound, motion and action bits. Neutral auto-aim remains a keyboard adaptation.

4.0x417310 uses the actor's stored heading at+0x4c8. That value was written by the preceding0x415290 before the preceding contact pass. It can differ from the current reflected motion direction. The browser recomputed it from current direction at entry, which could reverse the native steering result after a collision. It now retains the stored heading until the normal selector updates it at its original point. All192 full charge updates match, including raw-angle turn quirks and cooldown thresholds.

5. Forced-fall0x4169b0 and nuke entry/flight0x4160d0/0x415fc0 do not clear these action bits or decrement action counters. Removed browser-only charge/windup clearing in nuke entry. Existing global AI polling can still observe the retained flags even while actor callbacks ignore ordinary controls.

## Remaining scope

Complete raw target/acquisition handle lifetimes, overlapping offense/charge inputs, blocked-input flags, full scene RNG consumption, arbitrary object interleaving and native runtime cadence remain under investigation. Body contact, motion and selected AI roots are translated separately; these tests do not establish a complete native game loop.
