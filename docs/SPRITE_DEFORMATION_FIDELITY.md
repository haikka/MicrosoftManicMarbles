# Primary sprite deformation and sizing order — v0.43.0

The browser now reproduces the original primary sprite squash/stretch rules for ordinary motion, jumps, Wiggly's recent spit and Pete's active brakes. The base sprite rectangle is cached before Schreck's mesh growth/shrink update, restoring the original one-update visual size lag. Sprite placement also corrects a one-pixel row offset found by executing the original rasterizer.

## Original routines and rules

`0x415e20` performs integration, then `0x419220` (projection, rectangle and vertical-motion deformation), then `0x419830` (jump/ability overrides and mesh resizing), and only afterward normalizes/caps velocity. Therefore braking stretch uses the pre-normalization speed scalar. Reprojecting the updated enlargement mesh in the renderer loses this ordering.

`0x419220` clears the primary deformation flag if last Z displacement is zero or the new position is no more than floor+`0x666`. Otherwise X scale is `256 + (fixed_mul(vz,0xcc0000) >>16)`, clamped224..288; Y scale is512 minus X. Raw scale values remain stored when the flag is cleared.

`0x419830` applies these overrides in order:

- Jump-start bit`0x100`: scales310/202, deformation enabled. This bit is not simply a held jump key; the previously recovered input/update flag supplies it.
- Wiggly's descriptor mask`0x20000`: during the first five offense-counter values, X is256 plus reset-minus-current, Y is512 minus X, deformation enabled. At other values this branch clears deformation, even if vertical motion or jump had enabled it earlier. This original override is retained.
- Pete's descriptor mask`0x40` while raw defense-active`0x800` is set: X is230 plus `min(80,speed >>7)` and Y is512 minus X. The already recovered brakes-active flag is used rather than assuming the key or a displayed timer means active.
- Schreck's existing enlargement branch writes the next mesh width after this frame's projection. The cached base quad therefore uses the preceding visual width. Collision resizing timing is unchanged.

The same projection/deformation helpers are called from `0x4169b0` (fall) and `0x415fc0` (nuke), with frozen action flags/counters. Their effects are now applied in the browser's forced callbacks as well.

## Evidence and tests

- `scripts/emulate_player_controls.py` now executes original projection/bounds instead of bypassing them.64 sequences /2,041 complete ordinary player callbacks record primary quad, scale values, deformation flag and final visual mesh width. All match the browser alongside the existing motion, counters, flags, audio and animation assertions. Comparing old/new fixtures confirms that all prior non-visual row fields stayed identical.
- `scripts/emulate_forced_sprite_deformation.py`:128 sequences /384 original fall/nuke callbacks across all four active species, three fall Z directions, nuke entry, retained jump/defense flags and recent offense. Projection, deformation, mesh sizing and movement execute; depth-list writes and animation dispatch are bypassed, nuke rand is fixed0. Every primary visual result and mesh width matches. This does not establish complete forced animation or layer fidelity.
- `scripts/emulate_sprite_raster_scale.py`:64 **unhooked** `0x41a790` raster calls draw a synthetic nontransparent indexed texture. Displayed bounds and filled pixel count verify integer scale multiplication, anchor and row conversion. This is not a comparison of real sprite sampling/palettes.

The raster scales width/height with signed32-bit multiply then shift8. It anchors at raw minimum X/minimum Y; after the final buffer row reversal, the scaled rectangle's top is `240 - rawBottom - scaledHeight`. The old browser used `239 - rawTop`, one row too high. Scaling expands from the original left edge rather than recentering the sprite; this recovered behavior is preserved.

## Remaining differences

Canvas source sampling, transparency/palette handling, clipped-edge quirks, auxiliary sprite layers, shadows, capture outline, charge arrow and marker remain partial/adapted. Camera intro/winner/nuke/shake callbacks are still open. No movement, collision, cooldown, attack strength or AI rule was retuned.

`outputs/SPRITE_DEFORMATION_COMPARISON.png` shows identical browser player states before/after, enlarged for inspection. It is not a recording of the running original.
