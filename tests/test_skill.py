from __future__ import annotations

import json
import os
import re
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "megacook-3d"
SCRIPTS = SKILL / "scripts"
CUBE = np.array([[x, y, z] for x in (0, 1) for y in (0, 1) for z in (0, 1)], "f4")
CUBE_FACES = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]], "u4")


def run(script: str, *words: object, cwd: Path = ROOT, **environment: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, words)], capture_output=True, text=True, cwd=cwd, env={**os.environ, **environment})


class Scratch(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)


class SkillText(unittest.TestCase):
    def test_frontmatter_follows_the_specification(self) -> None:
        text = (SKILL / "SKILL.md").read_text()
        head = re.match(r"^---\n(.*?)\n---\n", text, re.S).group(1)
        self.assertEqual(re.search(r"^name: (\S+)$", head, re.M).group(1), SKILL.name)
        self.assertIn(f'version: "{(ROOT / "VERSION").read_text().strip()}"', head)
        self.assertLessEqual(len(re.search(r"^description: >-\n((?:  .*\n)+)", head, re.M).group(1)), 1024)
        self.assertLessEqual(len(text.splitlines()), 180)

    def test_every_link_leads_somewhere_and_every_file_is_linked(self) -> None:
        reached = set()
        for page in [ROOT / "README.md", *SKILL.rglob("*.md")]:
            for link in re.findall(r"\]\((\.{1,2}/[^)#]+)", page.read_text()):
                target = (page.parent / link).resolve()
                self.assertTrue(target.exists(), f"{page.name}: {link}")
                reached.add(target)
        self.assertEqual({f for f in SKILL.rglob("*") if f.suffix in {".md", ".py"}} - reached - {SKILL / "SKILL.md"}, set())


class Motion(Scratch):
    def clip(self, name: str, shake: range = range(0), cut: int = 10**6, black: int = -1) -> Path:
        noise = np.random.default_rng(3)
        texture = lambda h, w: cv2.GaussianBlur(noise.integers(0, 255, (h, w, 3), np.uint8), (0, 0), 2) // 2 + 60
        walls, ball = [texture(360, 640), texture(360, 640)[::-1] // 2], cv2.convertScaleAbs(texture(90, 90), alpha=1.4)
        path = self.tmp / f"{name}.avi"
        video = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 30, (640, 360))
        for k in range(70):
            frame = walls[k >= cut].copy()
            y = 130 + (8 * (-1) ** k if k in shake else 0)
            frame[y : y + 90, 150 + 3 * k : 240 + 3 * k] = ball
            video.write(frame if k != black else frame * 0)
        video.release()
        return path

    def report(self, clip: Path) -> dict:
        done = run("motion.py", clip, "-o", self.tmp / "out")
        self.assertEqual(done.returncode, 0, done.stderr)
        found = json.loads(done.stdout)
        self.assertGreaterEqual(cv2.imread(found["sheet"]).shape[0], 360 + 260 * len(found["worst_spots"]))
        return found

    def test_trembling_part_is_located_in_time_and_space(self) -> None:
        shaken, smooth = self.report(self.clip("shaken", shake=range(30, 45))), self.report(self.clip("smooth"))
        worst = shaken["worst_spots"][0]
        self.assertGreater(worst["frames"][1], 28)
        self.assertLess(worst["frames"][0], 47)
        self.assertTrue(200 < worst["at_px"][0] < 400 and 90 < worst["at_px"][1] < 260, worst)
        self.assertGreater(worst["jerk_px"], 5 * max([s["jerk_px"] for s in smooth["worst_spots"]], default=0.2))

    def test_an_edit_is_a_cut_and_not_a_jerk(self) -> None:
        found = self.report(self.clip("edited", cut=35))
        self.assertEqual(found["cuts"], [35])
        self.assertTrue(all(s["jerk_px"] < 2 for s in found["worst_spots"]), found)

    def test_black_frame_is_reported(self) -> None:
        self.assertEqual(self.report(self.clip("dropped", black=50))["black_frame"], [1, [50]])


