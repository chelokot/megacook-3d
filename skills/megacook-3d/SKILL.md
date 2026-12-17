---
name: megacook-3d
description: >-
  Tech-agnostic, high-craft 3D modeling, scene, shader, animation, and game-visual pipeline driven by a patched Gauntlet Loop. Use whenever the user asks to create, match, upgrade, or unslop 3D scenes, characters, worlds, shaders, animations, or game art in any engine or tool (Blender, Three.js/WebGPU, Godot, Unreal, CAD, SDF sculpting, or neural-3D hybrids) to eliminate AI slop, primitive ceilings, slow render loops, and metric overfitting.
license: MIT
compatibility: Compatible with Claude Code, Codex, Antigravity, Cursor, and OpenCode. Optional Python 3.10+ (Pillow, numpy) and ffmpeg for bundled QA scripts.
metadata:
  author: chelokot
  version: "1.0.0"
  repository: https://github.com/chelokot/megacook-3d
---

# megacook-3d

Build 3D scenes, models, shaders, animations, and game visuals that beat an external studio-grade bar instead of settling for "first valid render."

## Non-Negotiables

1. **Evidence precedes opinion:** `rendered pixels / execution / measurements > tests > build > model opinion`. Reading source, checking filenames, or seeing thumbnails never counts as visual inspection.
2. **10-second loop before craft:** Never iterate visuals on a 2–5 minute CPU path-trace loop. Fix iteration latency first (GPU backend, real-time viewport/WebGL/engine preview, region crops, low-spp proxies) so a full look takes `<= 10–30 s`.
3. **Never lock into one tool by habit:** Choose the strongest geometry representation and render stack for the specific task. Scripting primitives in Blender or GDScript has a hard plasticine ceiling — break out of it early.
4. **Never self-grade:** The builder cannot declare visual victory. Every milestone passes an independent, fresh-context **Blind Critic** against an external bar.
5. **Coarse-to-fine, always:** Silhouette & massing -> motivated lighting & values -> materials & surface story -> secondary/micro details -> motion & sound. Never polish textures on a broken silhouette.
6. **Zero sunk-cost resets:** If 2 consecutive Gauntlet rounds fail to close the main gap, stop tweaking sliders. Scrap the weak representation/stack and pivot.
7. **Anti-cheat integrity:** No hidden fill-light soup, camera-only projections, single-angle micro-splats, or hero-only hardcoding unless the user explicitly asks for a 2D matte/projection.

## Workflow Phases (Progressive Disclosure)

Load each reference file **only when entering that phase** to keep context lean.

| Phase | Goal | Read On Entry |
| --- | --- | --- |
| **0A · Decode & Bar** | Translate raw prompt into senior design vocabulary, hunt top-1% references, lock `00-baseline` identity if reworking. | [references/design-lexicon.md](./references/design-lexicon.md) |
| **0B · Tech Recon** | Inspect hardware/GPU/tools, research SOTA representations & engines, pick the stack + build a `<= 30 s` capture harness. | [references/tech-recon.md](./references/tech-recon.md) |
| **1 · Massing & Bakeoff** | Decompose into disjoint modules/seeds. On creative forks or stuck elements, run a parallel V1–V4 divergent bakeoff before editing canon. | [references/swarm-and-bakeoff.md](./references/swarm-and-bakeoff.md) |
| **2 · 3D Gauntlet Loop** | Build -> render multi-view evidence pack -> run fresh-context Blind Critic (Construction + Art + Simplicity Challenge) -> audit honesty -> ratchet or pivot. | [references/gauntlet-critic.md](./references/gauntlet-critic.md) |
| **3 · Invariants & Handoff** | Run mechanical detectors (video pops, NaN pixels, foot-slide, FPS-invariant sim, GLB validation, real runtime FPS) and deliver concise visual proof. | [references/invariants.md](./references/invariants.md) |

## Execution Loop

### Phase 0A — Decode & External Bar
1. **Decode rough intent in <= 5 lines:** Map colloquial requests ("make it magical / darker / alive / not plastic") to concrete visual axes (silhouette hierarchy, Notan value grouping, motivated practical lights vs cool sky fill, roughness separation, anti-slop tells) and surface hidden pitfalls.
2. **Build a Bar the agent can lose to:** Gather 3–6 real top-1% references in the exact genre/medium (or generate 3–4 concept anchors strictly for mood/palette/proportion — never copying nonsensical 2D construction literally into 3D). Save all references under `work/ref/`.
3. **Identity Lock (for reworks):** Capture `00-baseline` from fixed cameras first and write down what makes the subject recognizable and *must survive*. Never sculpt a rework from scratch without anchoring to baseline proportions.

