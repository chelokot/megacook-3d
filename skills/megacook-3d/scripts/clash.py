#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["numpy", "embreex"]
# ///
"""Finds parts that pass through each other in every frame of every animation of a .glb, or of an .npz dump.

  uv run clash.py hero.glb                      every pair, every frame
  uv run clash.py cloth.npz --joined hem:belt   simulated or engine-side poses

Every pair of parts is tested, because hand-written pair lists miss exactly the pair that clips. Pairs that
already cross in the bind pose are listed apart: decide once which are joined by design (--joined a:b).
The .npz form holds arrays "<part>|verts" (frames, vertices, 3) and "<part>|faces" (triangles, 3).
Exit code 1 means that something clips more than in the bind pose.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import cache
from itertools import combinations
from pathlib import Path

import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh

KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}

Pair = tuple[str, str]
Clash = tuple[int, list[float], float]


def rotation(q: np.ndarray) -> np.ndarray:
    x, y, z, w = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Dump:
    def __init__(self, path: Path):
        arrays = dict(np.load(path))
        self.verts = {k.removesuffix("|verts"): v.astype(float) for k, v in arrays.items() if k.endswith("|verts")}
        self.faces = {name: arrays[f"{name}|faces"].astype(int) for name in self.verts}
        self.takes = {"dump": min(map(len, self.verts.values()))}
        self.rest = {}

    def pose(self, take: str, frame: int) -> dict[str, np.ndarray]:
        return {name: verts[frame] for name, verts in self.verts.items()}


class Glb:
    def __init__(self, path: Path, fps: float):
        raw = path.read_bytes()
        size = struct.unpack_from("<I", raw, 12)[0]
        self.tree = json.loads(raw[20 : 20 + size])
        self.blob = raw[28 + size :]
        self.fps = fps
        self.nodes = self.tree["nodes"]
        self.parent = {child: k for k, node in enumerate(self.nodes) for child in node.get("children", [])}
        self.parts = [self.part(k, p, n) for k, node in enumerate(self.nodes) if "mesh" in node for n, p in enumerate(self.tree["meshes"][node["mesh"]]["primitives"]) if p.get("mode", 4) == 4]
        repeated = Counter(part["name"] for part in self.parts)
        for part in self.parts:
            if repeated[part["name"]] > 1:
                part["name"] += f"#{part['node']}"
        self.faces = {part["name"]: part["faces"] for part in self.parts}
        self.clips = {clip.get("name", str(k)): self.channels(clip) for k, clip in enumerate(self.tree.get("animations", []))}
        self.takes = {name: int(max(times[-1] for _, _, times, _, _ in channels) * fps) + 1 for name, channels in self.clips.items()}
        self.rest = self.placed({})

    def read(self, index: int) -> np.ndarray:
        head = self.tree["accessors"][index]
        kind, width = np.dtype(KIND[head["componentType"]]), WIDTH[head["type"]]
        if "bufferView" not in head:
            data = np.zeros((head["count"], width), kind)
        else:
            view = self.tree["bufferViews"][head["bufferView"]]
            start, step = view.get("byteOffset", 0) + head.get("byteOffset", 0), view.get("byteStride", kind.itemsize * width)
            data = np.ndarray((head["count"], width), kind, self.blob, start, (step, kind.itemsize)).copy()
        if "sparse" in head:
            sparse = head["sparse"]
            indices = np.dtype(KIND[sparse["indices"]["componentType"]])
            data[self.packed(sparse["indices"], indices, sparse["count"])] = self.packed(sparse["values"], kind, sparse["count"] * width).reshape(-1, width)
        return data.astype(float) / np.iinfo(kind).max if head.get("normalized") else data

    def packed(self, block: dict, kind: np.dtype, count: int) -> np.ndarray:
        return np.frombuffer(self.blob, kind, count, self.tree["bufferViews"][block["bufferView"]].get("byteOffset", 0) + block.get("byteOffset", 0))

    def part(self, node: int, primitive: dict, number: int) -> dict:
        mesh, has = self.tree["meshes"][self.nodes[node]["mesh"]], primitive["attributes"]
        verts = self.read(has["POSITION"]).astype(float)
        faces = self.read(primitive["indices"]).reshape(-1, 3).astype(int) if "indices" in primitive else np.arange(len(verts)).reshape(-1, 3)
        _, first, merged = np.unique(verts.round(6), axis=0, return_index=True, return_inverse=True)
        name = self.nodes[node].get("name") or mesh.get("name") or f"node{node}"
        found = dict(name=name if len(mesh["primitives"]) == 1 else f"{name}.{number}", node=node, verts=verts[first], faces=merged.ravel()[faces])
        found["morphs"] = [self.read(t["POSITION"]).astype(float)[first] for t in primitive.get("targets", []) if "POSITION" in t]
        found["weights"] = np.array(self.nodes[node].get("weights", mesh.get("weights", [0.0] * len(found["morphs"]))), float)
        if "skin" in self.nodes[node]:
            skin = self.tree["skins"][self.nodes[node]["skin"]]
            sets = sorted(k for k in has if k.startswith("JOINTS_"))
            found["bones"] = np.concatenate([self.read(has[k]) for k in sets], 1)[first].astype(int)
            pull = np.concatenate([self.read(has[k.replace("JOINTS", "WEIGHTS")]) for k in sets], 1)[first].astype(float)
            found["pull"] = pull / pull.sum(1, keepdims=True)
            found["joints"] = skin["joints"]
            found["inverse"] = self.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1) if "inverseBindMatrices" in skin else np.tile(np.eye(4), (len(skin["joints"]), 1, 1))
        return found

    def channels(self, clip: dict) -> list[tuple]:
        found = []
        for channel in clip["channels"]:
            sampler = clip["samplers"][channel["sampler"]]
            style = sampler.get("interpolation", "LINEAR")
            times, values = self.read(sampler["input"]).ravel(), self.read(sampler["output"]).astype(float)
            values = values.reshape(len(times) * 3, -1)[1::3] if style == "CUBICSPLINE" else values.reshape(len(times), -1)
            found.append((channel["target"].get("node"), channel["target"]["path"], times, values, style == "STEP"))
        return found

    def pose(self, take: str, frame: int) -> dict[str, np.ndarray]:
        time, moved = frame / self.fps, {}
        for node, path, times, values, held in self.clips[take]:
            k = int(np.clip(np.searchsorted(times, time, "right") - 1, 0, len(times) - 1))
            after = min(k + 1, len(times) - 1)
            blend = 0.0 if held or after == k else float(np.clip((time - times[k]) / (times[after] - times[k]), 0, 1))
            sign = -1.0 if path == "rotation" and values[k] @ values[after] < 0 else 1.0
            moved[node, path] = values[k] * (1 - blend) + sign * values[after] * blend
        return self.placed(moved)

    def placed(self, moved: dict[tuple[int, str], np.ndarray]) -> dict[str, np.ndarray]:
        world: dict[int, np.ndarray] = {}

        def place(k: int) -> np.ndarray:
            if k not in world:
                node, local = self.nodes[k], np.eye(4)
                if "matrix" in node:
                    local = np.array(node["matrix"], float).reshape(4, 4).T
                else:
                    local[:3, :3] = rotation(moved.get((k, "rotation"), np.array(node.get("rotation", [0, 0, 0, 1.0])))) * moved.get((k, "scale"), np.array(node.get("scale", [1.0] * 3)))
                    local[:3, 3] = moved.get((k, "translation"), node.get("translation", [0, 0, 0]))
                world[k] = place(self.parent[k]) @ local if k in self.parent else local
            return world[k]

        out = {}
        for part in self.parts:
            verts = part["verts"]
            for weight, morph in zip(moved.get((part["node"], "weights"), part["weights"]), part["morphs"]):
                verts = verts + weight * morph
            if "bones" in part:
                bones = np.array([place(j) for j in part["joints"]]) @ part["inverse"]
                verts = sum(part["pull"][:, k, None] * (np.einsum("vab,vb->va", bones[part["bones"][:, k], :3, :3], verts) + bones[part["bones"][:, k], :3, 3]) for k in range(part["pull"].shape[1]))
            else:
                matrix = place(part["node"])
                verts = verts @ matrix[:3, :3].T + matrix[:3, 3]
            out[part["name"]] = verts
        return out


@cache
def load(path: Path, fps: float) -> tuple[Dump | Glb, dict[str, np.ndarray]]:
    model = Dump(path) if path.suffix == ".npz" else Glb(path, fps)
    lines = {name: np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0) for name, f in model.faces.items()}
    return model, lines


def pierced(verts: np.ndarray, lines: np.ndarray, scene, box: tuple[np.ndarray, np.ndarray]) -> np.ndarray:
    a, b = verts[lines[:, 0]], verts[lines[:, 1]]
    near = (np.maximum(a, b) > box[0]).all(1) & (np.minimum(a, b) < box[1]).all(1) & (a != b).any(1)
    if not near.any():
        return np.zeros((0, 3))
    a, way = a[near], (b - a)[near]
    length = np.linalg.norm(way, axis=1)
    way /= length[:, None]
    hit = scene.run(a.astype("f4"), way.astype("f4"), dists=length.astype("f4"), query="DISTANCE")
    inside = (hit > 1e-4 * length) & (hit < 0.9999 * length)
    return a[inside] + way[inside] * hit[inside, None]


def crossings(pose: dict[str, np.ndarray], faces: dict[str, np.ndarray], lines: dict[str, np.ndarray], skip: set[frozenset]) -> dict[Pair, Clash]:
    boxes = {n: (v.min(0), v.max(0)) for n, v in pose.items()}

    @cache
    def scene(name: str):
        built = rtcore_scene.EmbreeScene()
        TriangleMesh(built, pose[name][faces[name]].astype("f4"))
        return built

    found = {}
    for a, b in combinations(pose, 2):
        if frozenset((a, b)) in skip or (boxes[a][0] > boxes[b][1]).any() or (boxes[b][0] > boxes[a][1]).any():
            continue
        points = np.concatenate([pierced(pose[a], lines[a], scene(b), boxes[b]), pierced(pose[b], lines[b], scene(a), boxes[a])])
        if len(points):
            found[a, b] = len(points), points.mean(0).tolist(), float(np.ptp(points, axis=0).max())
    return found


def test(path: Path, fps: float, skip: set[frozenset], take: str, frame: int) -> dict[Pair, Clash]:
    model, lines = load(path, fps)
    return crossings(model.pose(take, frame), model.faces, lines, skip)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("model", type=Path)
    parser.add_argument("--clip", nargs="*", help="only these animations")
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--step", type=int, default=1, help="test every Nth frame while iterating; 1 before delivery")
    parser.add_argument("--joined", nargs="*", default=[], help="pairs a:b that cross by design")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    skip = {frozenset(pair.split(":")) for pair in args.joined}
    model, lines = load(args.model, args.fps)
    if unknown := {name for pair in skip for name in pair} - set(model.faces):
        raise SystemExit(f"no such parts: {', '.join(sorted(unknown))}; there are {', '.join(model.faces)}")
    pairs = len(model.faces) * (len(model.faces) - 1) // 2 - len(skip)
    takes = {name: model.takes[name] for name in args.clip} if args.clip else model.takes
    if not pairs:
        raise SystemExit("fewer than two parts: nothing was tested, which is not the same as clean")
    bind = crossings(model.rest, model.faces, lines, skip) if model.rest else {}
    size = np.ptp(np.concatenate(list((model.rest or model.pose(next(iter(takes)), 0)).values())), axis=0).max()
    print(f"bind pose: {len(model.faces)} parts, {pairs} pairs, {len(bind)} cross (joined by design, or broken at the source)")
    for (a, b), (count, _, span) in sorted(bind.items(), key=lambda row: -row[1][0]):
        print(f"  {a} x {b}: {count} edges, {100 * span / size:.1f}% of model size across")
    dirty = 0
    with ProcessPoolExecutor(args.jobs) as pool:
        for name, total in takes.items():
            tested = range(0, total, args.step)
            log: dict[Pair, list[tuple[int, Clash]]] = {}
            for frame, found in zip(tested, pool.map(test, *zip(*((args.model, args.fps, skip, name, f) for f in tested)), chunksize=4)):
                for pair, clash in found.items():
                    if pair not in bind or clash[0] > 1.5 * bind[pair][0]:
                        log.setdefault(pair, []).append((frame, clash))
            dirty += len(log)
            print(f"{name}: {len(tested)} of {total} frames, {pairs} pairs, {len(log)} pairs clip more than in the bind pose")
            for (a, b), hits in sorted(log.items(), key=lambda row: -max(clash[0] for _, clash in row[1])):
                frame, (count, at, span) = max(hits, key=lambda hit: hit[1][0])
                print(f"  {a} x {b}: {len(hits)} frames, worst {frame} with {count} edges near ({at[0]:.3g}, {at[1]:.3g}, {at[2]:.3g}), {100 * span / size:.1f}% of model size across")
    print("not covered: one part against itself (finger into the palm of the same mesh), a part swallowed whole by another, other files (variants, LODs), runtime physics unless dumped to .npz")
    sys.exit(dirty > 0)


if __name__ == "__main__":
    main()
