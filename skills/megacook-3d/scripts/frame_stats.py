#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

VIDEO_SUFFIXES = {".mp4", ".mkv", ".mov", ".webm", ".avi", ".m4v"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
LUMA_WEIGHTS = np.array([0.2126, 0.7152, 0.0722], dtype=np.float64)
NOISE_KERNEL = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], dtype=np.float64)
LAPLACIAN_KERNEL = np.array([[0, 1, 0], [1, -4, 1], [0, 1, 0]], dtype=np.float64)


def resize_to_width(frame: np.ndarray, width: int) -> np.ndarray:
    height, current_width = frame.shape[:2]
    if current_width <= width:
        return frame
    target_height = max(2, round(height * width / current_width))
    return np.asarray(Image.fromarray(frame).resize((width, target_height), Image.Resampling.LANCZOS))


def decode_video(video_path: Path, sample_fps: float, width: int) -> list[np.ndarray]:
    probe = json.loads(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "json", str(video_path)],
            text=True,
        )
    )["streams"][0]
    scaled_width = min(int(probe["width"]), width)
    scaled_height = max(2, round(int(probe["height"]) * scaled_width / int(probe["width"])) // 2 * 2)
    raw = subprocess.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(video_path),
            "-vf",
            f"fps={sample_fps},scale={scaled_width}:{scaled_height}:flags=area",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    frame_bytes = scaled_width * scaled_height * 3
    count = len(raw) // frame_bytes
    frames = np.frombuffer(raw[: count * frame_bytes], dtype=np.uint8).reshape((count, scaled_height, scaled_width, 3))
    return list(frames)


def load_frames(sources: list[Path], sample_fps: float, width: int) -> list[np.ndarray]:
    files: list[Path] = []
    for source in sources:
        files.extend(sorted(p for p in source.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES | VIDEO_SUFFIXES) if source.is_dir() else [source])
    frames: list[np.ndarray] = []
    for path in files:
        if path.suffix.lower() in VIDEO_SUFFIXES:
            frames.extend(decode_video(path, sample_fps, width))
        else:
            frames.append(resize_to_width(np.asarray(Image.open(path).convert("RGB")), width))
    if not frames:
        raise SystemExit(f"No frames found in {', '.join(str(s) for s in sources)}")
    return frames


def convolve_valid(channel: np.ndarray, kernel: np.ndarray) -> np.ndarray:
    height, width = channel.shape
    result = np.zeros((height - 2, width - 2), dtype=np.float64)
    for dy in range(3):
        for dx in range(3):
            result += kernel[dy, dx] * channel[dy : dy + height - 2, dx : dx + width - 2]
    return result


def block_std_mean(luma: np.ndarray, block: int) -> float:
    rows = luma.shape[0] // block * block
    cols = luma.shape[1] // block * block
    tiles = luma[:rows, :cols].reshape(rows // block, block, cols // block, block)
    return float(tiles.std(axis=(1, 3)).mean())


def frame_measures(frame: np.ndarray) -> tuple[np.ndarray, np.ndarray, float, float, float]:
    rgb = frame.astype(np.float64)
    luma = rgb @ LUMA_WEIGHTS
    channel_max = rgb.max(axis=2)
    saturation = np.where(channel_max > 0, (channel_max - rgb.min(axis=2)) / np.maximum(channel_max, 1e-9), 0.0)
    sharpness = float(convolve_valid(luma, LAPLACIAN_KERNEL).var())
    height, width = luma.shape
    noise_sigma = float(
        math.sqrt(math.pi / 2) * np.abs(convolve_valid(luma, NOISE_KERNEL)).sum() / (6 * (width - 2) * (height - 2))
    )
    return luma, saturation, sharpness, noise_sigma, block_std_mean(luma, 16)


def describe(frames: list[np.ndarray]) -> dict[str, float | int | list[float]]:
    measures = [frame_measures(frame) for frame in frames]
    luma = np.concatenate([m[0].ravel() for m in measures])
    saturation = np.concatenate([m[1].ravel() for m in measures])
    rgb_mean = np.mean([frame.reshape(-1, 3).mean(axis=0) for frame in frames], axis=0)
    percentiles = np.percentile(luma, [0.5, 1, 5, 50, 95, 99])
    return {
        "frames": len(frames),
        "shadow_floor_p0_5": round(float(percentiles[0]), 2),
        "luma_p1": round(float(percentiles[1]), 2),
        "luma_p5": round(float(percentiles[2]), 2),
        "luma_p50": round(float(percentiles[3]), 2),
        "luma_p95": round(float(percentiles[4]), 2),
        "luma_p99": round(float(percentiles[5]), 2),
        "clipped_black_pct": round(float((luma <= 2).mean() * 100), 3),
        "clipped_white_pct": round(float((luma >= 253).mean() * 100), 3),
        "saturation_mean": round(float(saturation.mean()), 4),
        "saturation_p95": round(float(np.percentile(saturation, 95)), 4),
        "local_contrast": round(float(np.mean([m[4] for m in measures])), 3),
        "sharpness_laplacian_var": round(float(np.mean([m[2] for m in measures])), 2),
        "noise_sigma": round(float(np.mean([m[3] for m in measures])), 3),
        "rgb_mean": [round(float(v), 2) for v in rgb_mean],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compare camera statistics of candidate frames or clips against reference footage."
    )
    parser.add_argument("--ref", type=Path, nargs="+", required=True, help="Reference images, clips or directories")
    parser.add_argument("--cand", type=Path, nargs="+", required=True, help="Candidate images, clips or directories")
    parser.add_argument("--fps", type=float, default=2.0, help="Frames sampled per second of video")
    parser.add_argument("--width", type=int, default=960, help="Analysis width; both sets are resized to it")
    parser.add_argument("-o", "--json-out", type=Path, help="Also write the report to this file")
    args = parser.parse_args()

    reference = describe(load_frames(args.ref, args.fps, args.width))
    candidate = describe(load_frames(args.cand, args.fps, args.width))
    delta = {
        key: [round(c - r, 2) for c, r in zip(candidate[key], reference[key])]
        if isinstance(candidate[key], list)
        else round(candidate[key] - reference[key], 4)
        for key in candidate
        if key != "frames"
    }
    report = {"reference": reference, "candidate": candidate, "delta_candidate_minus_reference": delta}
    text = json.dumps(report, indent=2)
    if args.json_out:
        args.json_out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
