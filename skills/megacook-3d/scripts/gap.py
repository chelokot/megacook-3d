#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "numpy", "opencv-python-headless"]
# ///
"""The five most primitive things in which yours lies outside the real ones. Repair them, run again, get the next five.

  uv run gap.py --real real/*.mp4 --ours film.mp4
  uv run gap.py --real photos/* --family games games/* --family art art/* --ours face.png
  uv run gap.py --real real/*.mp4 --ours film.mp4 --numbers mine.jsonl --questions questions.json

Built in are the ridiculously simple numbers that an eye reads first: brightness, black, clipping, contrast, colour,
sharpness, lines, order and sameness of detail, movement of the camera, change in time, sound. Each is taken for every
frame of every source in the same way, and its low, middle and high values (p10, p50, p90) are compared.

--family     more kinds of good examples, each with a name. Inside any one of them is fine, outside all is a gap.
--numbers    your own metrics, the source of every later five: {"file": "film.mp4", "lines/fence": 12, ...} per line,
             several lines for several moments of one file.
--questions  second layer, what only eyes can count: {"risk/drop": "How many metres of air under the feet?", ...}.
             A model with empty context answers for all sources and is not told which is yours.

A source is a clip, a picture or a folder of pictures of one origin. Choose real ones with the light and the kind of
movement you are making. Every run is a round in gaps.jsonl, and earlier fives are checked again each time.
Needs ffmpeg for clips; the claude or codex CLI for questions.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import shutil
import statistics
import subprocess
import tempfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import cv2
import numpy as np

from look import ask_claude, ask_codex, jpeg, parsed

PICTURES = {".png", ".jpg", ".jpeg", ".webp"}
AREA, TILE, RATE, SOUND_RATE = 230400, 18, 30, 48000
QUESTIONNAIRE = "The picture shows {what}. Answer every question below with one number, from what is visible, the way you would for any other footage of this kind. Use the same ruler each time: metres, seconds, counts, shares from 0 to 1, or 0 to 10 where a question asks how much. Do not guess where the footage comes from and do not mention it. Use null only if the question cannot apply.\n\n{questions}\n\nFinish with exactly one JSON object: {{\"answers\": {{\"name of the question\": number, ...}}}}"


def tiles(a: np.ndarray) -> np.ndarray:
    return a.reshape(a.shape[0] // TILE, TILE, a.shape[1] // TILE, TILE).swapaxes(1, 2)


def likeness(a: np.ndarray, b: np.ndarray) -> float:
    return float(((a - a.mean()) * (b - b.mean())).mean() / max(a.std() * b.std(), 1e-6))


def picture_numbers(rgb: np.ndarray) -> dict[str, float]:
    red, green, blue = np.moveaxis(rgb.astype(np.float32), 2, 0)
    y = 0.2126 * red + 0.7152 * green + 0.0722 * blue
    colour = np.ptp(rgb, axis=2).astype(np.float32)
    dx, dy = cv2.Sobel(y, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(y, cv2.CV_32F, 0, 1) / 8
    slope, fine = cv2.magnitude(dx, dy), cv2.Laplacian(y, cv2.CV_32F)
    energy, busy, spread = tiles(slope**2).mean((2, 3)), tiles(slope).mean((2, 3)), tiles(y).std((2, 3))
    order = np.hypot(tiles(dx**2 - dy**2).mean((2, 3)), tiles(2 * dx * dy).mean((2, 3))) / (energy + 0.01)
    smooth = cv2.GaussianBlur(y, (0, 0), 1.2)
    quiet = tiles(cv2.magnitude(cv2.Sobel(smooth, cv2.CV_32F, 1, 0), cv2.Sobel(smooth, cv2.CV_32F, 0, 1)) / 8).mean((2, 3)) < 1.6
    small = cv2.resize(y, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    small_fine = cv2.Laplacian(small, cv2.CV_32F)
    side, rise = y.shape[1] // 6, y.shape[0] // 4
    lines = cv2.createLineSegmentDetector(cv2.LSD_REFINE_STD).detect(y.astype(np.uint8))[0]
    ends = lines.reshape(-1, 4) if lines is not None else np.zeros((1, 4))
    lengths = np.linalg.norm(ends[:, 2:] - ends[:, :2], axis=1)
    out = {f"tone/brightness {q}%": float(v) for q, v in zip((1, 5, 25, 50, 75, 95, 99), np.percentile(y, (1, 5, 25, 50, 75, 95, 99)))}
    out |= {
        "tone/black share": (y < 12).mean(),
        "tone/clipped share": (rgb.max(2) >= 250).mean(),
        "tone/contrast": y.std(),
        "tone/contrast inside small areas": spread.mean() / max(y.std(), 1),
        "tone/top against bottom": y[: y.shape[0] // 2].mean() - y[y.shape[0] // 2 :].mean(),
        "colour/strength": colour.mean(),
        "colour/saturation": (colour / np.maximum(rgb.max(2), 1)).mean(),
        "colour/colourless share": (colour < 5).mean(),
        "colour/vivid share": (colour > 80).mean(),
        "detail/sharpness": np.abs(fine).mean() / max(slope.mean(), 1e-3),
        "detail/edges": slope.mean(),
        "detail/far differences": np.abs(y[:, 8:] - y[:, :-8]).mean(),
        "detail/flat area share": (spread < 2).mean(),
        "detail/busy area share": (spread > 32).mean(),
        "detail/sides against centre": (slope[:, :side].mean() + slope[:, -side:].mean()) / max(2 * slope[rise:-rise, side:-side].mean(), 1e-3),
        "detail/unevenness": busy.std() / max(busy.mean(), 1e-3),
        "structure/long straight lines": (lengths > 80).sum(),
        "structure/share of straight lines": lengths[lengths > 40].sum() / max(lengths.sum(), 1),
        "structure/likeness of neighbouring detail": likeness(small_fine[:, 1:], small_fine[:, :-1]),
    }
    for band, low, high in (("shadows", 15, 65), ("midtones", 65, 175), ("lights", 175, 240)):
        mask = (y >= low) & (y < high)
        if mask.mean() > 0.025:
            out[f"colour/warmth of {band}"] = (red - blue)[mask].mean()
            out[f"colour/green of {band}"] = (green - (red + blue) / 2)[mask].mean()
            out[f"colour/strength in {band}"] = colour[mask].mean()
    if (busy > 4).sum() > 5:
        out["structure/disorder of directions"] = (order[busy > 4] < 0.25).mean()
    if quiet.mean() > 0.025:
        out["detail/noise in smooth areas"] = np.median(tiles(np.abs(smooth - y)).mean((2, 3))[quiet])
    layer = y
    scales = []
    for _ in range(4):
        base = cv2.pyrDown(layer)
        scales.append(np.abs(layer - cv2.pyrUp(base, dstsize=layer.shape[::-1])).mean())
        layer = base
    out |= {f"detail/scale {2**k}px against {2 ** (k + 1)}px": scales[k] / max(scales[k + 1], 1e-3) for k in range(3)}
    return {name: round(float(v), 5) for name, v in out.items()}


def movement_numbers(before: np.ndarray, now: np.ndarray) -> dict[str, float]:
    points = cv2.goodFeaturesToTrack(before, 220, 0.008, 12)
    if points is None or len(points) < 16 or cv2.absdiff(before, now).mean() > 70:
        return {}
    moved, found, error = cv2.calcOpticalFlowPyrLK(before, now, points, None, winSize=(19, 19), maxLevel=3)
    keep = (found[:, 0] == 1) & (error[:, 0] < 24)
    a, b = points[keep, 0], moved[keep, 0]
    if len(a) < 13:
        return {}
    rigid, _ = cv2.estimateAffinePartial2D(a, b, ransacReprojThreshold=3)
    if rigid is None:
        return {}
    speeds = np.linalg.norm(b - a, axis=1)
    centre = np.array(now.shape[::-1]) / 2
    return {
        "movement/speed": float(np.median(speeds)),
        "movement/still share": float(np.median(speeds) < 2),
        "movement/roll": abs(math.degrees(math.atan2(rigid[1, 0], rigid[0, 0]))),
        "movement/depth and life beyond one flat shift": float(np.median(np.linalg.norm(a @ rigid[:, :2].T + rigid[:, 2] - b, axis=1))),
        "movement/faster away from the centre": likeness(np.linalg.norm(a - centre, axis=1), speeds),
    }


def sound_numbers(path: Path, start: float, length: float) -> list[dict[str, float]]:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.2f}", "-t", f"{length}", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SOUND_RATE), "-f", "f32le", "-"], capture_output=True).stdout
    window = SOUND_RATE // 20
    wave = np.frombuffer(raw, np.float32)
    wave = wave[: len(wave) // window * window].reshape(-1, window)
    if len(wave) < 20 or np.abs(wave).max() < 1e-4:
        return []
    power = np.abs(np.fft.rfft(wave * np.hanning(window), axis=1)) ** 2 + 1e-12
    pitch = np.fft.rfftfreq(window, 1 / SOUND_RATE)
    level = 10 * np.log10((wave**2).mean(1) + 1e-10)
    rise = np.diff(level, prepend=level[0])
    whole = power.sum(1)
    average = 10 * math.log10((wave**2).mean() + 1e-10)
    onsets = float(((rise > 6) & (level > average - 6)).sum() / (len(wave) / 20))
    return [
        {
            "sound/level against its average": level[k] - average,
            "sound/rumble below 150 Hz": power[k, pitch < 150].sum() / whole[k],
            "sound/hiss above 4 kHz": power[k, pitch > 4000].sum() / whole[k],
            "sound/centre of pitch": math.log2(max((power[k] * pitch).sum() / whole[k], 1)),
            "sound/noisiness": float(np.exp(np.log(power[k]).mean()) / power[k].mean()),
            "sound/sudden starts per second": onsets,
        }
        for k in range(len(wave))
    ]


def clip_numbers(path: Path, size: tuple[int, int], takes: int, length: float) -> list[dict]:
    whole = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True, check=True).stdout)
    length = min(length, whole)
    takes = max(1, min(takes, int(whole // length)))
    width, height = size
    rows = []
    for k in range(takes):
        start = (whole - length) / takes * (k + 0.5) if takes > 1 else (whole - length) / 2
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{start:.2f}", "-t", f"{length}", "-i", str(path), "-an", "-vf", f"fps={RATE},scale={width}:{height}:force_original_aspect_ratio=increase:flags=area,crop={width}:{height}", "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        frames = np.frombuffer(raw, np.uint8).reshape(-1, height, width, 3)
        greys = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames]
        past = {}
        for i in range(1, len(frames)):
            row = movement_numbers(greys[i - 1], greys[i])
            if i % 6 == 0:
                now = picture_numbers(frames[i])
                if past and row:
                    row |= {f"change/{name} in 0.2 s": abs(now[key] - past[key]) for name, key in (("brightness", "tone/brightness 50%"), ("edges", "detail/edges"), ("colour", "colour/strength"))}
                past = now
                row |= now
            if row:
                rows.append({"second": round(start + i / RATE, 2), **row})
        rows += [{"second": round(start + i / 20, 2), **row} for i, row in enumerate(sound_numbers(path, start, length))]
    return rows


def measured(path: Path, size: tuple[int, int], takes: int, length: float) -> list[dict]:
    pictures = sorted(p for p in path.iterdir() if p.suffix.lower() in PICTURES) if path.is_dir() else [path]
    stamp = "".join(f"{p.resolve()}{p.stat().st_mtime_ns}" for p in pictures)
    kept = Path(".gap") / f"{hashlib.sha256(f'{stamp}{size}{takes}{length}{Path(__file__).read_text()}'.encode()).hexdigest()[:24]}.json"
    if kept.exists():
        return json.loads(kept.read_text())
    cv2.setNumThreads(1)
    if path.is_dir() or path.suffix.lower() in PICTURES:
        rows = []
        for picture in pictures:
            image = cv2.cvtColor(cv2.imread(str(picture)), cv2.COLOR_BGR2RGB)
            scale = max(size[0] / image.shape[1], size[1] / image.shape[0])
            image = cv2.resize(image, (math.ceil(image.shape[1] * scale), math.ceil(image.shape[0] * scale)), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
            left, top = (image.shape[1] - size[0]) // 2, (image.shape[0] - size[1]) // 2
            rows.append({"second": picture.name, **picture_numbers(np.ascontiguousarray(image[top : top + size[1], left : left + size[0]]))})
    else:
        rows = clip_numbers(path, size, takes, length)
    kept.parent.mkdir(exist_ok=True)
    kept.write_text(json.dumps(rows, default=float))
    return rows


def frame_size(ours: Path) -> tuple[int, int]:
    first = next(p for p in sorted(ours.iterdir()) if p.suffix.lower() in PICTURES) if ours.is_dir() else ours
    width, height = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", str(first)], capture_output=True, text=True, check=True).stdout.strip().split("x")[:2])
    scale = math.sqrt(AREA / (width * height))
    return round(width * scale / (2 * TILE)) * 2 * TILE, round(height * scale / (2 * TILE)) * 2 * TILE


def sheets(source: Path, takes: int, length: float, folder: Path) -> list[tuple[str, Path]]:
    if source.is_dir() or source.suffix.lower() in PICTURES:
        return [("one picture", p) for p in (sorted(source.iterdir()) if source.is_dir() else [source]) if p.suffix.lower() in PICTURES]
    whole = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(source)], capture_output=True, text=True, check=True).stdout)
    length = min(length, whole)
    takes = max(1, min(takes, int(whole // length)))
    out = []
    for k in range(takes):
        sheet = folder / f"{hashlib.sha256(str(source.resolve()).encode()).hexdigest()[:12]}_{k}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{(whole - length) / takes * (k + 0.5):.2f}", "-t", f"{length}", "-i", str(source), "-vf", f"fps={12 / length},scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2,tile=3x4", "-frames:v", "1", "-q:v", "2", str(sheet)], check=True)
        out.append((f"12 moments of {length:.0f} seconds of one continuous clip, in time order, row by row", sheet))
    return out


def answered(sources: list[Path], questions: dict[str, str], tool: str, model: str | None, takes: int, length: float) -> list[dict]:
    ask = dict(claude=ask_claude, codex=ask_codex)[tool]
    log = Path("answers.jsonl")
    known = {row["key"]: row["answers"] for row in map(json.loads, log.read_text().splitlines())} if log.exists() else {}
    with tempfile.TemporaryDirectory() as folder:
        jobs = [(source, what, jpeg(sheet)) for source in sources for what, sheet in sheets(source, takes, length, Path(folder))]
    listed = "\n".join(f"{name}: {question}" for name, question in questions.items())
    prompts = [QUESTIONNAIRE.format(what=what, questions=listed) for _, what, _ in jobs]
    keys = [hashlib.sha256(picture + text.encode() + f"{tool}{model}".encode()).hexdigest() for (_, _, picture), text in zip(jobs, prompts)]
    fresh = [k for k, key in enumerate(keys) if key not in known]
    with ThreadPoolExecutor(8) as pool:
        for k, answer in zip(fresh, pool.map(lambda k: parsed(ask(prompts[k], [jobs[k][2]], model), "answers")["answers"], fresh)):
            known[keys[k]] = answer
            with log.open("a") as book:
                book.write(json.dumps({"key": keys[k], "file": jobs[k][0].name, "answers": answer}, ensure_ascii=False) + "\n")
    return [{"file": job[0].name, **known[key]} for job, key in zip(jobs, keys)]


def columns(rows: list[dict]) -> dict[str, list[float]]:
    out = defaultdict(list)
    for row in rows:
        for name, value in row.items():
            if name not in ("file", "second") and value is not None and math.isfinite(value):
                out[name].append(float(value))
    return out


def profile(rows: list[dict]) -> dict[str, float]:
    out = {}
    for name, values in columns(rows).items():
        if name == "movement/still share":
            out[name] = statistics.mean(values)
        elif len(values) < 12 or len(set(values)) == 1:
            out[name] = statistics.median(values)
        else:
            out |= {f"{name} (p{q})": float(np.percentile(values, q)) for q in (10, 50, 90)}
    return out


def wobble(sources: list[list[dict]]) -> dict[str, float]:
    spreads = defaultdict(list)
    for rows in sources:
        for name, values in columns(rows).items():
            spreads[name].append(statistics.pstdev(values))
    return {name: max(statistics.median(values) / 4, 0.01 if name.endswith("share") else 0) for name, values in spreads.items()}


def beyond(value: float, others: list[float], visible: float = 0) -> float:
    ruler = max(statistics.pstdev(others), visible, abs(statistics.median(others)) * 0.05, 1e-6)
    return max(min(others) - value, value - max(others), 0) / ruler


def compare(ours: dict[str, float], families: dict[str, list[dict[str, float]]], visible: dict[str, float]) -> list[dict]:
    found = []
    for name, value in ours.items():
        known = {family: [p[name] for p in members if name in p] for family, members in families.items()}
        known = {family: values for family, values in known.items() if len(values) >= 4}
        if known:
            distance, nearest = min((beyond(value, values, visible.get(base(name), 0)), family) for family, values in known.items())
            values = sorted(known[nearest])
            found.append({"name": name, "distance": distance, "ours": value, "low": values[0], "middle": statistics.median(values), "high": values[-1], "family": nearest})
    return sorted(found, key=lambda gap: -gap["distance"])


def base(name: str) -> str:
    return name.split(" (p")[0]


def same_fact(rows: list[dict]) -> dict[tuple[str, str], bool]:
    names = sorted({n for row in rows for n in row if n not in ("file", "second")})
    table = np.array([[row.get(n, np.nan) for n in names] for row in rows if "tone/contrast" in row], dtype=float)
    kin = {}
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            both = ~np.isnan(table[:, i]) & ~np.isnan(table[:, j]) if len(table) else np.zeros(0, bool)
            kin[a, b] = a == b or bool(both.sum() > 8 and abs(likeness(table[both, i], table[both, j])) > 0.75)
    return kin


def five(gaps: list[dict], kin: dict[tuple[str, str], bool]) -> list[tuple[dict, list[str]]]:
    chosen = []
    for gap in gaps:
        if gap["distance"] == 0:
            break
        relative = next((item for item in chosen if base(item[0]["name"]) == base(gap["name"]) or kin.get((base(item[0]["name"]), base(gap["name"])))), None)
        if relative:
            relative[1].append(gap["name"])
        elif len(chosen) < 5:
            chosen.append((gap, []))
    return chosen


def moments(gap: dict, rows: list[dict]) -> str:
    seen = [row for row in rows if base(gap["name"]) in row and "second" in row]
    if len(seen) < 4:
        return ""
    worst = []
    for row in sorted(seen, key=lambda row: abs(row[base(gap["name"])] - gap["middle"]), reverse=True):
        if all(isinstance(row["second"], str) or abs(row["second"] - w) > 1 for w in worst):
            worst.append(row["second"])
        if len(worst) == 3:
            break
    return f"\n       look at {', '.join(w if isinstance(w, str) else f'{w:.1f} s' for w in worst)}"


def show(gap: dict) -> str:
    return f"{gap['name']}: yours {gap['ours']:.3g}, {gap['family']} {gap['low']:.3g} to {gap['high']:.3g}, middle {gap['middle']:.3g}  ({gap['distance']:.1f} spreads out)"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--real", nargs="+", type=Path, required=True, help="real examples, each of another origin, as many as make sense")
    parser.add_argument("--family", nargs="+", action="append", default=[], metavar="NAME FILE", help="another kind of good examples")
    parser.add_argument("--ours", type=Path, required=True)
    parser.add_argument("--numbers", type=Path)
    parser.add_argument("--questions", type=Path)
    parser.add_argument("--takes", type=int, default=5, help="takes per clip, spread over its length")
    parser.add_argument("--length", type=float, default=10, help="seconds per take")
    parser.add_argument("--with", dest="tool", choices=["claude", "codex"], default="claude" if shutil.which("claude") else "codex")
    parser.add_argument("--model")
    args = parser.parse_args()
    groups = {"real": args.real} | {name: [Path(f) for f in files] for name, *files in args.family}
    if small := [name for name, files in groups.items() if len(files) < 4]:
        parser.error(f"fewer than 4 sources have no spread: {', '.join(small)}")
    sources = [args.ours, *(f for files in groups.values() for f in files)]
    if len({f.name for f in sources}) < len(sources):
        parser.error("every source needs a name of its own")
    size = frame_size(args.ours)
    with ProcessPoolExecutor(4) as pool:
        frames = dict(zip((f.name for f in sources), pool.map(measured, sources, *([v] * len(sources) for v in (size, args.takes, args.length)))))
    own = [json.loads(line) for line in args.numbers.read_text().splitlines() if line.strip()] if args.numbers else []
    simple = {f.name: profile(frames[f.name]) | profile([r for r in own if r["file"] == f.name]) for f in sources}
    ours = args.ours.name
    visible = wobble([frames[f.name] for f in args.real])
    gaps = compare(simple[ours], {name: [simple[f.name] for f in files] for name, files in groups.items()}, visible)
    chosen = five(gaps, same_fact([row for f in sources for row in frames[f.name]]))
    out = [gap for gap in gaps if gap["distance"] > 0]
    log = Path("gaps.jsonl")
    past = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    print(f"round {len(past) + 1}: {', '.join(f'{len(files)} {name}' for name, files in groups.items())}; {len(gaps)} numbers, {len(set(columns(own)))} of your own metrics among them")
    if len(args.real) < 7:
        print("few real sources: what is outside may be only their habit. Find more.")
    print(f"yours is outside on {len(out)}.", end=" ")
    usual = [sum(gap["distance"] > 0 for gap in compare(simple[f.name], {"real": [simple[g.name] for g in args.real if g != f]}, visible)) for f in args.real]
    print(f"A real one against the other real ones: {min(usual)} to {max(usual)}, usually {statistics.median(usual):.0f}.")
    for name, files in groups.items() if len(groups) > 1 else ():
        print(f"  against {name} alone: outside on {sum(gap['distance'] > 0 for gap in compare(simple[ours], {name: [simple[f.name] for f in files]}, visible))}")
    print("\nTHE FIVE")
    for number, (gap, kindred) in enumerate(chosen, 1):
        print(f"  {number}. {show(gap)}" + (f"\n       same fact: {', '.join(kindred[:6])}" if kindred else "") + moments(gap, frames[ours]))
    earlier = {name for row in past for name in row["five"]} - {gap["name"] for gap, _ in chosen}
    if lost := [gap for gap in gaps if gap["name"] in earlier and gap["distance"] > 0]:
        print("\nfrom earlier fives, still or again outside:")
        print("\n".join(f"  {show(gap)}" for gap in lost))
    if past:
        print("\noutside by round: " + ", ".join(f"{row['outside']} of {row['numbers']}" for row in past) + f", now {len(out)} of {len(gaps)}")
    with log.open("a") as book:
        book.write(json.dumps({"ours": ours, "numbers": len(gaps), "outside": len(out), "five": [gap["name"] for gap, _ in chosen]}) + "\n")
    if args.questions:
        replies = answered(sources, json.loads(args.questions.read_text()), args.tool, args.model, args.takes, args.length)
        asked = {f.name: {name: statistics.median(v) for name, v in columns([r for r in replies if r["file"] == f.name]).items()} for f in sources}
        second = compare(asked[ours], {name: [asked[f.name] for f in files] for name, files in groups.items()}, {})
        print(f"\nsecond layer, asked blind: outside on {sum(gap['distance'] > 0 for gap in second)} of {len(second)}")
        print("\n".join(f"  {show(gap)}" for gap in second[:10] if gap["distance"] > 0))
    if len(out) > statistics.median(usual):
        print("\nRepair the cause of all five in the scene, the light, the material or the movement, not by painting over in the grade. Then run again on a fresh render.")
    else:
        print("\nAs near to the norm as a real one, by these numbers. THIS IS NOT THE END: these numbers are used up. Put yours beside the real ones, ask what still gives it away, invent new simple metrics for that, and bring the next five through --numbers.")


if __name__ == "__main__":
    main()
