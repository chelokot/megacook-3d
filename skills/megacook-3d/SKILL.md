---
name: megacook-3d
description: >-
  Tech-agnostic, high-craft 3D modeling, scene, shader, animation, and game-visual pipeline driven by a patched Gauntlet Loop. Use whenever the user asks to create, match, upgrade, or unslop 3D scenes, characters, worlds, shaders, animations, or game art in any engine or tool (Blender, Three.js/WebGPU, Godot, Unreal, CAD, SDF sculpting, or neural-3D hybrids) to eliminate AI slop, primitive ceilings, slow render loops, metric overfitting, and early self-declared victory.
license: MIT
compatibility: Compatible with Claude Code, Codex, Antigravity, Cursor, and OpenCode. Optional Python 3.10+ (Pillow, numpy) and ffmpeg for bundled QA scripts.
metadata:
  author: chelokot
  version: "1.1.0"
  repository: https://github.com/chelokot/megacook-3d
---

# megacook-3d

Build 3D scenes, models, shaders, animations, and game visuals that beat an external studio-grade bar instead of settling for "first valid render."

## Non-Negotiables

1. **Evidence precedes opinion:** `rendered pixels / execution / measurements > tests > build > model opinion`. Reading source, checking filenames, or seeing thumbnails never counts as visual inspection.
2. **Full frame, in motion, next to the real thing:** Judge the deliverable the way the viewer meets it: the full uncropped frame at delivery framing (and the clip, if it moves), side by side at the same size with the best real reference. Crops only localize defects. Never claim "passes as real" or "beats the bar" from crops or isolated assets.
3. **10-second loop before craft:** Never iterate visuals on a 2–5 minute CPU path-trace loop. Fix iteration latency first (GPU backend, real-time viewport/WebGL/engine preview, region crops, low-spp proxies) so a full look takes `<= 10–30 s`.
4. **Never lock into one tool by habit:** Choose the strongest geometry representation and render stack for the specific task. Scripting primitives in Blender or GDScript has a hard plasticine ceiling; break out of it early.
5. **Never self-grade, and label every image honestly:** The builder cannot declare visual victory; every milestone passes an independent, fresh-context **Blind Critic** against an external bar. Every image or clip you show, intermediate or final, opens with a one-line verdict against the bar ("still reads as CG: flat exposure, dead street"). No celebratory framing unless the full-frame blind jury agrees. If an experiment is worse than canon, say so before the user finds it.
6. **Done means the bar is met:** Tests, validators, zero pops and clean invariants are necessary, never sufficient. Work ends only when the full-frame blind comparison ties or beats the bar at every relevant scale (full frame, close-up, gameplay pixel size, in motion), or when the user stops it or their stated budget runs out. A round count is never a reason to deliver.
7. **Anchors first, coarse-to-fine:** Win the 1–3 perceptual anchors that carry the feeling (see Phase 0A) before anything secondary. Within each: silhouette & massing -> motivated lighting & values -> materials & surface story -> secondary/micro details -> motion & sound.
8. **Pivot the method, never the approved form:** When a representation or stack hits its ceiling, replace it without sunk-cost guilt, but never discard the user's approved forms, proportions or taste decisions. A new representation must first reproduce the approved form and win a blind A/B on the anchor before it replaces canon.
9. **Asset policy is a constraint:** Record what the user allows (stock, CC0, neural-generated, scans, mocap, recorded audio). If they forbid something, never use it and never recommend it as an option.
10. **Anti-cheat integrity:** No hidden fill-light soup, camera-only projections, single-angle micro-splats, or hero-only hardcoding unless the user explicitly asks for a 2D matte/projection.

## Workflow Phases (Progressive Disclosure)

Load each reference file **only when entering that phase** to keep context lean.

