# Changelog

All notable changes to `megacook-3d` are documented here. This project follows [Semantic Versioning](https://semver.org/).

## [2.1.1] - 2026-12-24

### Added
- `procedural.md`: a few examples of how missing light shows in a real-time picture (things that hover, water like plastic, fire like a sticker, a flat white sun), as a way of looking and not as a checklist.

## [2.1.0] - 2026-12-24

The strongest method of the earlier projects had been buried in a reference file as "a compass": find the five most primitive checks in which yours differs from real footage, repair all five, measure again, find the next five. In an eight-hour run with 2.0 the agent read it and never measured, and the result was called boring and unreal.

### Added
- `scripts/gap.py`: about fifty primitive numbers for every frame (tone, colour, detail, structure, movement, change in time, sound), real ones and yours prepared alike; prints the five furthest gaps as separate facts with the moments to look at, how often a real one is outside, and earlier fives that came back. Several families of examples, your own numbers, and as a second layer blind questions about what only eyes can count.
- "The next five" as the main loop in `SKILL.md`, in the definition of done and in the report.
- Looking from other sides as a step of its own. Clipping and physics, with conservation of momentum and energy, checked by a program everywhere.
- One minute that gives the feeling before anything is widened; a test player that reaches the end before anything is polished.
- For games: play with real keys and mouse within the first hour, and an automatic run of the whole route at many frame rates. In a trial these found the four worst faults, and no film showed them.

### Changed
- `measuring.md` starts with how to find a five, how to prove it and how numbers lie.
- Sound and living motion always come from recordings.

## [2.0.0] - 2026-12-24

Rewritten from evidence: a month of 3D projects traced through their transcripts, and an experiment on 34 rejected pictures. The question was why an agent calls B good, hears "B is bad", agrees at once and then makes it good. In 61 of 76 traced complaints it had already opened a picture that showed the defect. Version 1.1 said "use an external bar and a blind critic", and an agent that had read it an hour earlier used its own main branch as the bar. So the rules moved from prose into the command that produces the look.

### Added
- `scripts/look.py`: four critics with empty context, one narrow question each, plus a neutral gate that also scores professional work, an optional comparison with a reference, and a warning about stale renders. 75% of a demanding user's complaints found, against 46% for one general question and 57% for four. It joins the findings of all rounds into one ranked list of what is still open, because in a trial the agent ignored a fault that critics had named round after round.
- `references/measuring.md`: distributions of real examples, masks, motion with a cause, clipping, audits of your own correctors, and how a check that says "clean" lies. The instruments themselves are left to the model.
- `references/procedural.md`: procedural first, recordings for what is a recording, and a table of representations that make bad results hard to produce.
- `references/machines.md`: compute only what answers the question, what waiting really consists of, and permission to build your own machine, with examples that were checked in code and logs.
- `references/playable.md`: games and worlds.
- `references/long-run.md`: a day of autonomous work.

### Changed
- `SKILL.md` explains why defects go unreported and leaves the how to the model. Rituals, caps and phase gates are gone.
- The taste reference is collected from real verdicts and translates symptoms into causes.
- Generated meshes, textures and stock packs are no longer recommended. They need the user's word.

### Removed
- `contact_sheet.py`, `video_pops.py` and `frame_stats.py`. Agents write such tools themselves, shorter and for the scene at hand.
- Lists of current products, the V1 to V4 bakeoff protocol and the swarm rules.

## [1.1.0] - 2026-12-19

Lessons from the first real runs (a stylized game character and a photoreal first-person parkour demo): agents judged crops while the full frame failed, graded their own work, stopped on green tests, re-sculpted approved forms from scratch, and used assets the user had forbidden.

### Added
- Non-Negotiables: full frame in motion next to the real thing; an honest verdict on every image shown; a definition of done in which tests and invariants are necessary but never sufficient; asset policy as a hard constraint.
- Phase 0A: essence statement, 1–3 perceptual anchors that gate everything else, asset policy, a two-stage "match, then exceed" bar, and `work/verdicts.md` with the user's verdicts verbatim.
- Phase 2: a gestalt look before any defect list, and a "that's not it" protocol that stops building and rewrites the brief.
- Blind critic v2: PASS 0 on full frames and clips, neutral file names, identical framing, mandatory real frames for photoreal sets, defects ranked by impact with a separate minor bucket.
- `scripts/frame_stats.py`: luminance percentiles, shadow floor, clipping, saturation, local contrast, sharpness and noise of candidate frames or clips against reference footage, with a synthetic test.
- Motion invariants: foot-slide in every locomotion mode, airborne secondary motion, landings, IK target continuity, clearance across every garment and limb pair.
- Audio realism against a reference recording; design-lexicon entries for character faces, first-person presence and new slop tells; known engine and harness pitfalls; delegation rules (the lead builds the anchors, children render their own output and fit one context); an infrastructure time-box; context hygiene.

### Changed
- The 2-round pivot rule is now a mechanical trigger based on the full-frame blind jury, and a pivot must first reproduce the approved form in an isolated bakeoff before replacing canon.
- Zero sunk-cost resets apply to code, pipelines and representations, never to approved forms or taste decisions.
- Identity Lock takes identity from the user's references and explicit approvals, never from the last attempt.

### Removed
- The default cap of 4 Gauntlet rounds per milestone.

## [1.0.0] - 2026-12-18

Initial public release of the `megacook-3d` Agent Skill.

### Added
- `skills/megacook-3d/SKILL.md`: Lean, progressive-disclosure core pipeline combining prompt decoding, reference/bar synthesis, unconstrained tech recon, divergent bakeoffs, a patched 3D Gauntlet Loop, zero-sunk-cost pivots, and programmatic QA.
- `skills/megacook-3d/references/design-lexicon.md`: Reference hunting workflow, high-craft visual design vocabulary, Identity Lock protocol, and the 3D AI-slop tell-list.
- `skills/megacook-3d/references/tech-recon.md`: Tech-agnostic representation and engine picker (real-time WebGL/WebGPU, Godot 4, UE5, Blender MCP/Geometry Nodes, SDF + SurfaceNets sculpting, parametric CAD, neural-3D hybrids, multimodal video/mocap inputs, and fast-loop enforcement).
- `skills/megacook-3d/references/gauntlet-critic.md`: Fresh-context blind critic prompts (Construction + Art), simplicity challenge, silhouette/gameplay-scale gates, and anti-cheat audit rules.
- `skills/megacook-3d/references/invariants.md`: Mechanical evidence checks for video cadence/pops, pixel/NaN artifacts, animation contacts, FPS-invariant physics, audio spectrograms, GLB validation, and live runtime benchmarks.
- `skills/megacook-3d/references/swarm-and-bakeoff.md`: Tech-director + divergent V1–V4 bakeoff + disjoint-ownership swarm discipline and zero-sunk-cost reset criteria.
- `skills/megacook-3d/scripts/contact_sheet.py`: Dependency-light labeled grid generator with 2× native crop insets, luminance/Notan value strip, clipped-pixel stats, and randomized blind A/B shuffling with separate key export.
- `skills/megacook-3d/scripts/video_pops.py`: Per-frame brightness pop, flicker, black-frame, and motion-cadence anomaly detector with worst-frame extraction and dense contact-sheet output.
- `tests/test_skill.py`: Automated specification validator and synthetic injected-defect test suite for the bundled QA scripts.
