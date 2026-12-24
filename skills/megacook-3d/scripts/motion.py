#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Finds motion a viewer would call broken, in the finished clip, without knowing what is in it.

For every clip: a heat map of where the picture jerks, strips of consecutive frames at the worst spots
(look at them: a contact sheet of sparse frames cannot show trembling), and whole-frame pops, black and
repeated frames. Hand the sheet to look.py --lens motion. Give --ref with real or approved footage to see what amount of unrest is normal.
"""
from __future__ import annotations

import argparse
import json
from collections import deque
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

CELL = 8
STRIP = 8
TILE = 260


def frames(path: Path, width: int):
    video = cv2.VideoCapture(str(path))
    if not video.isOpened():
        raise SystemExit(f"cannot open {path}")
    while True:
        ok, picture = video.read()
        if not ok:
            return
        height = round(picture.shape[0] * width / picture.shape[1] / CELL) * CELL
        yield cv2.resize(picture, (width, height), interpolation=cv2.INTER_AREA)


def soft(field: np.ndarray) -> np.ndarray:
    return cv2.GaussianBlur(field, (0, 0), CELL * 0.75)


def jerk_cells(before: np.ndarray, now: np.ndarray, after: np.ndarray, flow, grid: np.ndarray) -> tuple[np.ndarray, float]:
    ways = [flow.calc(now, other, None) for other in (before, after)]
    misses = [np.abs(soft(cv2.remap(other, grid + way, None, cv2.INTER_LINEAR).astype(np.float32) - now)) for other, way in zip((before, after), ways)]
    lost = sum(misses)
    detail = soft(np.hypot(cv2.Sobel(now, cv2.CV_32F, 1, 0), cv2.Sobel(now, cv2.CV_32F, 0, 1)))
    trust = np.exp(-((lost / 4) ** 2)) * np.clip((detail - 12) / 30, 0, 1)
    bend = sum(ways)
    bend = bend - np.median(bend[::4, ::4], axis=(0, 1))
    jerk = np.hypot(soft(bend[..., 0]), soft(bend[..., 1])) * trust
    edge = 3 * CELL
    jerk[:edge] = jerk[-edge:] = jerk[:, :edge] = jerk[:, -edge:] = 0
    return jerk[CELL // 2 :: CELL, CELL // 2 :: CELL], float(misses[1].mean())


def scan(path: Path, width: int) -> dict:
    cv2.setNumThreads(1)
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    window: deque[np.ndarray] = deque(maxlen=3)
    jerks, light, change, miss, middle = [], [], [], [0.0], None
    for index, picture in enumerate(frames(path, width)):
        grey = cv2.cvtColor(picture, cv2.COLOR_BGR2GRAY)
        if index == 0:
            grid = np.stack(np.meshgrid(np.arange(grey.shape[1]), np.arange(grey.shape[0])), 2).astype(np.float32)
        light.append(float(grey.mean()))
        if window:
            change.append(float(cv2.absdiff(grey, window[-1]).mean()))
        window.append(grey)
        if len(window) == 3:
            cells, unmatched = jerk_cells(*window, flow, grid)
            jerks.append(cells)
            miss.append(unmatched)
        if index % 40 == 20 or middle is None:
            middle = picture
    if len(jerks) < 5:
        raise SystemExit(f"{path}: {len(light)} frames are too few to judge motion")
    cuts, events = frame_events(np.array(light), np.array(change), np.array(miss))
    jerk = np.array(jerks)
    for cut in cuts:
        jerk[max(0, cut - 2) : cut + 1] = 0
    return dict(path=path, frames=len(light), jerk=jerk, cuts=cuts, events=events, picture=middle)


def frame_events(light: np.ndarray, change: np.ndarray, miss: np.ndarray) -> tuple[list[int], dict[str, list[int]]]:
    usual = np.array([np.median(miss[max(0, k - 8) : k + 9]) for k in range(len(miss))])
    leap = miss > np.maximum(4 * usual, 1.5)
    back = np.abs(light[2:] - light[:-2])
    step = np.abs(np.diff(light))
    flash = np.zeros(len(change), bool)
    flash[:-1] = (step[:-1] > 5) & (step[1:] > 5) & (back < 0.4 * np.minimum(step[:-1], step[1:]))
    drift = np.array([np.median(step[max(0, k - 8) : k + 9]) for k in range(len(step))])
    pop = (step > np.maximum(6 * drift, 4)) & ~leap & ~flash
    still = np.zeros(len(change), bool)
    still[1:-1] = (change[1:-1] < 0.15 * np.minimum(change[:-2], change[2:])) & (np.minimum(change[:-2], change[2:]) > 0.4)
    at = lambda mask: (np.flatnonzero(mask) + 1).tolist()
    return at(leap & ~flash), {"flash": at(flash), "brightness pop": at(pop), "repeated frame": at(still), "black frame": np.flatnonzero(light < 2).tolist()}


def worst_spots(jerk: np.ndarray, count: int) -> list[tuple[int, int, int, float]]:
    energy = np.array([cv2.GaussianBlur(j.astype(np.float32), (0, 0), 1.5) for j in jerk]) ** 2
    ends = np.cumsum(np.concatenate([np.zeros((1, *energy.shape[1:])), energy]), axis=0)
    span = min(STRIP, len(energy))
    mean = (ends[span:] - ends[:-span]) / span
    spots = []
    for _ in range(count):
        start, y, x = np.unravel_index(mean.argmax(), mean.shape)
        if mean[start, y, x] < 0.04:
            break
        spots.append((int(start), int(y), int(x), float(np.sqrt(mean[start, y, x]))))
        mean[max(0, start - 2 * STRIP) : start + 2 * STRIP, max(0, y - 6) : y + 7, max(0, x - 6) : x + 7] = 0
    return spots


def strip(path: Path, start: int, y: int, x: int, width: int) -> np.ndarray:
    video = cv2.VideoCapture(str(path))
    tiles, index = [], 0
    while len(tiles) < STRIP and video.grab():
        if index >= start + 1:
            _, picture = video.retrieve()
            scale = picture.shape[1] / width
            half = int(9 * CELL * scale)
            cy, cx = int((y + 0.5) * CELL * scale), int((x + 0.5) * CELL * scale)
            cy, cx = np.clip(cy, half, max(half, picture.shape[0] - half)), np.clip(cx, half, max(half, picture.shape[1] - half))
            tile = cv2.resize(picture[max(0, cy - half) : cy + half, max(0, cx - half) : cx + half], (TILE, TILE), interpolation=cv2.INTER_CUBIC)
            cv2.line(tile, (TILE // 2, 0), (TILE // 2, 12), (0, 255, 255), 1)
            cv2.line(tile, (0, TILE // 2), (12, TILE // 2), (0, 255, 255), 1)
            tiles.append(cv2.putText(tile, str(index), (6, TILE - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2))
        index += 1
    tiles += [np.zeros((TILE, TILE, 3), np.uint8)] * (STRIP - len(tiles))
    return np.hstack(tiles)


def heat(result: dict) -> np.ndarray:
    restless = np.sqrt((result["jerk"] ** 2).mean(0))
    picture = result["picture"]
    paint = cv2.resize(np.clip(restless / 2, 0, 1).astype(np.float32), picture.shape[1::-1])[..., None]
    return (picture * 0.6 * (1 - paint) + paint * np.array([20, 40, 255])).astype(np.uint8)


def level(result: dict) -> float:
    return float(np.percentile(np.sqrt((result["jerk"] ** 2).mean(0)), 99))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("clips", nargs="+", type=Path)
    parser.add_argument("-o", "--out", type=Path, required=True, help="directory for <clip>.motion.png")
    parser.add_argument("--ref", nargs="*", type=Path, default=[], help="clips with motion you trust")
    parser.add_argument("--spots", type=int, default=4, help="strips per clip")
    parser.add_argument("--width", type=int, default=640, help="width at which motion is measured")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(args.jobs) as pool:
        results = list(pool.map(scan, args.clips + args.ref, [args.width] * len(args.clips + args.ref)))
    trusted = [level(r) for r in results[len(args.clips) :]]
    for result in results[: len(args.clips)]:
        spots = worst_spots(result["jerk"], args.spots)
        rows = [strip(result["path"], start, y, x, args.width) for start, y, x, _ in spots]
        rows.insert(0, np.hstack([heat(result), result["picture"]]))
        wide = max(row.shape[1] for row in rows)
        target = args.out / f"{result['path'].stem}.motion.png"
        cv2.imwrite(str(target), np.vstack([cv2.copyMakeBorder(row, 0, 0, 0, wide - row.shape[1], cv2.BORDER_CONSTANT) for row in rows]))
        report = {
            "clip": str(result["path"]),
            "sheet": str(target.resolve()),
            "frames": result["frames"],
            "unrest_px_per_frame2": round(level(result), 3),
            "worst_spots": [{"frames": [start + 1, start + STRIP], "at_px": [x * CELL, y * CELL], "jerk_px": round(size, 2)} for start, y, x, size in spots],
            "cuts": result["cuts"][:20],
            **{name.replace(" ", "_"): [len(found), found[:12]] for name, found in result["events"].items() if found},
            "not_covered": f"parts smaller than about {CELL * 2} px at {args.width} px width, flat untextured surfaces, blurred areas, anything off screen, clipping",
        }
        if trusted:
            report["trusted_clips_unrest"] = [round(value, 3) for value in trusted]
        print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
