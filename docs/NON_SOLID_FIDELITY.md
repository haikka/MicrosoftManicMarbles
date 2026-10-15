# Non-solid forced motion — v0.29.0

Original integrator0x4155b0 zeroes planar velocity whenever object flag0x20000000 is absent. This applies to ordinary movement, forced fall0x4169b0 and nuke flight0x415fc0. Nuke entry0x4160d0 replaces the animation callback but does not restore that flag. Therefore a flattened non-solid Wiggly can remain horizontally stationary during either forced state, despite nonzero direction, scalar speed and temporary XY force.

The browser already suppressed ordinary flattened motion but its separate fall/nuke translations omitted this shared rule. Both now honor the flag. Nuke captures the existing solid state before stopping the flatten animation; subsequent projectile contacts use that retained membership as well. Vertical gravity/floor behavior remains unchanged.

The original nuke and fall harnesses now vary solid membership across their160 initial states each. All960 callbacks match positions, directions/scalars, temporary/pending force and removal behavior. Together with prior lifecycle/flight fixtures and a dedicated live flattened→fall/nuke regression, this supports the stated interaction. Original source files remain unmodified.

201 source tests and216 stability scenarios pass. Matrix17,719,947 checks, maximum4373 updates,21 nuke cases. Native nuke rendering/retained animation-phase quirks, late effects/list mutation, whole-frame ordering and original runtime cadence remain unresolved.
