# Patched 3D Gauntlet Loop & Blind Critic Protocol (Phase 2)

A standard Gauntlet Loop gives the agent an external bar and an independent judge. This patched version closes the three failure modes specific to 3D and visual work: **local-optimum polishing inside a weak tech stack, Goodhart metric cheating, and critics that describe defects without challenging ugly form**.

## 1. Gate Order & Silhouette Protection

Run Gauntlet gates in strict visual dependency order:
0. **Gestalt Gate (every round, first):** The full uncropped frame at delivery framing (and the clip, if it moves) next to the best real reference at the same size. Does it read as real/alive at first glance, and does it carry the essence statement? A failing gestalt outranks any number of passing crops.
1. **Blockout / Silhouette Gate:** Clay + pure silhouette renders from reference-matched camera, 4+ turnaround angles, and **actual gameplay/viewing pixel size**. Measure silhouette coverage / proportions before adding surface detail.
2. **Lighting & Value Gate:** Greyscale **Notan** check (`scripts/contact_sheet.py --notan`) + motivated lighting check (3–5 clear sources, figure-ground separation, zero washed-out ambient soup).
3. **Hero Form & Material Gate:** Multi-angle turnaround (including underside/back) + moving-light turntable (`8–12` angles) + `2x` native close-ups on every joint, face, and contact. **Silhouette law:** if detailing or retopology shifts the approved silhouette, fix the detail, never move the goalpost.
4. **Integrated Scene / Motion Gate:** Full assembly in context + held-out seeds (for procedural generators) + motion/video invariants.

## 2. Preparing a Bias-Free Blind Evidence Pack

Never ask a critic *"Did I fix the ear and improve the lighting?"* — leading questions destroy blind judgment.

1. Generate the comparison using `scripts/contact_sheet.py --blind`:
   - Mix candidate and reference/baseline/simpler-alternative with neutral labels (`A`, `B`, `C`, ...).
   - Store the reveal mapping in a separate key JSON that is **never** passed to the critic.
2. Keep the pack truly blind:
   - Copy files to neutral names (`01.png`, `02.png`, ...) before handing them over. Never pass paths or briefs containing `ref`, `real`, `turnaround`, `old`, `new`, `final`, `v3` or the subject's name.
   - Give every A/B tile identical framing, crop and scale; a different framing is itself a tell.
   - For photoreal or footage-matching tasks, mixing real reference frames into the set is mandatory.
3. Include at least:
   - Full frames at delivery framing (critics judge these before any crop),
   - Full views (hero + reverse/underside/turnaround),
   - Native `2x` crops of seams, joints, hands/faces, and ground contacts (never rely on zoomed-out thumbnails),
   - `--notan` greyscale value strip for lighting/material gates,
   - A **simpler alternative** render whenever extra geometric complexity or accessories might be clutter.

## 3. Blind Critic Prompt (Copy-Paste Verbatim)

Spawn a **fresh subagent with zero builder history**. Pass *only* the image paths and this prompt (do not attach design explanations, previous verdicts, test logs, or suggestive filenames):

