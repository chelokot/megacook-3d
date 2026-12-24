from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "megacook-3d"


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


class Look(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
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
        for name, shade in (("shot", 90), ("pro", 91)):
            Image.new("RGB", (160, 90), (shade,) * 3).save(self.tmp / f"{name}.png")

    def look(self, *words: str) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, str(SKILL / "scripts" / "look.py"), "shot.png", *words, "--with", "claude"]
        return subprocess.run(command, capture_output=True, text=True, cwd=self.tmp, env={**os.environ, "PATH": f"{self.tmp}{os.pathsep}{os.environ['PATH']}"})

    def test_faults_and_scores_are_carried_from_round_to_round(self) -> None:
        first, second = (self.look("--bar", "pro.png", "--match", "pro.png") for _ in range(2))
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertRegex(second.stdout, r"gate shot\.png: ready to show, 7/10\n  bar  pro\.png: ready to show, 7/10")
        self.assertIn("neck: 1 findings", first.stdout)
        self.assertIn("[named in round 1, 2] neck: 2 findings", second.stdout)
        self.assertIn("gate by round: 1: 7, 2: 7", second.stdout)
        rows = [json.loads(line) for line in (self.tmp / "looks.jsonl").read_text().splitlines()]
        self.assertIn("2 pictures", [row for row in rows if row["lens"] == "match"][0]["defects"][0]["what"])

    def test_the_gate_needs_a_bar_and_a_stale_render_is_exposed(self) -> None:
        self.assertIn("the gate needs --bar", self.look().stderr)
        self.assertNotIn("UNCHANGED", self.look("--lens", "shape").stdout)
        self.assertIn("UNCHANGED", self.look("--lens", "is the hat funny?").stdout)


