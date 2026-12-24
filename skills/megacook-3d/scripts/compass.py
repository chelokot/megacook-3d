#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Shows on which axes a candidate leaves the distribution of real references. A compass, never a gate.

  uv run compass.py --ref refs/ --cand render.png        pictures or clips; every file is one independent source
  uv run compass.py --ref people.json --cand mine.json   your own measurements: [{"name": .., "metric": value, ..}, ..]

Each reference is also tested against the others, because a real one fails some metrics too: a candidate with
as many outliers as a real reference is fine, one with fewer than all of them is overfitted. A third of the metrics stays
sealed: only their count is shown, so that nobody can tune towards them. When the open count falls while the
sealed count grows, the fix is cosmetic. --unseal opens them at a milestone.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

ENOUGH = 8
SIZE = (640, 360)
TILE = 40
CLIPS = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v"}
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}


def fit(picture: np.ndarray) -> np.ndarray:
    height, width = picture.shape[:2]
    scale = np.sqrt(SIZE[0] * SIZE[1] / (width * height))
    size = [max(TILE, round(side * scale / TILE) * TILE) for side in (width, height)]
    return cv2.resize(picture, size, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)


def pictures(path: Path, count: int) -> list[np.ndarray]:
    if path.suffix.lower() in PICTURES:
        return [fit(cv2.imread(str(path)))]
    video = cv2.VideoCapture(str(path))
    total = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
    chosen = set(np.linspace(0, max(total - 1, 0), count + 2).astype(int)[1:-1].tolist())
    found = []
    for index in range(total):
        if not video.grab():
            break
        if index in chosen:
            found.append(fit(video.retrieve()[1]))
    return found


def tiles(field: np.ndarray) -> np.ndarray:
    rows, columns = field.shape[0] // TILE, field.shape[1] // TILE
    return field[: rows * TILE, : columns * TILE].reshape(rows, TILE, columns, TILE).transpose(0, 2, 1, 3)


