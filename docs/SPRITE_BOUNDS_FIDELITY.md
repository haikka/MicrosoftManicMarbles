# Player sprite bounds — v0.41.0

The browser now uses the original player's projected sprite rectangle instead of a20-pixel size multiplied by collision radius. Normal sprites become smaller relative to the newly recovered arena projection. Flattening and enlargement follow their separate visual mesh widths.

## Confirmed recovery

- `0x43b740`, called by `0x414a00`, creates the player's ten-vertex mesh. Vertex0 is `(0,0,0)` and vertex1 is `(0xe666,0,0)`, both with homogeneous component65536. Physical dimensions are then reduced by `0x170a`; this does not reduce the raw visual mesh vertex.
- `0x419220` executes `0x41d210`, computes `width = projectedVertex1.x - projectedVertex0.x`, divides it by2 with signed truncation, and shifts the resulting rectangle coordinates right16. Its raw framebuffer top is `vertex0.y + width`; bottom is `vertex0.y`.
- `0x419e90` repeats the same primary rectangle calculation for applicable callbacks. The browser maps framebuffer coordinates through the verified reversed row transfer.
- `0x419830` writes Schreck's mesh vertex only while the enlargement branch is active. Before any enlargement, the collision diameter is `0xcf5c` but visual diameter remains `0xe666`. At the end of shrinkage, both are `0xe666`. The browser now retains `meshDiameter` separately so an inactive update cannot overwrite the initial visual width with collision size.
- `0x4181e0` uses visual width `0x11999` during Wiggly's flatten sequence and restores `0xe666` on exit. The existing recovered flatten state supplies this visual width independently of collision radius.

`scripts/emulate_sprite_bounds.py` runs512 original `0x419220` calls, including its original mesh transform/projection. It supplies zero-rotation meshes and matrices from the independently executed camera fixtures. Random positions, four widths and24 camera poses are covered. Every integer corner matches `nativePlayerQuad`; integration tests also verify that changing collision radius alone cannot change the drawn rectangle.

The translated helper preserves the object-translation matrix before projecting local vertex1. Combining position and local width before a fixed multiply can change rounding and is avoided.

## Remaining differences

This recovers the base rectangle, not every final rasterized sprite pixel. Canvas texture sampling/edge inclusion differs from the original rasterizer. The browser shadow, charge arrow, capture outline and player marker remain adaptations. Native stretch/squash flags (`0x419220`, `0x419830` and renderer deformation), secondary layers, clipping, exact sort order and camera tracking still need separate recovery. Native rolling/flatten frame selection was already recovered in earlier checkpoints.

Only presentation state changed. Contact diameters, movement, impulses, cooldowns, ability strength and AI have not been retuned.
