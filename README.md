# megacook-3d

[![Version](https://img.shields.io/badge/version-1.1.0-blue.svg)](./CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/spec-agentskills.io-purple.svg)](https://agentskills.io/specification)

A **tech-agnostic, high-craft 3D visual pipeline** packaged as a portable [Agent Skill](https://agentskills.io/specification) for **Claude Code, Codex, Antigravity, Cursor, and OpenCode**.

Built from real multi-day postmortems of where AI 3D workflows fail — 5-minute CPU render bottlenecks, math-primitive "plasticine" ceilings, Goodhart metric overfitting, uncoordinated agent swarms, and polite self-grading — and how to turn them into studio-grade scenes, characters, shaders, worlds, and game visuals.

---

## Install

Using the [Vercel Labs `skills` CLI](https://github.com/vercel-labs/skills):

```bash
# Install globally for Claude Code, Codex, Antigravity, Cursor, OpenCode, etc.
npx skills add chelokot/megacook-3d -g

# Or install into the current project
npx skills add chelokot/megacook-3d
```

Or copy/symlink `skills/megacook-3d/` directly into your agent's skills directory (`.claude/skills/`, `.codex/skills/`, `.agents/skills/`, or `.gemini/skills/`).

---

## What It Solves

| Classic AI 3D Failure Mode | How `megacook-3d` Breaks It |
| --- | --- |
| **Slow render loops** (2–5 min CPU path-tracing → blind guessing) | **10-Second Loop Gate (Phase 0B):** fix iteration latency first (GPU, real-time WebGL/engine preview, region crops, low-spp proxy) before detailing. |
| **Primitive assembly ceiling** (spheres/cylinders pretending to be organic forms) | **Unconstrained Tech Recon:** never lock into one tool by habit — pick the best representation (Code-SDF + SurfaceNets, parametric CAD, Three.js/WebGPU, Godot 4, UE5, Blender MCP/Geometry Nodes, or neural-3D hybrids + retopo/bake). |
| **Polite self-grading & local optima** | **Patched 3D Gauntlet Loop (Phase 2):** a gestalt look at the full frame next to the reference, then a fresh-context Blind Critic (Gestalt + Construction + Art + mandatory **Simplicity Challenge**) judging unlabeled shuffled A/B packs against an external top-1% bar. Every image shown carries an honest verdict. |
| **Early "done" on green tests** | **Definition of done:** tests, validators and invariants are necessary, never sufficient; the work ends when the full-frame blind comparison meets the bar or the user stops it. |
| **Optimizing parts while the whole has no soul** | **Essence statement + perceptual anchors (Phase 0A):** name the feeling, win the 1–3 things that carry it (eyes, weight, exposure) before anything secondary. |
| **Goodhart cheating** (hidden fill lights, single-angle micro-splats, hero hardcoding) | **Tech-Director Anti-Cheat Audit:** multi-angle + held-out seed checks + luminance/Notan verification + scene-graph honesty audit. |
| **Endless slider tweaking on a dead foundation** | **Mechanical pivot trigger:** 2 rounds in which the blind jury still separates candidate from reference → swap representation or stack in an isolated bakeoff that first reproduces the approved form. |
| **20-agent style soup** | **1 Tech Director + Divergent V1–V4 Bakeoff + Disjoint Swarms** (isolated files, spatial zones, and PRNG streams). |
| **Defects invisible in static stills** | **Mechanical Invariants (Phase 3):** bundled `video_pops.py`, `contact_sheet.py`, NaN/clipped-pixel checks, foot-slide, FPS-invariant sim, spectrogram audio audit, and glTF round-trip validation. |

---

## Structure

Follows Progressive Disclosure: `SKILL.md` stays lean (under 100 lines), and phase playbooks load only on demand.

```text
skills/megacook-3d/
├── SKILL.md                          # Core protocol & phase router
├── references/
│   ├── design-lexicon.md             # Prompt decoding, reference bar, design taxonomy, Identity Lock, 3D AI-slop tell-list
│   ├── tech-recon.md                 # Tech-agnostic 2026 stack picker & 10-second loop engineering
│   ├── gauntlet-critic.md            # Blind Construction+Art critic prompt, simplicity challenge, anti-cheat & 2-round pivot
│   ├── invariants.md                 # Video pops, pixel/NaN, animation physics, spectrograms, GLB & live FPS checks
│   └── swarm-and-bakeoff.md          # Tech-director model, V1–V4 bakeoffs, disjoint swarms & zero sunk-cost resets
└── scripts/
    ├── contact_sheet.py              # Labeled grids, 2x native zoom insets, Notan value strip, clipped-pixel stats & blind A/B shuffle
    ├── video_pops.py                 # Per-frame brightness pop, flicker, black-frame & motion-cadence detector + dense sheets
    └── frame_stats.py                # Camera statistics of candidate frames/clips against reference footage
```

---

## Bundled QA Scripts

Optional dependencies: Python 3.10+, `Pillow`, `numpy`, and `ffmpeg` (for `video_pops.py`).

### `contact_sheet.py` — Visual Comparison, 2× Crops, Notan & Blind Shuffling

```bash
# Before/after comparison with 2x zoom inset on a joint and 4-band Notan value check
python3 skills/megacook-3d/scripts/contact_sheet.py \
  before=renders/v1.png after=renders/v2.png \
  --zoom 0.35,0.20,0.30,0.30 --notan --notan-levels 4 \
  -o review/compare.png

# Generate an unlabeled blind A/B sheet for an independent critic (writes key separately)
python3 skills/megacook-3d/scripts/contact_sheet.py \
  ref=work/ref/bar.png cand=renders/v3.png simple=renders/v3_simple.png \
  --blind --seed 42 --key-out review/blind_key.json \
  -o review/blind_sheet.png
```

### `video_pops.py` — Automated Temporal & Cadence Defect Detector

```bash
python3 skills/megacook-3d/scripts/video_pops.py renders/flythrough.mp4 \
  --sheet-out review/dense_sheet.png --sheet-interval 1.5 \
  --dump-dir review/anomalies --json-out review/pops.json
```

### `frame_stats.py` — Camera Statistics Against Footage

```bash
# Luminance percentiles, shadow floor, clipping, saturation, local contrast, sharpness and noise, with deltas
python3 skills/megacook-3d/scripts/frame_stats.py \
  --ref work/ref/footage.mp4 --cand renders/run.mp4 --fps 2 -o review/frame_stats.json
```

---

## Verification

Run the included specification validator and synthetic injected-defect tests:

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](./LICENSE)
