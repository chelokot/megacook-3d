# Orchestration: Tech Director, Divergent Bakeoff & Disjoint Swarms

Multi-agent execution in 3D fails catastrophically when 10–20 agents edit the same scene without unified art direction — producing clashing styles, clipped geometry, broken merges, and exhausted disks/quotas. Use structured orchestration instead.

## 1. The Tech-Director + Specialist Pattern

Keep **one canonical owner** (the Lead / Tech Director):
- Owns the **Style Bible**, canonical scene/repo, camera harness, acceptance criteria, and final merges.
- Personally inspects every rendered deliverable and audits specialist diffs for shortcuts before merging.
- Delegates focused bursts to specialists instead of dumping the whole project onto an uncoordinated swarm.

## 2. Divergent Bakeoff (V1–V4) Before Committing

Use a **Bakeoff** whenever:
- Establishing a brand-new visual direction / shader look / lighting mood,
- Fixing a stubbornly flat/ugly hero asset where incremental tweaks stalled.

**Protocol:**
1. Freeze an isolated throwaway copy (`work/bakeoff/<topic>/`) so canon stays clean.
2. Spawn 3–4 parallel fresh-context builders (or 1 fast look-dev specialist running structured V1–V4 + single-factor ablations).
3. Enforce **real divergence, not reskins**: each option commits to a distinct lighting, geometry, or shader thesis with a 1-line label. Give **bold freedom + explicit absurdity/anti-cheat constraints** rather than micromanaging every parameter.
4. Present all options side-by-side on **one comparison sheet or self-contained HTML canvas** (same fixed cameras, same seed).
5. Audit the winning option for hardcoded hacks (`if variant == 0`, camera-baked colors, unmotivated lamps), generalize parameters cleanly into data, then merge into canon.

## 3. Disjoint Swarm Partitioning (When Scaling Parallelism)

Parallel workers are safe **only** when all 5 rules hold:
1. **Core first, leaves in parallel:** Shared terrain/skeleton/camera/schemas/Style Bible are locked sequentially by the Lead before fanning out.
2. **Exclusive file & spatial ownership:** Each worker owns disjoint files AND disjoint world zones/slots (e.g., `places/ford.py`, `places/grotto.py`, or left-frame vs right-frame modules). Zero overlapping edits.
3. **Isolated RNG streams:** Every module seeds its own PRNG (`random.Random(seed_for(module_name))`) so adding foliage in Zone A never shifts rocks in Zone B.
4. **No recursive spawning & clean workspace hygiene:** Workers do not spawn sub-swarms, do not clone 20 full repo copies onto a nearly-full disk, and clean up temp renders on exit.
5. **Quota-aware tiering:** Use cheaper/faster models for log grepping, boilerplate, and blind A/B micro-judges; reserve flagship models for architecture, look-dev breakthroughs, and final audit.

## 4. Zero Sunk-Cost Reset ("Fire Everybody")

Generated code and procedural scripts have near-zero marginal cost; fighting a broken foundation burns hours and tokens.

Trigger an immediate clean reset when:
- A prototype accumulates tangled state/clipping across multiple systems,
- Two Gauntlet rounds fail to move a core visual defect,
- The chosen engine/renderer fights the visual goal (e.g., CPU Cycles bottlenecking an interactive world, or primitive math scripts hitting a plasticine wall).

**Reset procedure:** Preserve what actually works (approved meshes, palettes, reference board, lessons learned), archive the dead branch, start fresh on the cleaner architecture/representation, and re-run the fast loop.

## 5. Human Review Hygiene

- Never flood a chat thread with 20 separate comparison messages — humans lose track immediately.
- For `1–3` choices: send **one** crisp labeled sheet (`scripts/contact_sheet.py`).
- For `4+` choices or multi-decision batches: generate **one self-contained local HTML review page** showing side-by-side renders/clips so the user can scan and decide in seconds.
