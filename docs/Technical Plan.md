---
tags: [hellhole, tech]
engine: Unreal Engine 5.9
---

# Technical Plan (UE 5.9)

Back to [[HellHole-Game-Plan]].

## Biggest risk: fully destructible / diggable terrain
Unreal has no built-in voxel world.

- **A. Voxel system** (marching cubes / voxel plugin) → true free-form digging. High effort, high perf cost.
- **B. Pre-authored segments** with drill-through walls and Chaos-destructible caves → cheap, ships fast, less freedom.
- **C. Hybrid** (recommended): mostly authored level with drillable "veins" and breakable cave entrances.

MVP recommendation: **B or C**; keep **A** as a later ambition.

## Other notes
- First-person drill cockpit vs. on-foot combat: prototype early to decide.
- Gore: Niagara + decals + gib meshes; budget for perf.
- Version control: Git LFS for UE assets (`.uasset`, `.umap`, etc.).
- Verify 5.9-specific features (terrain/destruction tooling, Lumen/Nanite changes) against current docs before committing to an approach.

#hellhole #tech
