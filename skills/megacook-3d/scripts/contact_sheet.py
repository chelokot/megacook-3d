#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import random
import string
from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class TileInput:
    label: str
    path: Path


@dataclass(frozen=True)
class TileStats:
    label: str
    source: str
    width: int
    height: int
    mean_luma: float
    std_luma: float
    pure_black_pct: float
    pure_white_pct: float


def parse_tile_arg(raw: str) -> TileInput:
    if "=" in raw:
        label, path_str = raw.split("=", 1)
        return TileInput(label=label.strip(), path=Path(path_str).expanduser().resolve())
    path = Path(raw).expanduser().resolve()
    return TileInput(label=path.stem, path=path)


def parse_zoom_box(raw: str) -> tuple[float, float, float, float]:
    parts = [float(p.strip()) for p in raw.split(",")]
    if len(parts) != 4:
        raise ValueError("Expected --zoom as X,Y,W,H")
    return parts[0], parts[1], parts[2], parts[3]


def resolve_crop_pixels(
    width: int, height: int, box: tuple[float, float, float, float]
) -> tuple[int, int, int, int]:
    x, y, w, h = box
    is_normalized = all(0.0 <= v <= 1.0 for v in box) and (w <= 1.0 and h <= 1.0)
    if is_normalized:
        x0 = int(round(x * width))
        y0 = int(round(y * height))
        x1 = int(round((x + w) * width))
        y1 = int(round((y + h) * height))
    else:
        x0 = int(round(x))
        y0 = int(round(y))
        x1 = int(round(x + w))
        y1 = int(round(y + h))
    x0 = max(0, min(width - 1, x0))
    y0 = max(0, min(height - 1, y0))
    x1 = max(x0 + 1, min(width, x1))
    y1 = max(y0 + 1, min(height, y1))
    return x0, y0, x1, y1


def compute_stats(img: Image.Image, label: str, source: str) -> TileStats:
    rgb = np.asarray(img.convert("RGB"), dtype=np.float32)
    luma = 0.2126 * rgb[:, :, 0] + 0.7152 * rgb[:, :, 1] + 0.0722 * rgb[:, :, 2]
    total_pixels = float(rgb.shape[0] * rgb.shape[1])
    pure_black = float(np.sum(np.all(rgb <= 1.0, axis=2)))
    pure_white = float(np.sum(np.all(rgb >= 254.0, axis=2)))
    return TileStats(
        label=label,
        source=source,
        width=img.width,
        height=img.height,
        mean_luma=round(float(np.mean(luma)), 2),
        std_luma=round(float(np.std(luma)), 2),
        pure_black_pct=round(100.0 * pure_black / total_pixels, 4),
        pure_white_pct=round(100.0 * pure_white / total_pixels, 4),
    )


def make_notan(img: Image.Image, levels: int) -> Image.Image:
    gray = np.asarray(img.convert("L"), dtype=np.float32)
    if levels <= 0:
        return Image.fromarray(gray.astype(np.uint8), mode="L").convert("RGB")
    quantized = np.floor(gray / 256.0 * levels) * (255.0 / max(1, levels - 1))
    return Image.fromarray(np.clip(quantized, 0, 255).astype(np.uint8), mode="L").convert("RGB")


