from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO_ROOT / "skills" / "megacook-3d"
SKILL_MD = SKILL_DIR / "SKILL.md"
CONTACT_SHEET = SKILL_DIR / "scripts" / "contact_sheet.py"
VIDEO_POPS = SKILL_DIR / "scripts" / "video_pops.py"
FRAME_STATS = SKILL_DIR / "scripts" / "frame_stats.py"


class TestSkillSpec(unittest.TestCase):
    def test_frontmatter_and_version_match(self) -> None:
        text = SKILL_MD.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
        self.assertIsNotNone(match, "SKILL.md must begin with YAML frontmatter")
        fm = match.group(1)

        name_match = re.search(r"^name:\s*([a-z0-9-]+)\s*$", fm, flags=re.MULTILINE)
        self.assertIsNotNone(name_match)
        name = name_match.group(1)
        self.assertEqual(name, SKILL_DIR.name)
        self.assertLessEqual(len(name), 64)
        self.assertFalse(name.startswith("-") or name.endswith("-"))

        version_file = (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertIn(f'version: "{version_file}"', fm)

        self.assertIn("description:", fm)
        self.assertLessEqual(len(text.splitlines()), 180, "Keep SKILL.md lean via progressive disclosure")

    def test_all_relative_links_exist(self) -> None:
        text = SKILL_MD.read_text(encoding="utf-8")
        links = re.findall(r"\[[^\]]+\]\((\./[^)]+)\)", text)
        self.assertGreaterEqual(len(links), 6)
        for rel in links:
            target = (SKILL_DIR / rel).resolve()
            self.assertTrue(target.exists(), f"Broken link in SKILL.md: {rel}")


class TestContactSheetScript(unittest.TestCase):
    def test_zoom_notan_blind_and_clipped_stats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            tmp = Path(tmp_str)
            img_a = tmp / "a.png"
            img_b = tmp / "b.png"

            arr_a = np.full((120, 160, 3), 90, dtype=np.uint8)
            arr_a[0:10, 0:10] = 0
            Image.fromarray(arr_a, mode="RGB").save(img_a)

            arr_b = np.full((120, 160, 3), 180, dtype=np.uint8)
            arr_b[0:20, 0:20] = 255
            Image.fromarray(arr_b, mode="RGB").save(img_b)

            out_sheet = tmp / "sheet.png"
            key_json = tmp / "key.json"
            stats_json = tmp / "stats.json"

            cmd = [
                sys.executable,
                str(CONTACT_SHEET),
                f"before={img_a}",
                f"after={img_b}",
                "--zoom",
                "0.0,0.0,0.5,0.5",
                "--notan",
                "--notan-levels",
                "4",
                "--blind",
                "--seed",
                "7",
                "--key-out",
                str(key_json),
                "--stats-out",
                str(stats_json),
                "-o",
                str(out_sheet),
            ]
            res = subprocess.run(cmd, check=True, capture_output=True, text=True)
            data = json.loads(res.stdout)
            self.assertTrue(out_sheet.exists())
            self.assertTrue(key_json.exists())
            self.assertTrue(stats_json.exists())
            self.assertTrue(data["blind"])

            key = json.loads(key_json.read_text(encoding="utf-8"))
            self.assertEqual(set(key.keys()), {"A", "B"})
            self.assertEqual({v["original_label"] for v in key.values()}, {"before", "after"})

            by_src = {Path(t["source"]).name: t for t in data["tiles"]}
            self.assertGreater(by_src["a.png"]["pure_black_pct"], 0.4)
            self.assertGreater(by_src["b.png"]["pure_white_pct"], 1.5)


class TestFrameStatsScript(unittest.TestCase):
    def test_detects_overexposed_soft_noiseless_candidate(self) -> None:
        rng = np.random.default_rng(3)
        with tempfile.TemporaryDirectory() as tmp_str:
            tmp = Path(tmp_str)
            ref_dir = tmp / "ref"
            cand_dir = tmp / "cand"
            ref_dir.mkdir()
            cand_dir.mkdir()
            gradient = np.tile(np.linspace(0, 1, 160), (120, 1))
            for idx in range(3):
                edges = ((np.arange(160) // 8 + idx) % 2 * 60)[None, :].repeat(120, axis=0)
                ref = np.clip(15 + gradient * 150 + edges + rng.normal(0, 6, (120, 160)), 0, 255)
                cand = np.clip(120 + gradient * 150, 0, 255)
                Image.fromarray(np.stack([ref] * 3, axis=2).astype(np.uint8), mode="RGB").save(ref_dir / f"{idx}.png")
                Image.fromarray(np.stack([cand] * 3, axis=2).astype(np.uint8), mode="RGB").save(cand_dir / f"{idx}.png")

            res = subprocess.run(
                [sys.executable, str(FRAME_STATS), "--ref", str(ref_dir), "--cand", str(cand_dir), "--width", "160"],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(res.stdout)
            delta = report["delta_candidate_minus_reference"]
            self.assertEqual(report["reference"]["frames"], 3)
            self.assertGreater(delta["luma_p50"], 20)
            self.assertGreater(delta["shadow_floor_p0_5"], 50)
            self.assertGreater(delta["clipped_white_pct"], 5)
            self.assertLess(delta["sharpness_laplacian_var"], 0)
            self.assertLess(delta["noise_sigma"], -2)


class TestVideoPopsScript(unittest.TestCase):
    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe required")
    def test_detects_injected_black_frame_and_brightness_pop(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            tmp = Path(tmp_str)
            frames_dir = tmp / "frames"
            frames_dir.mkdir()

            total_frames = 30
            for idx in range(total_frames):
                base_val = 70 + idx
                arr = np.full((72, 96, 3), base_val, dtype=np.uint8)
                if idx == 10:
                    arr[:, :] = 0
                elif idx >= 20:
                    arr[:, :] = min(255, base_val + 45)
                Image.fromarray(arr, mode="RGB").save(frames_dir / f"f{idx:04d}.png")

            clip = tmp / "synthetic.mkv"
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-y",
                    "-framerate",
                    "10",
                    "-i",
                    str(frames_dir / "f%04d.png"),
                    "-c:v",
                    "ffv1",
                    str(clip),
                ],
                check=True,
            )

            sheet = tmp / "dense.png"
            dump_dir = tmp / "anomalies"
            res = subprocess.run(
                [
                    sys.executable,
                    str(VIDEO_POPS),
                    str(clip),
                    "--scale-width",
                    "96",
                    "--sheet-out",
                    str(sheet),
                    "--sheet-interval",
                    "1.0",
                    "--dump-dir",
                    str(dump_dir),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            report = json.loads(res.stdout)
            self.assertEqual(report["frame_count"], total_frames)
            self.assertTrue(sheet.exists())

            kinds_by_frame = {(a["kind"], a["frame_index"]) for a in report["anomalies"]}
            self.assertIn(("black_frame", 10), kinds_by_frame)
            self.assertIn(("brightness_pop", 20), kinds_by_frame)
            self.assertGreaterEqual(len(report.get("dumped_frames", [])), 2)


if __name__ == "__main__":
    unittest.main()
