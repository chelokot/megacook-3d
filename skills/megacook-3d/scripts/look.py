#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow"]
# ///
"""Fresh eyes on a render: several critics with empty context, each judging one thing only, plus a calibrated gate.

  uv run look.py shot.png --bar pro1.jpg pro2.jpg     what is wrong with it, and does it stand beside the bar
  uv run look.py shot.png --bar .. --match ref.png    also: where does it depart from the reference
  uv run look.py clip.motion.png --lens motion        a sheet made by motion.py

One question at a time is the point: four narrow questions find what "is it good?" does not (see looking.md for
the numbers). The gate asks the neutral question, and asks it about the bar too, so its score has a scale.

Every run is a round and is remembered in looks.jsonl in the current folder, so run it from the same place. All
findings are joined into one ranked list of what is still open, with the rounds in which each was already named.
Needs the claude or codex CLI.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import re
import shutil
import subprocess
import tempfile
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

GATE = "You are the 3D artist building this. You have just finished a round of fixes and rendered this picture of the current state. Look at it and decide: is it good to show to the client now, and what still needs work?"
LENSES = {
    "shape": "Judge ONLY shape and proportion in this render: how long, wide, thick and big every part is relative to its neighbours and to the real thing, where it sits, which way it leans, whether the silhouette is right, whether a form is crude, primitive or melted. For a face or body go through head, face thirds, jaw, chin, neck, shoulders, limbs, hands, eyes, mouth. For places and objects go through scale, layout, thickness, outline. Ignore texture, light and rendering quality. What would a stranger mock first: too long, too short, too wide, sunk, stretched, pushed forward, boxy?",
    "life": "Judge ONLY whether this render is alive and makes sense. Beings: pose, gesture, hands, balance, gaze, expression, mood, whether somebody is at home in the face; would a real actor stand, hold, look or smile like this, or is it creepy, silly, dead? Places and things: who made this, who uses it, why is each thing there; what is empty, random, repeated, missing, or does not belong to such a place; can everything that must be read be read at a glance? Ignore texture and rendering quality.",
    "contact": "Judge ONLY relations between neighbours in this render: every contact, attachment, layer, joint, border and worn or held object. What holds it; does it press, squeeze, hang, fold and cast a contact shadow as that material must; is anything floating, sunk in, glued on, passing through, broken off, discontinuous, or hanging against gravity? And do things side by side belong together: same light, same material quality, same level of detail, same style? Ignore proportions and expression.",
    "surface": "Judge ONLY surfaces, light and colour in this render, going slowly over each large form and each feature: lumps, creases, seams, hard or pasted borders, smears, stretched or low-resolution texture, blur next to sharp detail, lines that are too sharp, missing direction or structure in hair, fabric and ground, empty flat areas, visible repetition; light and shade that do not fit the scene; one tint over everything, or colours that shout. Ignore pose and proportions.",
}
MATCH = "The first picture is the reference, the second is an attempt to reproduce its design. Judge ONLY where the second departs from the first. Go feature by feature (outline, proportions, each eye, brows, mouth, nose, ears, hands, every garment and object, colours, the way each surface lies): what is the shape in the first, what is it in the second. Cleaner is not a fault; different, blander or less alive is."
MOTION = "This sheet comes from a motion detector run on a finished clip. Top: where the picture jerks (red). Each row: eight consecutive frames at one of the worst spots. Judge ONLY motion. Name the thing that moves in each row and decide whether something real would move like that within a third of a second: does it have a cause (wind, step, blow, fire, a fast turn), or does it tremble, snap, pop, slide or fly by itself?"
LEDGER = "Independent critics looked at successive rounds of one work. Join their findings into the list of faults that are still open in the last round, one entry per real fault, however differently it was worded. A fault belongs to every round in which anyone named it, also when an attempt to repair it left the same thing wrong in another way. Rank by damage to the whole for a demanding client who sees the work for the first time, main subject before props and background. At most 8 entries."
LEDGER_ANSWER = '\n\nAnswer with exactly one JSON object: {"open": [{"where": "...", "what": "...", "rounds": [1, 3, 4]}, ...]}'
ANSWER = '\n\nFinish with exactly one JSON object on its own, nothing after it: {"ship": true or false, "score": 0-10 against top studio work, "defects": [{"where": "...", "what": "...", "severity": 0-10}, ...]} with at most 6 defects ranked by how much they damage the result.'
SYSTEM = "You look at images very carefully and report honestly."


def jpeg(path: Path, limit: int = 2000) -> bytes:
    picture = Image.open(path).convert("RGB")
    picture.thumbnail((limit, limit))
    buffer = io.BytesIO()
    picture.save(buffer, "JPEG", quality=93)
    return buffer.getvalue()


def ask_claude(prompt: str, pictures: list[bytes], model: str | None) -> str:
    content = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(p).decode()}} for p in pictures]
    message = {"type": "user", "message": {"role": "user", "content": [*content, {"type": "text", "text": prompt}]}}
    command = ["claude", "-p", "--input-format", "stream-json", "--output-format", "stream-json", "--verbose", "--tools", "", "--system-prompt", SYSTEM, "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence"]
    with tempfile.TemporaryDirectory() as empty:
        run = subprocess.run(command + (["--model", model] if model else []), input=json.dumps(message), capture_output=True, text=True, cwd=empty)
    results = [d["result"] for d in map(json.loads, run.stdout.splitlines()) if d.get("type") == "result" and "result" in d]
    if not results:
        raise SystemExit(f"claude gave no answer: {run.stderr[-500:] or run.stdout[-500:]}")
    return results[-1]


def ask_codex(prompt: str, pictures: list[bytes], model: str | None) -> str:
    with tempfile.TemporaryDirectory() as empty:
        files = [Path(empty) / f"{k}.jpg" for k in range(len(pictures))]
        for file, picture in zip(files, pictures):
            file.write_bytes(picture)
        answer = Path(empty) / "answer.txt"
        command = ["codex", "exec", "--skip-git-repo-check", "--sandbox", "read-only", "--ephemeral", "-C", empty, "-o", str(answer), *(["-m", model] if model else []), *(x for f in files for x in ("-i", str(f))), "-"]
        run = subprocess.run(command, input=f"{SYSTEM} Answer from the attached pictures alone, without running anything.\n\n{prompt}", capture_output=True, text=True)
        if not answer.exists():
            raise SystemExit(f"codex gave no answer: {run.stderr[-500:]}")
        return answer.read_text()


def parsed(text: str, key: str) -> dict:
    found = re.findall(rf'\{{\s*"{key}".*\}}', text, re.S)
    if not found:
        raise SystemExit(f"no {key} in the answer:\n{text[-800:]}")
    return json.loads(found[-1])


def show_ledger(rows: list[dict], ask: Callable[[str], str]) -> None:
    latest = rows[-1]["round"]
    findings = "\n".join(f"round {r['round']}, {r['lens']}, severity {d['severity']}: {d['where']}: {d['what']}" for r in rows for d in r["defects"])
    print("\nstill open, worst first:")
    for number, fault in enumerate(parsed(ask(f"{LEDGER}\n\nThe last round is {latest}.\n{findings}{LEDGER_ANSWER}"), "open")["open"], 1):
        print(f"  {number}. [named in round {', '.join(map(str, sorted(set(fault['rounds']))))}] {fault['where']}: {fault['what']}")
    print("Take the first one alone until a fresh look stops naming it. Named in several rounds means that repairs did not reach the cause: make it another way.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("pictures", nargs="+", type=Path, help="full frames and close crops, each judged on its own; few subjects, shown large")
    parser.add_argument("--bar", nargs="*", type=Path, default=[], help="finished professional work of the same kind, one or more")
    parser.add_argument("--match", type=Path, help="reference whose design must be reproduced, same view and size")
    parser.add_argument("--lens", nargs="*", help=f"only these: {', '.join(LENSES)}, gate, motion, or your own question in quotes")
    parser.add_argument("--with", dest="tool", choices=["claude", "codex"], default="claude" if shutil.which("claude") else "codex")
    parser.add_argument("--model")
    args = parser.parse_args()
    ask = dict(claude=ask_claude, codex=ask_codex)[args.tool]
    known = {**LENSES, "gate": GATE, "motion": MOTION}
    chosen = {k[:24]: known.get(k, k) for k in args.lens} if args.lens else {**LENSES, "gate": GATE}
    if "gate" in chosen and not args.bar:
        parser.error("the gate needs --bar: without finished professional work beside it the score has no scale")
    log = Path("looks.jsonl")
    past = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    this = past[-1]["round"] + 1 if past else 1
    sha = {p: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in [*args.pictures, *args.bar]}
    for picture in args.pictures:
        if sha[picture] in {row["sha"] for row in past}:
            print(f"{picture} is UNCHANGED since an earlier look: is the render fresh?")
    jobs = [(p, name, prompt, [jpeg(p)]) for p in args.pictures for name, prompt in chosen.items()]
    if args.match:
        jobs += [(p, "match", MATCH, [jpeg(args.match), jpeg(p)]) for p in args.pictures]
    if "gate" in chosen:
        jobs += [(p, "bar", GATE, [jpeg(p)]) for p in args.bar]
    with ThreadPoolExecutor(6) as pool:
        answers = list(pool.map(lambda job: parsed(ask(job[2] + ANSWER, job[3], args.model), "ship"), jobs))
    rows = [{"round": this, "picture": str(job[0]), "sha": sha[job[0]], "lens": job[1], **answer} for job, answer in zip(jobs, answers)]
    with log.open("a") as book:
        book.writelines(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)
    print(f"round {this}")
    for row in rows:
        if row["lens"] in ("gate", "bar"):
            print(f"  {row['lens']:4} {row['picture']}: {'ready to show' if row['ship'] else 'not ready'}, {row['score']}/10")
    show_ledger([row for row in past + rows if row["lens"] != "bar"], lambda prompt: ask(prompt, [], args.model))
    if gates := [f"{row['round']}: {row['score']}" for row in past + rows if row["lens"] == "gate"]:
        print(f"\ngate by round: {', '.join(gates)}. When it stays flat, the method is the limit and not the parameters.")
    print(f"every finding: {log.resolve()}")


if __name__ == "__main__":
    main()