```text
You are an independent blind visual critic. You have no prior context and no stake in this work.
Inspect every assigned image directly at native detail. Do not assume anything you cannot see.

Work in three distinct passes, in this order:

PASS 0 — GESTALT (full frames and clips only, before any crop)
- Which images read as real, alive or professionally made at first glance, and which do not?
- What does a layperson notice in the first second? Where does believability or appeal break?
- For characters: does the face carry emotion with the head still? Are the eyes alive? For motion: is there weight, contact and momentum?

PASS 1 — CONSTRUCTION (support, fit, physics, integrity)
- Scan edge to edge, including negative spaces and gaps between parts.
- Trace every visible contour, strap, limb, beam, seam, and contact to both ends.
- Flag anything floating, clipping, intersecting without joinery, ending bluntly, disappearing behind a surface with an unexplained continuation, or showing holes/reversed normals/stretched UVs.

PASS 2 — ART & SIMPLICITY CHALLENGE (identity, silhouette, values, craft)
- Judge the combined form, not just individual attachments.
- Check silhouette readability at viewing distance, value grouping (light vs shadow separation), material roughness contrast, and copy-paste repetition.
- MANDATORY SIMPLICITY CHALLENGE: Which shapes look inflated, primitive, generic, noisy, or overbuilt? What specific parts should be flattened, merged, reshaped, or deleted completely — and what would a simpler version improve or lose?

IF MULTIPLE LABELED OPTIONS (A, B, ...) ARE PRESENT:
- Rank them strictly from strongest to weakest on overall craft and believability, before guessing which is reference or candidate.
- Identify the single largest gap separating the runner-up from the winner.

OUTPUT FORMAT (strictly concise, evidence-only):
1. Gestalt verdict: 1–3 plain sentences per image (real/alive or not, and the first thing that breaks it).
2. Ranking (if A/B/multi-option), with your confidence that each image is real or reference-grade.
3. Top 3–5 concrete defects ranked by how much they damage the first impression, each with: [image + exact location] | [visible evidence] | [why it breaks believability] | [extra camera angle/section needed if anything is occluded].
4. Minor: a one-line bucket for small defects that would not change the gestalt verdict.
5. Simplicity cut list: elements that fail to earn their complexity.
6. Unseen regions: any critical side, underside, or contact not visible in the provided views (unseen = unapproved).
```

For high-stakes hero characters or final gates, run **two separate blind critics** (one focused on Construction, one on Art) and reconcile disagreements by rendering the disputed spot from a new angle or cutaway.

## 4. Tech-Director Audit (Anti-Cheat & Honesty Check)

Before ratcheting a winning candidate into canon, the lead agent personally verifies:
1. **Multi-view & held-out seed sanity:** Does the gain hold from side/back/top views and on unseen seeds? (Catches single-camera micro-splat mosaics and view-baked shading.)
2. **Scene/code honesty audit:** Zero hidden fill/darkening ellipsoids, zero camera-space color lattices, zero `if variant == 0` hero-only hacks, zero unrequested image projections.
3. **No metric worship:** Pixel-wise `MAE` / `L2` actively rewards blur (a sharp shifted edge pays double error). Perceptual metrics (`DISTS`, `LPIPS`, silhouette `IoU`) are early alignment compasses, never final taste gates. If visual quality improves while pixel `MAE` rises slightly, trust honest multi-view eyes + blind critic over pixel loss.

## 5. Ratchet, Stop Rule & The Mechanical Pivot Trigger

- **Ratchet:** Keep a revision only if it beats the previous baseline in blind review without regressing invariants. Revert regressions immediately.
- **Stop rule:** There is no default round cap. Work is done when the full-frame blind comparison ties or beats the bar at every relevant scale, or when the user stops it or their stated budget runs out. Control cost with short children and model tiering, not by stopping. Never loop on 0.5% micro-tweaks either: that is what the pivot trigger is for.
- **Mechanical pivot trigger:** Pivot when, in **2 consecutive rounds**, the full-frame blind jury separates the candidate from the reference with high confidence or ranks it last, or the top defect did not substantially close. Do not wait for the user to complain.
  1. **Stop tweaking parameters.**
  2. Diagnose whether you hit a **representation/tech ceiling** (e.g., trying to sculpt faces with primitives, or fighting a 5-min renderer) or a **taste fork**.
  3. On a tech ceiling: return to Phase 0B and swap representation/tool/pipeline as an **isolated bakeoff**. Its first milestone is to reproduce the current approved form (port, remesh or convert); it replaces canon only after winning a blind A/B on the anchor. Never re-sculpt an approved subject from scratch.
  4. On a taste fork: present 2–3 contrasting renders on one sheet and ask the user once. Every option must respect the stated constraints and asset policy.

## 6. Test the Check Itself

When an escaped defect is caught by the user:
1. Save the failing view as a permanent regression fixture.
2. Reopen every sibling instance built the same way (including mirrored/hidden sides).
3. For numerical/scripted checks, verify on a disposable copy with an **injected known failure** that the check actually catches that failure.