class Clash(Scratch):
    def glb(self, reach: float) -> Path:
        keys, steps = np.array([0, 1], "f4"), np.array([[3, 0.2, 0.3], [reach, 0.2, 0.3]], "f4")
        blocks = [CUBE.tobytes(), CUBE_FACES.tobytes(), keys.tobytes(), steps.tobytes()]
        starts = np.cumsum([0, *map(len, blocks)]).tolist()
        kinds = [(5126, "VEC3", 8), (5125, "SCALAR", 36), (5126, "SCALAR", 2), (5126, "VEC3", 2)]
        tree = {
            "asset": {"version": "2.0"},
            "nodes": [{"name": "arm", "mesh": 0}, {"name": "coat", "mesh": 0, "translation": [3, 0.2, 0.3]}],
            "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1}]}],
            "accessors": [{"bufferView": k, "componentType": kind, "type": shape, "count": count} for k, (kind, shape, count) in enumerate(kinds)],
            "bufferViews": [{"buffer": 0, "byteOffset": start, "byteLength": len(block)} for start, block in zip(starts, blocks)],
            "buffers": [{"byteLength": starts[-1]}],
            "animations": [{"name": "reach", "samplers": [{"input": 2, "output": 3}], "channels": [{"sampler": 0, "target": {"node": 1, "path": "translation"}}]}],
        }
        text = json.dumps(tree).encode()
        text += b" " * (-len(text) % 4)
        path = self.tmp / f"reach{reach}.glb"
        path.write_bytes(struct.pack("<4sIIII", b"glTF", 2, 28 + len(text) + starts[-1], len(text), 0x4E4F534A) + text + struct.pack("<II", starts[-1], 0x004E4942) + b"".join(blocks))
        return path

    def test_animated_parts_clip_only_when_they_meet(self) -> None:
        bad, good = run("clash.py", self.glb(0.5)), run("clash.py", self.glb(1.5))
        self.assertEqual((bad.returncode, good.returncode), (1, 0), bad.stderr + good.stderr)
        self.assertRegex(bad.stdout, r"arm x coat: \d+ frames, worst \d+")
        self.assertIn("reach: 31 of 31 frames, 1 pairs, 0 pairs clip", good.stdout)

    def test_simulated_dump_and_joined_pairs(self) -> None:
        dump = self.tmp / "sim.npz"
        still = np.repeat(CUBE[None], 6, 0)
        drift = still + np.array([[2 - 0.3 * k, 0.2, 0.3] for k in range(6)])[:, None]
        far = still + 9
        np.savez(dump, **{f"{n}|verts": v for n, v in dict(leg=still, hem=drift, hat=far).items()}, **{f"{n}|faces": CUBE_FACES for n in ("leg", "hem", "hat")})
        self.assertIn("leg x hem: 2 frames", run("clash.py", dump).stdout)
        self.assertEqual(run("clash.py", dump, "--joined", "hem:leg").returncode, 0)
        self.assertIn("no such parts: hen", run("clash.py", dump, "--joined", "hen:leg").stderr)

    def test_nothing_to_compare_is_a_failure(self) -> None:
        np.savez(self.tmp / "one.npz", **{"a|verts": CUBE[None], "a|faces": CUBE_FACES})
        self.assertIn("nothing was tested", run("clash.py", self.tmp / "one.npz").stderr)


