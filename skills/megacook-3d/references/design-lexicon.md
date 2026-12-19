# Design Lexicon, Reference Bar & Anti-Slop Tells (Phase 0A)

## 1. Decode Rough Prompts First (<= 5 lines)

Before touching code or DCC tools, translate vague or emotional requests into exact visual/craft axes and surface hidden pitfalls:

| Raw User Intent | Decoded Senior Craft Target | Hidden Pitfall to Preempt |
| --- | --- | --- |
| "Make it darker / moodier" | Lower ambient fill, lock 3–4 Notan value tiers, deepen shadow saturation, rely on 2–4 motivated practical lights with falloff + rim separation | Crushing foreground readability into pure black, or adding fake unmotivated fill lamps that turn night into grey soup |
| "Feels flat / plastic / low-res" | Add PBR roughness separation, directional key+rim contrast, normal/bump micro-structure, bevel/chamfer edge catches, subsurface/translucency on foliage/skin | Blaming texture resolution when the real culprit is omnidirectional fill lighting destroying form shadows |
| "Make it alive / organic" | Break symmetry, layer primary/secondary/tertiary forms, add multi-species scatter with non-repeating silhouettes, shared wind field with vertex weights, secondary cloth/hair/particle motion | Copy-pasting rotated clones with uniform random jitter (jitter never rescues a repeated shape) |
| "Match this concept / screenshot" | Preserve silhouette hierarchy, color-temperature opposition, and proportional ratios; reconstruct physically plausible 3D joinery where 2D art cheats | Pixel-loss overfitting (Goodhart) or blindly copying impossible 2D perspective/floating attachments into 3D |
| "It has no soul / that's not it / I don't feel it" | Stop building. Put the full frame next to the reference, name in plain words where the feeling breaks, rewrite the essence statement and pick the 1–3 perceptual anchors that carry it | Answering with more assets, more detail or a better metric on parts; the complaint is always about the whole |
| "Make it look like real footage" | Full-frame camera statistics matched to the footage (exposure, shadow floor, highlight roll-off, sharpness, grain, lens), plausible dirt and irregularity, a living world beyond the subject, body presence for first-person views | Per-asset realism that still reads as a level editor in the full frame |
| "Build a whole world / game look" | Lock one shared Style Bible (palette, bevel language, roughness range, lighting rig, color management) before building any asset | Letting parallel agents invent clashing art styles ("Frankenstein asset soup") |

## 2. Building an Unarguable External Bar

A Gauntlet Loop only works when the agent can **visibly lose** to an external standard.

1. **Hunt real top-1% references first:** Find 3–6 benchmark frames from top studios, films, photography, or games in the exact genre/style. Save them under `work/ref/` with a one-line `sources.txt` stating what each reference governs (e.g., `lighting & fog`, `bark & foliage scale`, `silhouette & proportion`, `UI framing`).
2. **Optional generated concept anchors:** If the subject is novel and no real reference exists, generate 3–4 distinct style directions (e.g., via image-gen) and let the user pick one *only* as a **mood, palette, and silhouette bar** — never as literal 3D construction truth.
3. **Never confuse sibling scale refs with design refs:** Label every reference by role (`identity`, `lighting`, `material`, `scale`).

## 3. High-Craft Design Vocabulary (Activate the Right Register)

Explicitly choose and record your target choices across these 6 axes in `work/brief.md`:

- **Form & Silhouette:** primary / secondary / tertiary massing; 70/30 detail-to-rest ratio; clear negative space; shape language (chiseled angular vs slumped organic vs tapered); readability at **actual viewing / gameplay pixel height**.
- **Value & Lighting (Notan):** 3–4 distinct luminance planes (foreground silhouette, lit focal subject, midground transition, atmospheric background); motivated chiaroscuro; practical light sources with physical emitters; color-temperature opposition (e.g., warm amber `2700K` practicals vs cool slate-blue sky fill); rim light for figure-ground separation.
- **Color Management:** Filmic / **AgX** / **ACES** tone mapping; controlled highlight roll-off (no clipped pastel "soap"); coherent palette with 1 dominant temperature, 1 accent, and anchored neutrals.
- **Materials & Surface Story:** PBR roughness contrast (wet stone vs dry moss vs brushed brass vs matte cloth readable even in greyscale); edge wear, crevice AO, contact grime where objects meet ground; real material thickness (folded hems, recessed joints, never paper-thin single-sided walls).
- **Camera & Framing:** Intentional focal length (24–35 mm environmental scale, 50–85 mm portrait/hero); leading lines; foreground framing elements without occluding the focal beat; calibrated horizon and eye level.
- **Motion & Secondary Life:** Weight, anticipation, follow-through, overlapping action; **zero default linear easing**; physically grounded contacts (no foot slide, no rigid shear on hanging props).

