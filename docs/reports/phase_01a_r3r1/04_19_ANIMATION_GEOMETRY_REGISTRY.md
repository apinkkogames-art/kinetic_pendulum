# 19 real animation geometries

**Implemented 19/19; native default selection/frame verified 19/19.** Native captures are actual GL runtime pixels, never mockups. First four defaults have separate motion clips. Additional original modes have native motion clips as listed in `evidence/NATIVE_CATALOG_RESULTS.json`. `MODES_NATIVE_CONTACT_SHEET.jpg` resizes actual frames; full-resolution originals/XML remain alongside it. No hardware FPS is inferred.

Canonical pure Kotlin: `music/.../KineticCatalog.kt`, `PatternGeometry.position`. Every path is a function of the **same consumed-sample phase** used by note crossings. No frame-count or independent animation clocks. GL guide paths, trails and balls use the registry; Compose card/creation/chooser previews use it with a representative phase. Viewport projection uses the shorter edge, same normalized coordinate system and bounded reusable GL vertex buffer. Palette choice never changes positions or pitch. Non-pendulum paths are kinetic animations, not literal gravity simulation.

| Native preset | Pattern | Actual runtime frame | Motion proof |
| --- | --- | --- | --- |
| Magenta Current | Pendulum | mode_01.png | motion_01.mp4 |
| Glass Garden | Flower | mode_02.png | motion_02.mp4 |
| Violet Cascade | Wave | mode_03.png | motion_03.mp4 |
| Cyan Constellation | Orbit | mode_04.png | motion_04.mp4 |
| Amber Horizon | Half Disc | mode_05.png | frame + analytic motion test |
| Silver Dial | Disc | mode_06.png | motion_06.mp4 |
| Bouncing Copper | Bounding | mode_07.png | frame + analytic motion test |
| Porcelain Spiral | Spiral | mode_08.png | frame + analytic motion test |
| Carousel Keys | Roundabout | mode_09.png | frame + analytic motion test |
| Velvet Passage | Tunnel | mode_10.png | frame + analytic motion test |
| Stellar Chimes | Star | mode_11.png | frame + analytic motion test |
| Carmine Strings | Heart | mode_12.png | frame + analytic motion test |
| Endless Breath | Infinity | mode_13.png | frame + analytic motion test |
| Radial Resonance | Spoke | mode_14.png | frame + analytic motion test |
| Double Sun | Fan | mode_15.png | frame + analytic motion test |
| Aurora Plucks | Aurora Ribbon | mode_16.png | motion_16.mp4 |
| Woven Silk | Lissajous Loom | mode_17.png | motion_17.mp4 |
| Tidal Raga | Tidal Interference | mode_18.png | motion_18.mp4 |
| Helix Pizzicato | Helix Bloom | mode_19.png | motion_19.mp4 |

Numerical checks: 19 × 2/8/12 balls × 241 phases; every coordinate finite and inside ±0.90. Minimum pairwise sampled trajectory RMS distance **0.285620882617102**, threshold >0.06; every mode has nonzero travel. Full 57-row bounds/travel table: `evidence/geometry.csv`. Coordinates leave room for focused glow; screenshots verify representative framing, not a proof of every possible device layout.

Normal and Expanded Player share one GL view and sample transport. Explicit Reset/document loading resets; live pattern choice retains the timeline, preserving musical crossing semantics and preventing visual geometry from triggering duplicate notes. Unknown raw IDs fall back to Pendulum without overwriting the raw saved string. Legacy saves with no pattern remain the classic shared-pivot fan (Pendulum).
