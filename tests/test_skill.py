from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
