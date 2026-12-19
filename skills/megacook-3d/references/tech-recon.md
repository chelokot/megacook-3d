# Unconstrained Tech Recon & 10-Second Loop Engineering (Phase 0B)

Never default to writing a Blender Python primitive script (or any single engine) out of habit. Before building, inspect your hardware/tools and pick the **highest-leverage representation + render pipeline** for this exact task.

## 1. Hardware & Environment Audit (60 Seconds)

Check what is actually available before committing to a stack:
- **Local & remote GPU/VRAM:** `nvidia-smi`, `rocm-smi`, `vulkaninfo --summary`, or remote GPU server access. Never burn CPU minutes while a 24 GB GPU sits idle.
- **Installed runtimes & DCCs:** Blender version (`blender --version` — note Blender 4.x vs 5.x API differences), Godot, Unreal, Node/Three.js/Playwright, Python (`trimesh`, `scipy`, `PIL`, `numpy`, `open3d`, `cadquery`, `build123d`), `ffmpeg`, `gltf-validator`.
- **Available generators / APIs / local weights:** Check whether image-gen, local/API 3D mesh generators, or MCP servers (e.g., Blender MCP, engine MCP) are configured.

## 2. Tech-Agnostic Representation & Stack Picker

Filter every option below through the asset policy recorded in Phase 0A: neural-3D generators, scans/splats, stock or CC0 libraries, mocap and recorded audio are candidates **only if the user allows them**. Never recommend a route that breaks a stated constraint (for example scans when the user asked for procedural).

Match the representation to the problem's hardest bottleneck — and freely combine tools in a hybrid pipeline (e.g., generate/sculpt in Tool A, optimize/rig in Tool B, render/ship in Tool C):

| Bottleneck / Goal | Avoid (Low Ceiling) | High-Leverage SOTA Options |
| --- | --- | --- |
| **Organic heroes, characters, creatures, stylized rocks** | Stacking spheres/capsules/cones in code | **Code-SDF + SurfaceNets / Dual Contouring** ("in-code clay": smooth booleans, carving, 100k–500k tris baked in seconds, decimated via `meshopt`); **Blender Sculpt / Geometry Nodes**; **Neural-3D hybrids** (image or multi-view -> mesh via **TRELLIS.2**, **Hunyuan3D**, **Hyper3D Rodin Gen-2.5**, **Tripo**, **Meshy**) followed by headless Blender/quad retopology + PBR baking |
| **Hard-surface, props, mechanical joinery, architecture** | Hand-indexed vertex arrays | **Parametric CAD** (`build123d`, `CadQuery`, `OpenSCAD`, `Sloyd`) for crisp fillets, mortise-and-tenon joinery, watertight booleans -> GLB export; **Blender modifiers + Geometry Nodes** |
| **Large living worlds, dynamic lighting, wind, interactive demos** | 3–5 min/frame CPU Cycles | **Real-time WebGL / WebGPU** (**Three.js + custom GLSL/TSL/WGSL**, instancing, headless Playwright capture on GPU -> `20–50 ms/frame`); **Godot 4** (Forward+ / SDFGI / AgX / `isolated-gui`); **Unreal Engine 5** (Lumen / Nanite); **Raymarched SDF worlds** for pure procedural/shader pieces |
| **Photoreal captures / intermediate appearance locks** | Hand-faking complex foliage/clutter textures | **3D Gaussian Splatting (3DGS)** or multi-view neural reconstruction baked down to PBR meshes when game-ready geometry is required |
| **Offline cinema stills / final hero renders** | Iterating at 100% res + high spp | Iterate in **EEVEE Next / GPU Cycles / real-time proxy**; switch to high-spp Cycles GPU/CPU *only* at milestone gates and final delivery |
| **Cloth, hair, foliage, crowd motion** | Stiff static meshes or fighting buggy built-in spring bones | Custom **FPS-invariant Verlet / XPBD** solvers; unified CPU+GPU wind field with vertex weights (`WindWeight`, `WindPhase`); analytical IK for grounded feet |
| **Complex combat / character animation timing** | Describing motion purely in prose | **Multimodal input:** short reference clip, webcam/phone recording, or rough video-to-pose / mocap transfer -> retarget onto rig -> frame-by-frame contact audit |
| **Procedural audio / soundscapes** | Shipping unverified synth code | **Web Audio / DSP synthesis** or local GPU foley/TTS audited via **loudness stats + spectrogram images** (translate audio into vision so the agent can inspect it) |

## 3. Enforcing the 10-to-30 Second Feedback Loop

Visual quality scales directly with **how many honest look-fix cycles fit in an hour**.

- **Hard gate:** Before building details, verify that rebuilding and rendering a diagnostic view takes **`<= 10–30 s`** (and a full contact sheet `<= 60 s`).
- **If stuck on Cycles / offline path-tracing:**
  1. Use GPU backend (HIP / CUDA / OptiX / Metal) whenever available.
  2. During iteration: render at 50% scale, 16–32 spp with denoiser, or use `--region` cropped renders (`~10–20 s`) on the active element.
  3. **Blender Cycles Light Tree warning:** In large scenes with many distant emissives/lamps, Cycles' **Light Tree** can cause both non-local brightness drift and major slowdowns. Benchmark with `cycles.use_light_tree = False` — it can cut render time dramatically and isolate local lighting.
  4. Never run 2+ heavy CPU renders simultaneously on the same host without throttling thread counts; contention turns a 4-minute render into 20 minutes.
- **Fork-by-export trick:** If an existing offline Blender scene already has strong procedural assets but crawls during world-building/animation, export the approved meshes + vertex weights into a compact binary/GLB pack and iterate the world, lighting, wind, camera, and film in a **real-time GPU engine** (Three.js / Godot / UE5).

## 4. Deterministic Capture Harness

Lock repeatability in Phase 0B so before/after comparisons are pixel-registered:
1. Save fixed camera definitions (`frame.cfg` or `cameras.json`): hero angle, gameplay height/pixel scale, turnaround views (front / right / back / left / 3-4 / top / bottom), and close-up contact cameras.
2. Keep one single-command script (e.g., `./see.sh`) that rebuilds, captures fixed views, and calls `scripts/contact_sheet.py` to output a labeled comparison + `2x` crop + Notan strip.
3. On Linux headless hosts, run real-time engines/browsers through an isolated virtual display (e.g., headless Weston / GNOME / Xvfb + Vulkan/GL) with explicit GPU flags (watch for NVIDIA Vulkan presentation hangs under nested compositors — verify GL/EGL fallback if WebGL freezes).
4. Isolate RNG streams per asset/region so editing one boulder never reshuffles scattered grass or moss across the scene.
5. Include the **delivery framing** (the full frame the viewer will see, plus a fixed clip for anything that moves) in the camera set, so the gestalt gate is one command away.

## 5. Known Engine & Harness Pitfalls

Each of these has cost real debugging detours:
- **Godot runtime `GLTFDocument` import** generates no mipmaps: fur sparkles and fine textures show moiré. Import through the editor pipeline or generate mipmaps.
- **Godot soft shadows (PCSS)** stipple without TAA.
- **Transmission/subsurface** looks flat unless its light casts shadows.
- **Vertex colors** of the first GLB surface can be ignored on import; verify them in the engine, not only in the DCC.
- **Auto-exposure metered from the bloom pass** discards midtones; meter from the scene buffer.
- **Headless Chrome on NVIDIA** needs the EGL vendor file plus `--use-angle=gl-egl` for WebGL.
- **ffmpeg builds without libx264:** fall back to `libopenh264` (or `ffv1` for lossless analysis clips).