| Phase | Goal | Read On Entry |
| --- | --- | --- |
| **0A · Decode & Bar** | Translate the raw prompt into an essence statement, perceptual anchors and senior design vocabulary, hunt top-1% references, record the asset policy, lock identity if reworking. | [references/design-lexicon.md](./references/design-lexicon.md) |
| **0B · Tech Recon** | Inspect hardware/GPU/tools, research SOTA representations & engines, pick the stack + build a `<= 30 s` capture harness. | [references/tech-recon.md](./references/tech-recon.md) |
| **1 · Massing & Bakeoff** | Decompose into disjoint modules/seeds; the lead builds the anchors. On creative forks or stuck elements, run a parallel V1–V4 divergent bakeoff before editing canon. | [references/swarm-and-bakeoff.md](./references/swarm-and-bakeoff.md) |
| **2 · 3D Gauntlet Loop** | Gestalt look -> build -> render full-frame + multi-view evidence -> fresh-context Blind Critic (Gestalt + Construction + Art + Simplicity) -> audit honesty -> ratchet or pivot. | [references/gauntlet-critic.md](./references/gauntlet-critic.md) |
| **3 · Invariants & Handoff** | Run mechanical detectors (video pops, frame statistics against footage, NaN pixels, foot-slide in every locomotion mode, FPS-invariant sim, GLB validation, real runtime FPS) and deliver honest visual proof. | [references/invariants.md](./references/invariants.md) |

## Execution Loop

### Phase 0A — Decode, Essence & External Bar
1. **Essence statement:** One sentence naming the target feeling in the user's own words, made physical (e.g. "the stomach drop when stepping onto a ledge 20 m above traffic", "a face whose eyes are alive"). Write it at the top of `work/brief.md`.
2. **Perceptual anchors:** Name the 1–3 things that carry that feeling (characters: eyes, lids, sockets and cheeks, then expression, then hands; first-person motion: exposure and drop, body weight and contact, camera and photographic statistics). Gates run on the anchors first; no effort goes to secondary assets while an anchor still loses. If unsure, ask the user one question: "what matters most here?"
3. **Decode rough intent in <= 5 lines:** Map colloquial requests ("make it magical / darker / alive / not plastic / soulful") to concrete visual axes and surface hidden pitfalls.
4. **Build a Bar the agent can lose to:** Gather 3–6 real top-1% references in the exact genre/medium (or generate 3–4 concept anchors strictly for mood/palette/proportion, never copying nonsensical 2D construction literally into 3D). Save them under `work/ref/`. If the user asks to "match, then exceed", run two gates: match the reference, then beat it at every scale.
5. **Asset policy:** Record in `brief.md` which asset sources are allowed. Default: everything self-authored or procedural unless the user allows more.
6. **Identity Lock (for reworks):** Capture `00-baseline` from fixed cameras first. Identity comes from the user's references and the user's explicit approvals, never from "the last attempt" or "better than the latest regression". Log every user verdict verbatim with a date in `work/verdicts.md`.

### Phase 0B — Tech Recon & Fast Loop
1. **Audit the machine first:** Check available GPU/VRAM, remote render host, installed engines/DCCs, and local/API 3D generators before choosing a stack.
2. **Pick the best representation for the job** (see [references/tech-recon.md](./references/tech-recon.md)), filtered by the asset policy.
3. **Lock a deterministic capture harness:** Fixed camera config (`frame.cfg` or script) including the delivery framing, one-command render + contact sheet (`scripts/contact_sheet.py`), and repeatable seed(s). Confirm one check renders in `<= 30 s`.
4. **Time-box infrastructure:** Build pipelines, scorers and libraries only as far as the next visible anchor improvement needs. Show the first honest anchor improvement within about 30–45 minutes; never spend an hour with no visible delta.

### Phase 1 — Anchors, Coarse-to-Fine & Divergent Bakeoff
1. **The lead owns the anchors:** Do the taste-critical anchor work yourself. Delegate infrastructure, mechanical leaves and blind critics. Every builder child renders and inspects its own output through the shared harness and returns a before/after sheet with a verdict; its scope fits one context.
2. **Partition cleanly:** Split large scenes into independent modules with isolated RNG streams and disjoint file ownership. Never unleash an uncoordinated swarm on one shared scene file.
3. **Verify big shapes first:** Inspect silhouette, multi-angle turnaround (front/side/back/top/3-4 + gameplay pixel scale), and greyscale value grouping before adding fine detail.
4. **Divergent Bakeoff when stuck or exploring look-dev:** Spawn 3–4 throwaway variants (different lighting/geometry/shader theses, not reskins) + single-factor ablations in isolated copies, compare on one sheet/HTML canvas, audit the winner for shortcuts, then generalize cleanly into canon.