## 4. Identity Lock Protocol (Mandatory for Reworks)

When upgrading an existing model, character, or scene:
1. Capture `00-baseline` from fixed cameras **before** editing anything.
2. Write down explicitly:
   - **Must survive:** proportions, silhouette landmarks, facial expression/archetype, key costume/prop beats, signature palette.
   - **May change:** mesh resolution, surface craft, shaders, lighting, rig/physics, secondary detail.
3. Keep `00-baseline` immutable. Every rework review compares against both the target bar and `00-baseline` so upgrades never mutate the subject into an unrecognizable stranger.
4. **Identity comes from the user.** The identity source is the user's reference or an asset the user explicitly approved. "Better than the last attempt" or "less bad, but still slop" is not approval. Keep `work/verdicts.md` with every user verdict verbatim and dated; never label anything "approved" without a matching line there.
5. When reworking an earlier attempt, also list what *was wrong* with it against the reference, so those traits are not locked in by accident.

## 5. The 3D AI-Slop Tell-List (Hunt and Kill on Sight)

Flag and fix immediately whenever any of these appear:

1. **Primitive assembly:** visible raw cylinders, UV spheres, icospheres, cones, or uniform cubes pretending to be organic anatomy, trees, rocks, or furniture.
2. **Omnidirectional fill soup:** flat, shadowless lighting caused by oversized ambient light, camera-attached headlamps, or dozens of hidden fill/darkening lights (destroys 3D form and washes contrast into "soap").
3. **Default gray / plastic PBR:** uniform mid-roughness (`0.5`), missing normal/bump micro-structure, stretched UVs (`> 2×` aspect distortion), or glowing emissive surfaces with no physical light source.
4. **Floating & impossible contacts:** props hovering millimeters above tables, shadows detached from feet, straps/ropes ending bluntly mid-air, cloth passing through knees, or geometry clipping cleanly through walls with no joinery or contact shadow.
5. **Copy-paste monotony:** identical rocks, tufts, teeth, or trees stamped across a frame (even with random rotation/scale).
6. **Overbuilt meaningless noise:** stacked rings, spikes, random greebles, or competing bevel layers that add polygon clutter without improving silhouette, shading, or structural story.
7. **Linear robotic motion:** constant-velocity keyframes, 1-frame dead stops, uninterpolated path snapping, or hanging lanterns/cloth shearing like parallelograms in wind.
8. **Metric-hacked artifacts:** single-camera point-cloud/micro-splat mosaics, world-space color blotch lattices, or `if object == hero` special-casing that breaks from any other angle or seed.
9. **Dead character faces:** stacked-disc "target" eyes, a permanent grin, eyes that do not converge, expressions that only read through head motion.
10. **Level-editor worlds:** empty rectangular surfaces with props sprinkled on top, perfect window grids, box cars, a dead city, uniform light with no exposure drama, no sense of danger or scale.
11. **Synthetic sound:** noise-generator wind, crowds or breath without real onsets and room; it reads as AI slop even when the spectrogram looks sane.
12. **Celebrating the validator:** presenting triangle counts, "0 errors" or passing tests as if they were the result.

## 6. Craft Notes That Carried Real Wins

- **Character eyes and face:** one globe surface carrying iris and cornea, with lids sliding over it; the upper lid covers the top of the iris; the eye sits in a socket framed by brow and cheek; both eyes converge; one clean catchlight plus a wet line. Expression must read with the head locked: cheeks and lower lids move with the mouth, each emotion has a distinct mouth shape, and the eyes lead a head turn.
- **Hands and garments:** one hand mesh with per-finger joints and different curl depths; garments with real thickness; fastenings that could be built (buckle hole, keeper, strap end).
- **First-person presence:** own shadow, weight transfer, contact with the surface, exposure to the drop, and camera impact on landing carry the feeling far more than distant detail.
