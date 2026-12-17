#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class FrameAnomaly:
    kind: str
    frame_index: int
    timestamp_sec: float
    value: float
    baseline: float


def probe_video(video_path: Path) -> tuple[int, int, float]:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-select_streams",
        "v:0",
        "-show_entries",
        "stream=width,height,r_frame_rate",
        "-of",
        "json",
        str(video_path),
    ]
    out = subprocess.check_output(cmd, text=True)
    stream = json.loads(out)["streams"][0]
    width = int(stream["width"])
    height = int(stream["height"])
    num, den = stream["r_frame_rate"].split("/")
    fps = float(num) / max(1.0, float(den))
    return width, height, fps


def decode_frames(video_path: Path, target_width: int) -> tuple[np.ndarray, float]:
    orig_w, orig_h, fps = probe_video(video_path)
    scale_w = min(orig_w, target_width)
    scale_h = max(2, int(round(orig_h * (scale_w / orig_w))) // 2 * 2)
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(video_path),
        "-vf",
        f"scale={scale_w}:{scale_h}:flags=area",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    raw = subprocess.check_output(cmd)
    frame_bytes = scale_w * scale_h * 3
    frame_count = len(raw) // frame_bytes
    frames = np.frombuffer(raw[: frame_count * frame_bytes], dtype=np.uint8).reshape(
        (frame_count, scale_h, scale_w, 3)
    )
    return frames, fps


def analyze_frames(
    frames: np.ndarray,
    fps: float,
    black_luma_threshold: float,
    pop_sigma: float,
    luma_jump_min: float,
    l1_spike_min: float,
) -> dict:
    rgb = frames.astype(np.float32)
    luma_frames = 0.2126 * rgb[:, :, :, 0] + 0.7152 * rgb[:, :, :, 1] + 0.0722 * rgb[:, :, :, 2]
    mean_luma = np.mean(luma_frames, axis=(1, 2))
    l1_diffs = np.mean(np.abs(np.diff(rgb, axis=0)), axis=(1, 2, 3)) if len(frames) > 1 else np.array([])
    luma_deltas = np.abs(np.diff(mean_luma)) if len(frames) > 1 else np.array([])

    anomalies: list[FrameAnomaly] = []

    for idx, val in enumerate(mean_luma):
        if float(val) <= black_luma_threshold:
            anomalies.append(
                FrameAnomaly(
                    kind="black_frame",
                    frame_index=idx,
                    timestamp_sec=round(idx / fps, 3),
                    value=round(float(val), 3),
                    baseline=black_luma_threshold,
                )
            )

    if len(luma_deltas) >= 3:
        med_luma_d = float(np.median(luma_deltas))
        mad_luma_d = float(np.median(np.abs(luma_deltas - med_luma_d))) * 1.4826
        luma_thresh = max(luma_jump_min, med_luma_d + pop_sigma * max(mad_luma_d, 0.25))
        for idx, val in enumerate(luma_deltas):
            if float(val) > luma_thresh:
                anomalies.append(
                    FrameAnomaly(
                        kind="brightness_pop",
                        frame_index=idx + 1,
                        timestamp_sec=round((idx + 1) / fps, 3),
                        value=round(float(val), 3),
                        baseline=round(med_luma_d, 3),
                    )
                )

    if len(l1_diffs) >= 3:
        med_l1 = float(np.median(l1_diffs))
        mad_l1 = float(np.median(np.abs(l1_diffs - med_l1))) * 1.4826
        l1_thresh = max(l1_spike_min, med_l1 + pop_sigma * max(mad_l1, 0.5))
        for idx, val in enumerate(l1_diffs):
            if float(val) > l1_thresh:
                anomalies.append(
                    FrameAnomaly(
                        kind="l1_spike",
                        frame_index=idx + 1,
                        timestamp_sec=round((idx + 1) / fps, 3),
                        value=round(float(val), 3),
                        baseline=round(med_l1, 3),
                    )
                )

    cadence_cv = 0.0
    if len(l1_diffs) >= 5:
        active = l1_diffs[l1_diffs > 0.5]
        if len(active) >= 5:
            p90 = float(np.percentile(active, 90))
            trimmed = active[active <= p90]
            if len(trimmed) >= 3 and float(np.mean(trimmed)) > 0.0:
                cadence_cv = float(np.std(trimmed) / np.mean(trimmed))

    return {
        "frame_count": int(len(frames)),
        "fps": round(fps, 3),
        "duration_sec": round(len(frames) / fps, 3),
        "mean_luma_min": round(float(np.min(mean_luma)), 3) if len(mean_luma) else 0.0,
        "mean_luma_max": round(float(np.max(mean_luma)), 3) if len(mean_luma) else 0.0,
        "l1_median": round(float(np.median(l1_diffs)), 3) if len(l1_diffs) else 0.0,
        "l1_max": round(float(np.max(l1_diffs)), 3) if len(l1_diffs) else 0.0,
        "luma_delta_max": round(float(np.max(luma_deltas)), 3) if len(luma_deltas) else 0.0,
        "motion_cadence_cv": round(cadence_cv, 3),
        "anomaly_count": len(anomalies),
        "anomalies": [asdict(a) for a in anomalies],
    }


def save_dense_sheet(frames: np.ndarray, fps: float, interval_sec: float, out_path: Path, cols: int = 5) -> None:
    step = max(1, int(round(interval_sec * fps)))
    indices = list(range(0, len(frames), step))
    if indices[-1] != len(frames) - 1:
        indices.append(len(frames) - 1)

    tile_h, tile_w = frames.shape[1], frames.shape[2]
    pad = 8
    header_h = 22
    rows = math.ceil(len(indices) / cols)
    canvas = Image.new(
        "RGB",
        (pad + cols * (tile_w + pad), pad + rows * (tile_h + header_h + pad)),
        (12, 12, 15),
    )
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    for pos, frame_idx in enumerate(indices):
        r = pos // cols
        c = pos % cols
        x = pad + c * (tile_w + pad)
        y = pad + r * (tile_h + header_h + pad)
        draw.text((x + 4, y + 4), f"f{frame_idx} ({frame_idx / fps:.2f}s)", fill=(230, 230, 235), font=font)
        canvas.paste(Image.fromarray(frames[frame_idx], mode="RGB"), (x, y + header_h))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path)