### Phase 2 — The Patched 3D Gauntlet Loop
Repeat per milestone (anchor, hero asset, look-dev, final integration):

0. **Gestalt look:** Put the full frame (and clip) next to the reference at the same size. Write 3–5 plain lines: what a layperson notices in the first second, and where the feeling breaks. Only then list defects, ranked by damage to the anchor.
1. **Build / Revise:** Address only the top 1–3 defects from the previous critique. Keep each revision reproducible (never overwrite baseline).
2. **Capture Evidence Pack:** Use [scripts/contact_sheet.py](./scripts/contact_sheet.py) to produce:
   - Full frames at delivery framing first, then multi-view sheet + `2x` native crops of joints/contacts/problem zones + `--notan` luminance strip.
   - For blind evaluation: `--blind` shuffled unlabeled A/B sheet with identical framing and scale per tile (candidate vs bar, before vs after, or complex vs simpler), key saved separately, neutral file names only.
3. **Blind Critic (fresh subagent, zero builder context):** Pass *only* the unlabeled images and the prompt from [references/gauntlet-critic.md](./references/gauntlet-critic.md): Gestalt first, then Construction and Art with the simplicity challenge.
4. **Tech-Director Audit & Ratchet:**
   - Open every cited view yourself. Verify zero cheats (alternative angles, held-out seeds, scene graph/lights/materials) and that every child's materials, textures and clips are actually wired in the final render.
   - Keep only changes that beat the previous state. Revert regressions immediately.
   - **Mechanical pivot trigger:** If the full-frame blind jury separates the candidate from the reference with high confidence, or ranks it last, in 2 consecutive rounds, pivot: return to Phase 0B and run the new representation as an isolated bakeoff that first reproduces the approved form. Do not wait for the user to complain. If the blocker is a taste fork, ask the user with options that respect every stated constraint.
5. **"That's not it" protocol:** When the user says it does not feel right, stop building. Look at full frames next to the reference, rewrite the essence statement and anchors in `brief.md`, confirm them in one line, then resume.

### Phase 3 — Mechanical Invariants & Delivery
Before presenting, run the automated checks from [references/invariants.md](./references/invariants.md) that static vision misses. They are necessary, never sufficient (Non-Negotiable 6):
- **Motion / Video:** [scripts/video_pops.py](./scripts/video_pops.py) on every clip; foot-slide on every locomotion mode, airborne secondary motion, landings, IK target continuity, clearance across every garment and limb pair, FPS-invariance (30 vs 144 FPS).
- **Photoreal / footage-matching:** [scripts/frame_stats.py](./scripts/frame_stats.py) against reference footage (luminance percentiles, shadow floor, clipping, saturation, sharpness, noise) as a compass; the full-frame blind jury stays the gate.
- **Render / Asset:** Clipped/NaN pixels, non-manifold/unused-UV/glTF validation + clean round-trip re-import, and real-time runtime FPS/cold-start in an isolated display when targeting interactive apps.
- **Audio (if present):** Compare onset, envelope, spectral tilt and stereo field against a reference recording, not only loudness and spectrogram sanity. Noise-generator ambience reads as synthetic; ship fewer, cleaner sounds.
- **Present to user:** Lead with the honest verdict and the remaining gap, then 1 compact full-frame before/after next to the reference + `2x` crop sheet (or one local HTML gallery for `> 3` options), the key measured numbers, and exact output paths.

### Context Hygiene
Inspect downscaled sheets; read native-size crops only where a defect is suspected; hand bulk image inspection to critics. Keep `brief.md` and `verdicts.md` current so compaction never loses the essence, anchors, policy or the user's verdicts.
