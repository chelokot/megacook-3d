# Changelog

All notable changes to `megacook-3d` are documented here. This project follows [Semantic Versioning](https://semver.org/).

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
