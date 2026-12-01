# Prototypes

Do not mix a mechanics test with heavy rendering in one experiment.

P0 and P1 are the current goal. P2-P4 are hypotheses for later and may change or be dropped after the look experiment.

## P0. Route and light in Unreal (M1)

One small route in one era (around 1990) in Unreal Engine 5.8: a wet street corner, a laundromat, a passage and stairs to a basement club. Three light regimes in one space: street (wet asphalt, a shop window, one neon accent), laundromat (cold fluorescent, then a dark door), basement (low ceiling, wood, green felt under a local lamp, haze, a comfortable and lived-in feel).
Build order: greybox of the whole route first (distances, visibility of the entrance, the descent), then light, then dress one corner at a time. Props are ready models with a confirmed license (`assets.md`) or simple placeholders. Make an own mesh in Blender only when no ready one fits and it matters for the frame, for example the neon sign. Signs are fictional, no real brands. The M1 has no Nanite and no Virtual Shadow Maps (see `vision.md`, Engine), so keep meshes conventional.
Deliverables: three stills from the same space, a walkthrough in the editor with a third person camera, and a first frame time reading on the M1, recorded as an editor baseline (not a performance conclusion: `quality.md` requires a packaged Development build for that).
Success: you want to look at these frames for months, the step from the street into the basement feels like a descent, and the editor baseline is recorded.

## P1. Staged scene in Unreal (M1, small scene)

A linear scene of 2-3 minutes in the P0 space: arrival, entering, a tense conversation. Sequencer, cameras, post-process, LUT. Heavy effects off.
Success: the scene looks like a film frame. Real measurements are recorded (frame time, memory), not estimates.

## P2. Tension scene with 3 NPCs

Debtor, owner, guard. Three actions: talk, slip into the staff area, leave. Simple Fear, Resolve and Stake parameters plus a set of facts.
Success: ten runs in a row, and you want to replay the scene differently instead of reloading a save.

## P3. Car feel

One car, one road. Heavy, pleasant to drive, no detailed damage physics.
Success: the drive is enjoyable on its own.

## P4. Combat model

Hit zones, armor on the torso, three wound states, a revolver and a pistol with short magazines.
Success: 1-3 serious hits take anyone out, danger is readable in advance, the player does not feel cheated.

## Order

Current goal: P0 and P1 on the M1, in Unreal 5.8. When the M5 Pro arrives, P2 and P3 are the likely next steps, P4 after P2. If P2 fails, rethink the core idea before investing in other prototypes.