### Phase 0B — Tech Recon & Fast Loop
1. **Audit the machine first:** Check available GPU/VRAM, remote render host, installed engines/DCCs, and local/API 3D generators before choosing a stack.
2. **Pick the best representation for the job** (see [references/tech-recon.md](./references/tech-recon.md)): e.g., Code-SDF + SurfaceNets for organic sculpting, parametric CAD for hard-surface/architecture, Three.js/WebGPU/Godot 4/UE5 for real-time worlds, Blender MCP/Geometry Nodes for offline assets, or neural-3D hybrids (TRELLIS.2 / Hunyuan3D / Rodin / Tripo / Meshy) cleaned via retopo + PBR baking.
3. **Lock a deterministic capture harness:** Fixed camera config (`frame.cfg` or script), one-command render + contact sheet (`scripts/contact_sheet.py`), and repeatable seed(s). Confirm one check renders in `<= 30 s`.

### Phase 1 — Coarse-to-Fine & Divergent Bakeoff
1. **Partition cleanly:** Split large scenes into independent modules with isolated RNG streams and disjoint file ownership. Never unleash an uncoordinated swarm on one shared scene file.
2. **Verify big shapes first:** Inspect silhouette, multi-angle turnaround (front/side/back/top/3-4 + gameplay pixel scale), and greyscale value grouping before adding fine detail.
3. **Divergent Bakeoff when stuck or exploring look-dev:** Spawn 3–4 throwaway variants (different lighting/geometry/shader theses, not reskins) + single-factor ablations in isolated copies, compare on one sheet/HTML canvas, audit the winner for shortcuts, then generalize cleanly into canon.

### Phase 2 — The Patched 3D Gauntlet Loop
Repeat per milestone (massing, hero asset, look-dev, final integration) with an explicit **round & budget cap** (default: max 4 rounds per milestone):

1. **Build / Revise:** Address only the top 1–3 defects from the previous critique. Keep each revision reproducible (never overwrite baseline).
2. **Capture Evidence Pack:** Use [scripts/contact_sheet.py](./scripts/contact_sheet.py) to produce:
   - Multi-view sheet + `2x` native crops of joints/contacts/problem zones + `--notan` luminance strip.
   - For blind evaluation: `--blind` shuffled unlabeled A/B sheet (candidate vs bar, before vs after, or complex vs simpler) with the key saved separately.
3. **Blind Critic (fresh subagent, zero builder context):** Pass *only* the unlabeled image paths and the prompt from [references/gauntlet-critic.md](./references/gauntlet-critic.md). Evaluate both **Construction** (support, attachment, clipping, holes, contact in motion) and **Art** (silhouette, values, materials, repetition, **simplicity challenge**: what improves if simplified/removed?).
4. **Tech-Director Audit & Ratchet:**
   - Open every cited view yourself. Verify zero cheats (check alternative angles, held-out seeds, scene graph/lights/materials).
   - Keep only changes that beat the previous state. Revert regressions immediately.
   - **2-Round Pivot Rule:** If 2 consecutive rounds yield marginal gains while a structural gap remains, **stop tuning**. Return to Phase 0B to switch representation/engine/pipeline, or ask the user if the blocker is a taste fork.

### Phase 3 — Mechanical Invariants & Delivery
Before declaring done, run automated checks from [references/invariants.md](./references/invariants.md) that static vision misses:
- **Motion / Video:** Run [scripts/video_pops.py](./scripts/video_pops.py) on every rendered clip to catch flicker, keyframe brightness pops, black frames, and lurching cadence. Check foot-slide, joint clipping across frames, and FPS-invariance (30 vs 144 FPS).
- **Render / Asset:** Check clipped/NaN pixels, non-manifold/unused-UV/glTF validation + clean round-trip re-import, and real-time runtime FPS/cold-start in an isolated display when targeting interactive apps.
- **Audio (if present):** Inspect loudness stats and spectrogram images visually.
- **Present to user:** Show 1 compact before/after + `2x` crop sheet (or a single local HTML gallery for `> 3` options), the key measured numbers, exact output paths, and any remaining defects you already see.
