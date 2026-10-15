# Flatten and original ability artwork — v0.27.0

## Recovered sprite resources

The browser previously packaged only48 rolling frames per playable character. Native animation-table0x44d428 contains additional entries. `scripts/recover_action_frames.py` checks each56×56 rectangle against its original sheet and catalogs42 valid additional crops in analysis/action_frame_manifest.json and test fixtures. Runtime palette-conditioned strips now have six rows. Empty valid crops are preserved; absent out-of-sheet entries are not invented.

Confirmed uses:

|Character|Frame indices|Native evidence|
|---|---|---|
|Wiggly|49–53|Flatten callback0x4181e0 clamps phase49–53|
|Wiggly|54–56|Spit flight0x4322d0 indexes creator metadata+0xd8+(age%3)*4|
|Pete/Bessie|49–51|Milk flight0x4353b0 uses+0xc4+(age%3)*4|
|Bertha|55|Bubble constructor0x433500 and active-shield branch0x419830 use+0xdc|

The renderer now uses these original images for flattening, spit/milk flight, bubbles and the shield body. Spit/milk project onto the recovered raw0.9-square XY mesh rotated by stored heading. Collision diameters are separate and unchanged. Bubble billboard scale/anchor still uses the browser camera; captured-victim outlines and splash particles remain approximations. No generated replacement art was added.

Native milk and spit/bubble flight harnesses now initialize tagged sprite metadata and record selected frame indices. Their original gameplay instructions verify the frame mappings alongside motion; bubble fixture initialization supplies the constructor's known55 frame.

## Flatten mechanics

0x418330 begins flattening: zero planar direction/temporary force, install sprite callback0x4181e0, set active defense and cooldown. The sprite callback marks auxiliary shadow hidden, changes the **mesh** diameter to0x11999 and clears the object's solid/list-contact flag while open. It does not change collision diameter+0x28.

The callback initializes phase49 when outside49–53, advances by0x8000(half a frame), then holds53. Releasing0x418460 restores solid membership immediately, clears active defense and requests closing. Expiry in0x4183c0 does the equivalent. During closing, phase decrements byhalf a frame. Below49, the callback returns to rolling phase0, sets direction(0,0,65536), scalar speed0x1999 and mesh diameter0xe666, and clears closing/auxiliary-hidden bits. This is the recovered small exit hop.

The browser now uses these frames and lifecycle. It stops using a vertically squashed rolling sprite, immediate visual recovery and a body-radius reset. Collision membership follows animation state instead of simply checking defTime. Original0x4155b0 suppresses planar integration when the solid flag is absent; the browser preserves that distinction, including the activation frame's temporary-force clear. Contact on release is possible while unfolding. The hop passes through ordinary friction/integration, as native control flow specifies.

`scripts/emulate_flatten.py` runs28 actual0x4181e0 callbacks with no hooks, including active/inactive, open/closing, endpoint and out-of-range phases. Checks phase, contact flag, active/closing bits, direction/scalar, mesh/body diameters and auxiliary visibility. Integrated regression verifies phase53 hold, collision restore, nine closing updates from53, unchanged body diameter and exit hop.

## Validation and limits

198 tests pass;216 stability scenarios complete17,451,080 checks, maximum4362 updates,20 nuke cases. Portable source tests, standalone syntax and a browser visual check supplement these.

The v0.28 combined trace corrects the earlier timing interpretation:0x415e20 calls input0x415a60, then primary animation through0x42ab30, then surfaces/contacts/integration.0x423b90 invokes draw callbacks; it is not the primary animation dispatcher. Therefore flatten becomes non-solid on its activation update, release starts unfolding on that same update, and the forced-fall callback does not advance this animation. The browser now follows that order. Phase sequence and hop constants are recovered; wall-clock timing remains governed by the provisional36Hz clock. See PLAYER_CONTROL_FIDELITY.md for171 complete Wiggly callbacks and576 broader control updates.

Nuke entry0x4160d0 replaces the flatten sprite callback, so the browser stops unfolding at blast and uses its retained rolling orientation. Native shared animation-phase quirks and non-solid nuke motion still require a combined trace; current nuke presentation is not claimed exact. Original camera/rasterization, action-sprite gains/lighting, other unclassified frames, input/object-list mutation and captured bubble rendering remain ongoing investigations. The persistent goal is not complete.