def fit_tile(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    scale = min(target_w / img.width, target_h / img.height)
    new_w = max(1, int(round(img.width * scale)))
    new_h = max(1, int(round(img.height * scale)))
    resized = img.convert("RGB").resize((new_w, new_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (target_w, target_h), (18, 18, 22))
    offset_x = (target_w - new_w) // 2
    offset_y = (target_h - new_h) // 2
    canvas.paste(resized, (offset_x, offset_y))
    return canvas


def render_grid(
    cells: list[tuple[str, Image.Image]],
    cols: int,
    tile_w: int,
    tile_h: int,
    pad: int = 14,
    header_h: int = 30,
) -> Image.Image:
    rows = math.ceil(len(cells) / cols)
    canvas_w = pad + cols * (tile_w + pad)
    canvas_h = pad + rows * (tile_h + header_h + pad)
    canvas = Image.new("RGB", (canvas_w, canvas_h), (12, 12, 15))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()

    for idx, (label, img) in enumerate(cells):
        row = idx // cols
        col = idx % cols
        x = pad + col * (tile_w + pad)
        y = pad + row * (tile_h + header_h + pad)
        draw.rectangle([x, y, x + tile_w, y + header_h - 2], fill=(28, 28, 34))
        draw.text((x + 8, y + 8), label, fill=(235, 235, 240), font=font)
        tile = fit_tile(img, tile_w, tile_h)
        canvas.paste(tile, (x, y + header_h))

    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build labeled before/after, bakeoff, or blind A/B contact sheets with optional 2x crops and Notan value checks."
    )
    parser.add_argument("inputs", nargs="+", help="Image paths or label=path pairs.")
    parser.add_argument("-o", "--out", required=True, type=Path, help="Output sheet image path.")
    parser.add_argument("--cols", type=int, default=0, help="Columns per row (0 = auto).")
    parser.add_argument("--tile-width", type=int, default=640, help="Tile width in pixels.")
    parser.add_argument("--zoom", type=str, default=None, help="Add zoomed crop row: X,Y,W,H (pixels or 0..1 normalized).")
    parser.add_argument("--notan", action="store_true", help="Append luminance / Notan value-grouping row.")
    parser.add_argument("--notan-levels", type=int, default=0, help="Quantize Notan row into N value bands (0 = continuous greyscale).")
    parser.add_argument("--blind", action="store_true", help="Shuffle tiles and replace labels with A, B, C...")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for --blind shuffling.")
    parser.add_argument("--key-out", type=Path, default=None, help="JSON reveal key path for --blind mode.")
    parser.add_argument("--stats-out", type=Path, default=None, help="Optional JSON path for per-tile pixel statistics.")
    args = parser.parse_args()

    tiles = [parse_tile_arg(item) for item in args.inputs]
    reveal_key: dict[str, dict[str, str]] = {}

    if args.blind:
        rng = random.Random(args.seed)
        rng.shuffle(tiles)
        blind_tiles: list[TileInput] = []
        alphabet = string.ascii_uppercase
        for idx, tile in enumerate(tiles):
            code = alphabet[idx] if idx < len(alphabet) else f"OPT-{idx + 1}"
            reveal_key[code] = {"original_label": tile.label, "source": str(tile.path)}
            blind_tiles.append(TileInput(label=code, path=tile.path))
        tiles = blind_tiles

    loaded: list[tuple[TileInput, Image.Image]] = []
    stats: list[TileStats] = []
    for tile in tiles:
        img = Image.open(tile.path)
        img.load()
        loaded.append((tile, img))
        stats.append(compute_stats(img, tile.label, str(tile.path)))

    aspect = loaded[0][1].height / max(1, loaded[0][1].width)
    tile_w = args.tile_width
    tile_h = max(64, int(round(tile_w * aspect)))
    cols = args.cols if args.cols > 0 else len(loaded)

    cells: list[tuple[str, Image.Image]] = [(t.label, im) for t, im in loaded]

    if args.zoom is not None:
        zoom_box = parse_zoom_box(args.zoom)
        for tile, img in loaded:
            crop_coords = resolve_crop_pixels(img.width, img.height, zoom_box)
            cropped = img.crop(crop_coords)
            cells.append((f"{tile.label} [zoom]", cropped))

    if args.notan:
        suffix = f"notan-{args.notan_levels}" if args.notan_levels > 0 else "luma"
        for tile, img in loaded:
            cells.append((f"{tile.label} [{suffix}]", make_notan(img, args.notan_levels)))

    sheet = render_grid(cells, cols=cols, tile_w=tile_w, tile_h=tile_h)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out)

    if args.blind:
        key_path = args.key_out or args.out.with_suffix(".key.json")
        key_path.write_text(json.dumps(reveal_key, indent=2), encoding="utf-8")

    payload = {
        "output": str(args.out.resolve()),
        "blind": args.blind,
        "tiles": [asdict(s) for s in stats],
    }
    if args.stats_out is not None:
        args.stats_out.parent.mkdir(parents=True, exist_ok=True)
        args.stats_out.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
