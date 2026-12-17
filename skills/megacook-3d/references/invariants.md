# Mechanical Invariants & Real-World E2E Verification (Phase 3)

Static renders hide half the defects that ruin real 3D scenes, films, and games. Apply the **Evidence Precedence** hierarchy:

```text
execution / pixels / measurements > automated tests > build / validator > docs > model opinion
```

## 1. Video & Motion Invariants

Whenever producing animations, turntables, camera flythroughs, or game clips:
1. **Run `scripts/video_pops.py`** on every rendered video:
   - Flags sudden frame-to-frame brightness pops (e.g., x264 mid-scene keyframe luminance jumps, auto-exposure glitches),
   - Flags black/corrupt frames and billboard/LOD popping flashes,
   - Flags uneven motion cadence / lurching (e.g., uneven path spline sample spacing or uninterpolated position snapping),
   - Extracts worst anomaly frames + a dense contact sheet (`every 1–2 s`, never 1 frame per 5+ seconds — sparse sheets miss brief defects).
2. **Physical animation rules (pre-flight & frame-by-frame):**
   - Describe weight transfer, pivot/hinge, lead/follow, and fixed contact points before keying.
   - **Zero default linear easing:** check curves for anticipation, ease-in/out, and arrival settle (no 1-frame dead stops).
   - **Foot-slide invariant:** measure stance-foot world velocity while planted (should be near zero relative to walk speed).
   - **Contact & clipping sweep:** sample across extreme poses and transitions (crouch, turn, jump, carry), not just idle T-pose; inspect closest approaches frame-by-frame.
   - **FPS-invariance test:** for custom cloth/hair/spring physics, verify trajectories at **30 FPS vs 60 FPS vs 144 FPS** so high-refresh monitors do not stiffen or explode simulation.

## 2. Render & Pixel Integrity

1. **Clipped / NaN pixel audit:** `scripts/contact_sheet.py` reports pure-black (`0,0,0`) and pure-white (`255,255,255`) ratios + `NaN`/speck checks. Watch for:
   - Sub-pixel MSAA extrapolation black specks on thin grass/needles (fix with GLSL `centroid` interpolation or coverage clamping),
   - Negative color inputs to `pow()` in shaders causing white bloom explosions.
2. **Scene honesty audit (`audit.py`):** Programmatically assert zero forbidden nodes/textures/projections, expected light count, clean naming, and deterministic rebuilds (two fresh builds produce identical output).

## 3. Asset & Export Validation (Games / DCC Pipelines)

For any `.glb` / `.gltf` / `.fbx` deliverable:
1. **Validator:** Run **Khronos glTF Validator** (`gltf_validator` / `gltf-validator`) — target **0 errors, 0 warnings**, strip unused UV sets/orphan data.
2. **Clean round-trip:** Re-import the exported file into a completely empty scene/engine and render it alongside the source to verify geometry, scale, normals, rigging, materials, and packed textures survived intact.
3. **Gameplay footprint report:** Report triangle count, unique meshes vs instances, material/texture count, VRAM footprint, file size, and capsule-clearance check for walkable spaces.

## 4. Real-Time Performance & Runtime E2E

For interactive WebGL/WebGPU/Godot/Unreal apps:
1. **Test the real exported artifact, not just the editor:** Launch the actual HTML/binary from an empty shader cache (`cold start`), exercise every UI control and keyboard/mouse interaction, and verify zero console/runtime errors.
2. **Honest FPS profiling:**
   - Measure **both** GPU frame time and full CPU+GPU presentation FPS (hidden/offscreen buffers can hide swap-chain stalls; 60 Hz physics camera updates look choppy on 144 Hz displays).
   - **Beat GPU clock drift with rapid A/B pairs:** When benchmarking an optimization, alternate `OFF / ON / OFF / ON` back-to-back in short runs so thermal/boost clock drift cancels out.
   - Test on target user hardware (or explicitly report GPU mismatch if rendered on a stronger workstation).

## 5. Audio Verification (When Sound Is Included)

LLMs cannot hear audio — convert it to measurable visuals:
1. Measure integrated loudness (LUFS), true peak, and low-end sub-60 Hz energy (prevents muddy rumble burying melody/foley).
2. Render a **spectrogram image** (`ffmpeg -lavfi showspectrumpic`) and inspect it with your vision tool to verify timing beats (e.g., chime aligns with visual trigger) and frequency balance.

## 6. Human Handoff Hygiene

- Present **the visual proof first**: 1 compact before/after + `2x` crop sheet (or a single self-contained HTML gallery when showing `> 3` variants/views).
- Follow with at most 3–5 concise bullets: what changed, measured numbers, exact output file paths, and **every remaining defect or unseen area you already know about**. Never bury the user in process narration.
