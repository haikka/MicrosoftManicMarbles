# Character-selection ambient animation — v0.74.0

The browser previously looped all nine portraits continuously at100ms per frame and flashed the highlight every250ms. It omitted the original APETE2 and ASCHRECK2 portrait variants. Original code establishes different, recoverable behavior.

## Recovered behavior

The actual `0x41f540` construction prefix creates two nine-portrait sets plus SS_HILITE. All portrait intervals are50ms. Most start stopped/completed (flags6); Ashley's two copies continuously loop (flags8). The second set reuses seven resources, but uses nine-frame APETE2 and ASCHRECK2 in place of fifteen-frame APETE1 and thirteen-frame ASCHRECK1. The original two-frame highlight has interval100ms.

The ambient block at`0x41fafb..0x41fb82` checks each pair. When both copies are completed it chooses which copy is visible using rand()%2. Each ambient iteration then has a1/10 chance to restart one random portrait in each set, with two independent rand()%9 choices. Restarts preserve the original source frame and timestamp; playing portraits advance through the shared native GUI dispatcher. Hidden copies still advance. These decisions are now translated in `selection-sequence.mjs`, reusing the verified dispatcher from the result-screen recovery.

Portrait counts, flags, intervals, dimensions and positions are generated from the actual native constructor fixture in `selection-animation-data.mjs`. APETE2 and ASCHRECK2 are lossless copies of already recovered embedded resource previews. Locked characters remain unavailable; the existing browser dimming is preserved.

During held biography display, the original nested loop calls the GUI dispatcher but does not run the ambient restart block. The browser similarly advances existing portrait frames while the biography is open without consuming ambient RNG. Browser biography navigation itself remains the previously accepted adaptation.

## Verification and scope

- `scripts/emulate_selection_construction.py` executes actual construction, registration and position/interval setters for19 animators. It stops at the highlight interval setter before input-graph setup. Its final100ms interval is the captured call argument, not a later measured presentation rate.
- `scripts/emulate_selection_animation.py` supplies those constructed sprite pointers to the original ambient instruction range, then executes actual`0x424b20` dispatch. Four experiments cover two RNG seeds at16ms and51ms supplied presentation intervals:1,600 ambient iterations and30,400 sprite observations. RNG, flags, clocks, frames and visibility match the browser translation.
- `tests/selection-sequence-native.test.mjs` compares those native observations and the generated descriptor table. The biography test checks the intentionally separated dispatch/restart paths; it is not a complete native biography/input execution.
- `scripts/build_selection_animation_proof.py` creates `outputs/SELECTION_ANIMATION_CHECK.html`. Actual Canvas draws every reference iteration and compares each visible image source rectangle/destination against the recorded native frame and constructor position, with the existing browser prompt and locked-character dimming explicitly retained.

Allocation, bitmap loading/registering, pointers and clocks are controlled boundaries; the original Windows input graph and renderer are not executed here. The original selection loop is not subject to the result screen's51ms limiter. The browser uses one iteration per RAF with strict per-sprite intervals, so display scheduling changes the real-time random restart rate. Its selection seed is deterministic1996 rather than an assertion about whole-program native RNG. The highlight's keyboard-selected cell and biography navigation are supplied by the browser controls. This is a scoped recovery, not whole-screen native runtime equivalence.

## Release checks

All349 source tests and349 portable-package tests pass. The standalone module passes syntax validation. Actual Canvas checks all1,600 ambient iterations; source and standalone selection run without warnings/errors. Source navigation verifies WASD, biography/back with the same character retained, and Pete double-click confirmation to field selection. Physics, collisions, cooldowns and AI are unchanged by this UI pass.