def dump_anomaly_frames(frames: np.ndarray, anomalies: list[dict], dump_dir: Path, limit: int) -> list[str]:
    dump_dir.mkdir(parents=True, exist_ok=True)
    saved: list[str] = []
    seen: set[int] = set()
    for item in anomalies:
        idx = int(item["frame_index"])
        if idx in seen:
            continue
        seen.add(idx)
        out_file = dump_dir / f"anomaly_{item['kind']}_f{idx:05d}.png"
        Image.fromarray(frames[idx], mode="RGB").save(out_file)
        saved.append(str(out_file.resolve()))
        if len(saved) >= limit:
            break
    return saved


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Scan a rendered video for brightness pops, flicker spikes, black frames, and lurching motion cadence."
    )
    parser.add_argument("video", type=Path, help="Input MP4/WebM/MKV video file.")
    parser.add_argument("--scale-width", type=int, default=320, help="Analysis width for fast decoding.")
    parser.add_argument("--black-luma", type=float, default=2.0, help="Mean luma threshold for black frames.")
    parser.add_argument("--pop-sigma", type=float, default=6.0, help="MAD sigma multiplier for pop detection.")
    parser.add_argument("--luma-jump-min", type=float, default=6.0, help="Minimum luma jump to flag brightness_pop.")
    parser.add_argument("--l1-spike-min", type=float, default=12.0, help="Minimum frame L1 diff to flag l1_spike.")
    parser.add_argument("--sheet-out", type=Path, default=None, help="Optional dense contact sheet PNG output.")
    parser.add_argument("--sheet-interval", type=float, default=1.5, help="Seconds between contact-sheet frames.")
    parser.add_argument("--dump-dir", type=Path, default=None, help="Optional directory to save anomaly frames.")
    parser.add_argument("--dump-limit", type=int, default=12, help="Max anomaly frames to dump.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON report path.")
    args = parser.parse_args()

    frames, fps = decode_frames(args.video.expanduser().resolve(), target_width=args.scale_width)
    report = analyze_frames(
        frames=frames,
        fps=fps,
        black_luma_threshold=args.black_luma,
        pop_sigma=args.pop_sigma,
        luma_jump_min=args.luma_jump_min,
        l1_spike_min=args.l1_spike_min,
    )

    if args.sheet_out is not None and len(frames) > 0:
        save_dense_sheet(frames, fps, args.sheet_interval, args.sheet_out)
        report["sheet"] = str(args.sheet_out.resolve())

    if args.dump_dir is not None and report["anomalies"]:
        report["dumped_frames"] = dump_anomaly_frames(
            frames, report["anomalies"], args.dump_dir, args.dump_limit
        )

    if args.json_out is not None:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
