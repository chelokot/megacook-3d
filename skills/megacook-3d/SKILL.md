---
name: megacook-3d
description: >-
  Long autonomous loop for making 3D that a demanding human would call great: characters, worlds, props, shaders, animation, films and game visuals, in any engine or language, procedural by default. Use whenever the user asks to create, match, rework, animate or unslop anything 3D, or complains that a render looks bad, plastic, dead, jerky, clipped, flat or like AI slop. Brings the questions, critics and measurements that expose defects an agent has on screen and does not report, so that it finds and fixes them itself for hours without the user pointing at them.
license: MIT
compatibility: Any agent with a shell. The bundled look.py needs uv or Python 3.10+ with Pillow, and the claude or codex CLI.
metadata:
  author: chelokot
  version: "2.0.0"
  repository: https://github.com/chelokot/megacook-3d
---

# megacook-3d

**You see much more than you report.** In the sessions behind this skill, 61 of 76 traceable user complaints were about something on a picture the agent had already opened, and had praised or passed over in silence. A fresh copy of the same model, asked properly, names most of those defects in seconds. The skill of the hands was there too: once told "B is bad", the agent made B good.

So the user was doing one job: saying what is bad. Take that job over. Everything here serves it.

## Why you miss it

- **Tunnel.** After an edit you look at whether the edit landed. You see the fixed collar and not the broken neck above it.
- **Relief.** You compare with your own previous, worse version. "Finally alive, best frame of the project" was written minutes before the user named five defects in that frame.
- **Wrong picture.** Twelve small tiles hide what one large crop shouts. Sparse stills cannot show trembling. A stale render shows nothing at all.
- **Your repair is the new defect.** The solver that removes clipping makes the hands shake; the cut that reaches zero intersections flattens the skull.
- **Named, then shipped.** A defect listed as "minor, later" three times is the thing the user will open with.

None of this is cured by trying harder or by promising to be critical. It is cured by a different question, in a fresh context, next to a real rival.

## Before building

Write `work/brief.md`, one page, and keep it true:

1. **The feeling**, in the user's words, made physical. Then the one to three **anchors** that carry it (the face; the drop under the ledge; the weight of the cape). Anchors get the best hours.
2. **The bar.** At least ten frames, and clips if it moves, of the best finished work of this kind, saved to disk. Real releases, films, photographs. Never your own past version and never a concept you generated. For each one: what is taken from it, and what is not.
3. **What this user already loves**, in any project. Port the best of it whole, with its light and air, before you invent. Four hours of a new look were once thrown away for "use the visuals you did before"; the port took 26 minutes.
4. **Order of goals** when wishes conflict. "Like the reference, but better, and more expressive" is three gates in a row: match, then clean, then exceed. Match mood, shapes and proportions; where the construction in a painting makes no sense, build it properly.
5. **Sources.** Procedural by default, see [procedural.md](./references/procedural.md). Whatever the user forbade is gone, also as a suggestion.
6. **The form it is used in**: the exact command, window, frame rate, device and viewing size. Speed and render cost are part of quality.

Then find the cheapest honest look for each question: form, contact, light, motion. Seconds, not minutes, and never a queue. How, and when to build a machine of your own: [machines.md](./references/machines.md). If somebody will play or walk through it: [playable.md](./references/playable.md).

## The loop

Run it for as long as you were given: hours, a day. A finished round is not a reason to stop or to report.

1. **Look with fresh eyes.** Full frame at delivery size, large crops of the anchors, and for anything that moves strips of consecutive frames where it jerks most:
   ```
   uv run scripts/look.py shot.png face.png --bar bar/*.jpg --match reference.png
   uv run scripts/look.py strips.png --lens motion
   ```
   Four critics with empty context judge one thing each, a fifth is asked whether to show it to the client, and the same is asked about the bar. The tool remembers every round and prints what is still open, worst first, and in how many rounds it was already named. How to look, and what critics still miss: [looking.md](./references/looking.md).
2. **Look yourself, second.** Beside the rival at the same size. Write the worst thing in the frame before you think about your last edit. Then: *the user has just replied "this is bad": what do they mean?* And for nonsense: what lights this, what holds it, who did it? Asked that way, an agent found eight absurdities in four minutes in a film it had called clean.
3. **Take the worst, not the nearest.** The top line of that list is the work, even when it is hard and a mug or a mushroom would be fun. Something named in three rounds will not yield to a fourth patch: build that part again in another way, alone, large, beside a photograph of the real thing. In a trial of this very skill critics kept saying that the hand lay on the oar and did not hold it, and the agent moved the mug.
4. **Finish it.** Better is not good. After an hour alone, four agents had improved nearly every fault of a scene and really closed a quarter of them: the hour was spread evenly. Stay with the first line until a fresh critic no longer names it, then take the next.
5. **Find the cause, and fix the whole class.** Where is the first stage at which it is wrong? What else was built the same way: the other hand, the other clips, every user of that shader?
6. **Prove the picture is new**, then look again, at the fix and at what the fix touched. A jump in one element turns its neighbours into defects; rank again.
7. **Measure what eyes adapt to**: proportions, distances, jerk, contact, colour. [measuring.md](./references/measuring.md). A number that a real example would fail is a compass and never a gate.
8. **Keep the best, not the latest.** Same view, before and after, unlabelled, to a fresh judge. If it lost, revert.

**Leap when rounds stop paying.** Two attempts at one defect with no clear gain, or several unrelated tells at once (grey shade, flat contrast, plastic skin), mean the method is wrong and not its parameters. Replace the representation, the light, or the source of the motion. The largest gains on record all look like this: a path tracer beat two days of tuning in forty minutes; giving the cape a drawn target shape beat every spring constant in nine. Ask it on purpose every few rounds: *what would make this ten times better, and what am I assuming that forbids it?* You may throw away any tool, engine or representation, including your own of an hour ago.

**A complaint that comes back means you measured the wrong thing.** The user's impression is a fact; their explanation, and yours, is a guess. List everything that could cause the impression, measure all of it in the view they saw, and only then edit.

Working through a whole day, using other agents, and surviving context loss: [long-run.md](./references/long-run.md).

## Taste

What strong work has, what gives slop away, and what people mean by "dead", "plastic", "silly" or "low resolution": [taste.md](./references/taste.md). Read it when writing the brief and again when a critic says "fine" and you are not sure.

The short form: weight; a cause for every motion; a reason for every object; parts that are held by something; restraint in faces; rich colours that agree; crisp at any distance; nothing repeated, nothing random, nothing empty.

## Done, and what you say

You are done when fresh critics, asked the neutral question, put it level with the bar as a full frame, up close and in motion, in the form the user will run, and the open list holds nothing that you would be embarrassed to hear from them. Green tests, zero clipping and tidy metrics are required and prove nothing about beauty. If time is left, raise the bar.

- No "alive", "wow", "fixed" or "best so far" unless a fresh look said so against a rival. Your enthusiasm is worth a lot when it is earned.
- Open with the worst thing that is still wrong, then show the work.
- Say what your checks did not cover.
- No full render, film or batch of hundreds before the anchors pass as stills and short strips.

## Tools

[look.py](./scripts/look.py) is the only one that comes with the skill, because fresh eyes and a memory of what they said are the two things you do not give yourself. It runs with `uv run`, or with any Python that has Pillow.

Every other instrument you write yourself, for this scene and this question: what trembles, what passes through what, how far the face is from real ones. Yours will be shorter and fit better than anything that could be packed here. [measuring.md](./references/measuring.md) says what to measure and where such checks lie. Show each one a known-bad case before you believe it.