class Compass(Scratch):
    def people(self, name: str, rows: list[dict]) -> Path:
        path = self.tmp / f"{name}.json"
        path.write_text(json.dumps(rows))
        return path

    def test_measurements_outside_the_references_are_named_and_the_rest_are_not(self) -> None:
        noise = np.random.default_rng(1)
        crowd = [{"name": f"real{k}", "neck / head": noise.normal(0.4, 0.03), "eye gap": noise.normal(1, 0.05)} for k in range(20)]
        done = run("compass.py", "--ref", self.people("refs", crowd), "--cand", self.people("mine", [{"name": "hero", "neck / head": 0.7, "eye gap": 1.0}]))
        self.assertRegex(done.stdout, r"too high neck / head")
        self.assertNotRegex(done.stdout, r"too (high|low) +eye gap")

    def test_pictures_with_a_foreign_tint_stand_out(self) -> None:
        noise = np.random.default_rng(2)
        refs = self.tmp / "refs"
        refs.mkdir()
        for k in range(10):
            picture = cv2.GaussianBlur(noise.integers(0, 255, (360, 640, 3), np.uint8), (0, 0), 3 + 0.3 * k)
            picture = cv2.normalize(picture, None, 0, 255, cv2.NORM_MINMAX)
            cv2.imwrite(str(refs / f"{k}.png"), picture)
        cv2.imwrite(str(self.tmp / "tinted.png"), (picture * [0.3, 0.6, 1.0]).astype(np.uint8))
        done = run("compass.py", "--ref", refs, "--cand", self.tmp / "tinted.png", "--unseal")
        self.assertRegex(done.stdout, r"too high tint middle blue-yellow", done.stderr)

    def test_a_handful_of_references_is_refused(self) -> None:
        few = self.people("few", [{"name": str(k), "a": k} for k in range(4)])
        self.assertIn("cannot describe a distribution", run("compass.py", "--ref", few, "--cand", few).stderr)


class Look(Scratch):
    def setUp(self) -> None:
        super().setUp()
        critic = self.tmp / "claude"
        critic.write_text(f"""#!{sys.executable}
import json, sys
content = json.loads(sys.stdin.read())["message"]["content"]
question = content[-1]["text"]
if "still open" in question:
    count = question.count("neck: too long")
    print(json.dumps({{"type": "result", "result": json.dumps({{"open": [{{"where": "neck", "what": f"{{count}} findings", "rounds": [1, 2]}}]}})}}))
    sys.exit()
defects = [{{"where": "neck", "what": "too long", "severity": 8}}] if "proportion in" in question else [{{"where": "sky", "what": "flat", "severity": 3}}]
if "first picture" in question: defects = [{{"where": "mouth", "what": f"{{len(content) - 1}} pictures", "severity": 9}}]
answer = "It holds {{together}}. " + json.dumps({{"ship": True, "score": 7, "defects": defects}})
print(json.dumps({{"type": "system"}}))
print(json.dumps({{"type": "result", "result": answer}}))
""")
        critic.chmod(0o755)
        self.path = f"{self.tmp}{os.pathsep}{os.environ['PATH']}"
        for name in ("shot", "pro"):
            cv2.imwrite(str(self.tmp / f"{name}.png"), np.full((90, 160, 3), 90, np.uint8) + np.uint8(name == "pro"))

    def look(self, *words: object) -> subprocess.CompletedProcess[str]:
        return run("look.py", self.tmp / "shot.png", *words, "--with", "claude", PATH=self.path, cwd=self.tmp)

    def test_faults_and_scores_are_carried_from_round_to_round(self) -> None:
        first, second = (self.look("--bar", self.tmp / "pro.png", "--match", self.tmp / "pro.png") for _ in range(2))
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertRegex(second.stdout, r"gate .*shot\.png: ready to show, 7/10\n  bar  .*pro\.png: ready to show, 7/10")
        self.assertIn("neck: 1 findings", first.stdout)
        self.assertIn("[named in round 1, 2] neck: 2 findings", second.stdout)
        self.assertIn("gate by round: 1: 7, 2: 7", second.stdout)
        rows = [json.loads(line) for line in (self.tmp / "looks.jsonl").read_text().splitlines()]
        self.assertIn("2 pictures", [row for row in rows if row["lens"] == "match"][0]["defects"][0]["what"])

    def test_the_gate_needs_a_bar_and_a_stale_render_is_exposed(self) -> None:
        self.assertIn("the gate needs --bar", self.look().stderr)
        self.assertNotIn("UNCHANGED", self.look("--lens", "shape").stdout)
        self.assertIn("UNCHANGED", self.look("--lens", "is the hat funny?").stdout)


if __name__ == "__main__":
    unittest.main()