def correlation(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def measure(picture: np.ndarray) -> dict[str, float]:
    colour = picture.astype(np.float32)
    lab = cv2.cvtColor(colour / 255, cv2.COLOR_BGR2LAB)
    light, chroma = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    grey = cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY).astype(np.float32)
    dx, dy = cv2.Sobel(grey, cv2.CV_32F, 1, 0) / 8, cv2.Sobel(grey, cv2.CV_32F, 0, 1) / 8
    slope = np.hypot(dx, dy)
    layers = [grey] + [cv2.GaussianBlur(grey, (0, 0), s) for s in (1, 2, 4, 8, 16)]
    bands = [float((a - b).std()) for a, b in zip(layers, layers[1:])]
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    share = np.histogram(hue, 12, (0, 360), weights=chroma)[0]
    share = share / max(share.sum(), 1e-6)
    disorder = np.hypot(tiles(dx * dx - dy * dy).mean((2, 3)), tiles(2 * dx * dy).mean((2, 3))) / (tiles(slope**2).mean((2, 3)) + 0.01)
    busy = tiles(slope).mean((2, 3))
    fine = cv2.Laplacian(cv2.resize(grey, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA), cv2.CV_32F)
    spread = tiles(light).std((2, 3))
    shade, middle, bright = light < 30, (light >= 30) & (light < 70), light >= 70
    tint = lambda mask, k: float(lab[..., k][mask].mean()) if mask.mean() > 0.01 else np.nan
    side = picture.shape[1] // 6
    quiet = busy < np.percentile(busy, 20)
    return {
        "light median": float(np.median(light)),
        "light darkest 1%": float(np.percentile(light, 1)),
        "light brightest 1%": float(np.percentile(light, 99)),
        "contrast whole": float(light.std()),
        "contrast local / whole": float(spread.mean() / max(light.std(), 1e-3)),
        "contrast unevenness": float(spread.std() / max(spread.mean(), 1e-3)),
        "colour strength": float(chroma.mean()),
        "colour strongest 5%": float(np.percentile(chroma, 95)),
        "colour grey share": float((chroma < 4).mean()),
        "hue variety": float(-(share * np.log(share + 1e-9)).sum()),
        "hue largest share": float(share.max()),
        "tint shadows green-red": tint(shade, 1),
        "tint shadows blue-yellow": tint(shade, 2),
        "tint middle green-red": tint(middle, 1),
        "tint middle blue-yellow": tint(middle, 2),
        "tint lights blue-yellow": tint(bright, 2),
        "detail 1px / 4px": bands[0] / max(bands[2], 1e-3),
        "detail 2px / 8px": bands[1] / max(bands[3], 1e-3),
        "detail 4px / 16px": bands[2] / max(bands[4], 1e-3),
        "detail amount": float(slope.mean()),
        "detail emptiest tiles": float(np.percentile(busy, 10) / max(busy.mean(), 1e-3)),
        "detail sides / centre": float((slope[:, :side].mean() + slope[:, -side:].mean()) / 2 / max(slope[:, 2 * side : -2 * side].mean(), 1e-3)),
        "detail top / bottom": float(slope[: slope.shape[0] // 2].mean() / max(slope[slope.shape[0] // 2 :].mean(), 1e-3)),
        "structure disorder": float((disorder[busy > 2] < 0.25).mean()) if (busy > 2).any() else np.nan,
        "structure neighbours alike x": correlation(fine[:, 1:], fine[:, :-1]),
        "structure neighbours alike y": correlation(fine[1:], fine[:-1]),
        "structure upright and level edges": float(slope[(np.minimum(np.abs(dx), np.abs(dy)) < 0.12 * slope) & (slope > 6)].size / max((slope > 6).sum(), 1)),
        "grain in quiet areas": float(np.median(tiles(np.abs(layers[0] - layers[1])).mean((2, 3))[quiet])) if quiet.any() else np.nan,
        "edge hardness": float(np.percentile(slope, 99) / max(np.percentile(slope, 90), 1e-3)),
    }


def files(sources: list[Path]) -> list[Path]:
    return [f for s in sources for f in (sorted(p for p in s.iterdir() if p.suffix.lower() in CLIPS | PICTURES) if s.is_dir() else [s])]


def table(sources: list[Path], count: int) -> tuple[list[str], list[dict[str, float]]]:
    if sources[0].suffix == ".json":
        rows = [row for s in sources for row in json.loads(s.read_text())]
        return [row["name"] for row in rows], [{k: float(v) for k, v in row.items() if k != "name"} for row in rows]
    names, rows = [], []
    for path in files(sources):
        found = [measure(p) for p in pictures(path, count)]
        names.append(path.name)
        rows.append({k: float(np.nanmedian([f[k] for f in found])) if np.isfinite([f[k] for f in found]).any() else np.nan for k in found[0]})
    return names, rows


def outside(value: float, others: np.ndarray) -> float:
    others = others[np.isfinite(others)]
    if not np.isfinite(value) or len(others) < 3:
        return 0.0
    low, high = np.percentile(others, [5, 95])
    scale = max(np.subtract(*np.percentile(others, [75, 25])), 0.02 * abs(np.median(others)), 1e-6)
    return float(max(value - high, low - value, 0) / scale * (1 if value > high else -1))


def sealed(metric: str) -> bool:
    return hashlib.md5(metric.encode()).digest()[0] % 3 == 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ref", nargs="+", type=Path, required=True)
    parser.add_argument("--cand", nargs="+", type=Path, required=True)
    parser.add_argument("--frames", type=int, default=24, help="frames sampled from each clip")
    parser.add_argument("--limit", type=float, default=0.5, help="how far outside counts, in interquartile ranges")
    parser.add_argument("--unseal", action="store_true")
    args = parser.parse_args()
    names, refs = table(args.ref, args.frames)
    if len(refs) < ENOUGH:
        raise SystemExit(f"{len(refs)} references cannot describe a distribution; bring at least {ENOUGH} independent ones, better 15")
    metrics = [m for m in refs[0] if np.isfinite([r.get(m, np.nan) for r in refs]).sum() >= ENOUGH]
    values = {m: np.array([r.get(m, np.nan) for r in refs]) for m in metrics}
    usual = {m: np.mean([abs(outside(values[m][k], np.delete(values[m], k))) > args.limit for k in range(len(refs))]) for m in metrics}
    hidden = [m for m in metrics if sealed(m)] if len(metrics) >= 9 else []
    shown = [m for m in metrics if m not in hidden]
    count = lambda row, group, k=None: sum(abs(outside(row.get(m, np.nan), values[m] if k is None else np.delete(values[m], k))) > args.limit for m in group)
    real_open = sorted(count(r, shown, k) for k, r in enumerate(refs))
    real_sealed = sorted(count(r, hidden, k) for k, r in enumerate(refs))
    print(f"{len(refs)} references, {len(metrics)} metrics ({len(hidden)} sealed)")
    print(f"a real reference against the rest: {real_open[len(refs) // 2]} open outliers (from {real_open[0]} to {real_open[-1]}), {real_sealed[len(refs) // 2]} sealed (from {real_sealed[0]} to {real_sealed[-1]})")
    for name, row in zip(*table(args.cand, args.frames)):
        total, secret = count(row, shown), count(row, hidden)
        print(f"\n{name}: {total} open outliers of {len(shown)}, {secret} sealed of {len(hidden)}")
        if total < real_open[0]:
            print("  fewer outliers than any real reference has: tuned to the metrics, or the references are too varied to judge by")
        ranked = sorted(metrics if args.unseal else shown, key=lambda m: -abs(outside(row.get(m, np.nan), values[m])) * (1 - usual[m]))
        for m in ranked[:12]:
            far = outside(row.get(m, np.nan), values[m])
            if abs(far) <= args.limit:
                break
            low, middle, high = np.nanpercentile(values[m], [5, 50, 95])
            print(f"  {'too high' if far > 0 else 'too low ':8} {m:36} {row[m]:9.3f}   references {low:.3f} .. {middle:.3f} .. {high:.3f}   {abs(far):.1f} ranges outside")


if __name__ == "__main__":
    main()