class Gap(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)
        for k in range(6):
            self.photo(f"real{k}", seed=k)

    def photo(self, name: str, seed: int, light: float = 120, colour: float = 1, count: int = 2) -> None:
        (self.tmp / name).mkdir()
        for k in range(count):
            dice = np.random.default_rng(100 * seed + k)
            shape = cv2.resize(dice.normal(0, 40, (12, 20, 3)).astype(np.float32), (640, 360), interpolation=cv2.INTER_CUBIC)
            grey = shape.mean(2, keepdims=True)
            picture = light + seed + grey + (shape - grey) * colour + dice.normal(0, 4, (360, 640, 1))
            Image.fromarray(picture.clip(0, 255).astype(np.uint8)).save(self.tmp / name / f"{k}.png")

    def gap(self, *words: str) -> subprocess.CompletedProcess[str]:
        command = [sys.executable, str(SKILL / "scripts" / "gap.py"), *words]
        return subprocess.run(command, capture_output=True, text=True, cwd=self.tmp, env={**os.environ, "PATH": f"{self.tmp}{os.pathsep}{os.environ['PATH']}"})

    def real(self, *words: str) -> str:
        run = self.gap("--real", *(f"real{k}" for k in range(6)), *words)
        self.assertEqual(run.returncode, 0, run.stderr)
        return run.stdout

    def fives(self, output: str) -> str:
        return output.split("THE FIVE")[1].split("from earlier fives")[0].split("Repair the cause")[0]

    def test_a_grey_and_a_dark_picture_are_caught_for_what_they_are(self) -> None:
        self.photo("grey", seed=2, colour=0.02)
        self.photo("dark", seed=2, light=40)
        self.assertRegex(self.fives(self.real("--ours", "grey")), r"\d\. colour/")
        self.assertRegex(self.fives(self.real("--ours", "dark")), r"\d\. tone/[^\n]*\n(?:.*\n)*?.*look at|\d\. tone/")

    def test_a_picture_like_the_real_ones_is_never_called_finished(self) -> None:
        self.photo("like", seed=2, count=3)
        self.assertIn("THIS IS NOT THE END", self.real("--ours", "like"))

    def test_one_fact_takes_one_place_and_an_unrepaired_five_comes_back(self) -> None:
        self.photo("dark", seed=2, light=40)
        first = self.real("--ours", "dark")
        self.assertIn("same fact:", first)
        mine = [{"file": f"real{k}", **{f"own/{n}": k for n in "abcde"}} for k in range(6)] + [{"file": "dark", **{f"own/{n}": 900 for n in "abcde"}}]
        (self.tmp / "mine.jsonl").write_text("\n".join(map(json.dumps, mine)))
        second = self.real("--ours", "dark", "--numbers", "mine.jsonl")
        self.assertEqual(len(re.findall(r"\d\. own/\w: yours 900, real 0 to 5", self.fives(second))), 5)
        self.assertRegex(second, r"from earlier fives, still or again outside:\n(?:  .*\n)*  tone/")

    def test_inside_any_family_is_fine(self) -> None:
        for k in range(6, 10):
            self.photo(f"cartoon{k}", seed=k, light=200, colour=3)
        self.photo("bright", seed=8, light=200, colour=3)
        outside = [int(re.search(r"yours is outside on (\d+)", self.real("--ours", "bright", *family)).group(1)) for family in ([], ["--family", "cartoon", *(f"cartoon{k}" for k in range(6, 10))])]
        self.assertLess(outside[1], outside[0] / 2)

    def test_blind_questions_are_asked_once_and_never_name_the_source(self) -> None:
        critic = self.tmp / "claude"
        critic.write_text(f"""#!{sys.executable}
import json, sys
text = sys.stdin.read()
open({str(self.tmp / "asked")!r}, "a").write(json.dumps("real1" in text or "ours" in text) + "\\n")
print(json.dumps({{"type": "result", "result": json.dumps({{"answers": {{"risk/drop": 3}}}})}}))
""")
        critic.chmod(0o755)
        self.photo("like", seed=2, count=3)
        (self.tmp / "questions.json").write_text(json.dumps({"risk/drop": "How deep is it?"}))
        for _ in range(2):
            self.assertIn("second layer, asked blind: outside on 0 of 1", self.real("--ours", "like", "--questions", "questions.json", "--with", "claude"))
        self.assertEqual((self.tmp / "asked").read_text().split(), ["false"] * 15)

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs ffmpeg")
    def test_a_camera_that_stands_still_and_a_missing_sound_event_are_found(self) -> None:
        ground = cv2.resize(np.random.default_rng(1).normal(120, 45, (60, 120, 3)).astype(np.float32), (1920, 960), interpolation=cv2.INTER_CUBIC)
        Image.fromarray(ground.clip(0, 255).astype(np.uint8)).save(self.tmp / "ground.png")
        for name, speed, clicks in [*((f"clip{k}.mkv", 6 + k, "0.6*random(1)*lt(mod(t,0.33),0.05)") for k in range(5)), ("frozen.mkv", 0, "0")]:
            walk = f"crop=640:360:x='mod(n*{speed},1200)':y=300"
            subprocess.run(["ffmpeg", "-v", "error", "-loop", "1", "-r", "30", "-t", "4", "-i", str(self.tmp / "ground.png"), "-f", "lavfi", "-i", f"aevalsrc='0.02*random(0)+{clicks}':s=48000:d=4", "-vf", walk, "-c:v", "ffv1", "-c:a", "pcm_s16le", str(self.tmp / name)], check=True)
        out = self.gap("--real", *(f"clip{k}.mkv" for k in range(5)), "--ours", "frozen.mkv", "--length", "3").stdout
        self.assertRegex(out, r"movement/(speed|still share)")
        self.assertRegex(out, r"sound/")

    def test_three_sources_are_no_spread(self) -> None:
        self.assertIn("fewer than 4 sources", self.gap("--real", "real0", "real1", "real2", "--ours", "real3").stderr)


if __name__ == "__main__":
    unittest.main()
