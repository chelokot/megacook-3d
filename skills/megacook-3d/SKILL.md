---
name: megacook-3d
description: >-
  Long autonomous loop for making 3D that a demanding human would call great: characters, worlds, props, shaders, animation, films and game visuals, in any engine or language, procedural by default. Use whenever the user asks to create, match, rework, animate or unslop anything 3D, or complains that a render looks bad, plastic, dead, jerky, clipped, flat or like AI slop. Finds, five at a time, the primitive things in which the result lies outside the real examples, and brings the critics that expose defects an agent has on screen and does not report, so that it finds and fixes them itself for hours without the user pointing at them.
license: MIT
compatibility: Any agent with a shell. The bundled gap.py and look.py need uv (or Python 3.10+ with Pillow, numpy and OpenCV); gap.py needs ffmpeg, look.py the claude or codex CLI.
metadata:
  author: chelokot
  version: "2.1.1"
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

None of this is cured by trying harder or by promising to be critical. It is cured by a different question, in a fresh context, next to a real rival; and by numbers that do not know which one is yours.

## The main loop: the next five

What gives a render away first is not a missing detail. It is something ridiculously primitive about the whole picture: the brightness, the black, the contrast, the colours, the sharpness, the lines, a camera that stands still. An eye reads it in a blink, an artist close to the work no longer sees it, and a few lines of code count it. So let the code find it, against the real thing.

1. **Collect the real ones first**, before the first line of the engine: as many as make sense, from different authors, in the medium of the result, with the light and the kind of movement you are making. Clips for a film, photographs for a face, recordings for sound. If the style is a mix, collect each kind apart: photographs, games, paintings, cartoons. Being inside one of them is fine. Being inside none, neither here nor there, is the defect.
2. **Find the five** simplest things in which yours lies furthest outside the spread of the real ones:
   ```
   uv run scripts/gap.py --real real/*.mp4 --ours film.mp4
   ```
   It counts about fifty primitive things in every frame, prints the five with the moments to look at, and tells how often a real one falls outside the others.
3. **Repair all five at the cause**: light, material, geometry, path, camera. Grading the final picture closes the number and leaves the fault. Look at the listed moments first: one grille may make all the lines.
4. **Measure everything again** on a fresh render. All numbers belong near the norm, earlier fives too. They come back when you repair the next ones.
5. **Search for the next five.** When the built-in numbers are used up, invent new simple ones: put yours beside the real ones, ask what still gives it away, write a few lines that count it, prove on real clips you kept apart that the difference holds, and bring it in with `--numbers`. Then repair those five. Go on to the end of your time.

**Everything inside never means finished. It means these numbers are used up.** One film reached 34 of 34 and still looked computer-made; the next short search found five new primitive numbers with it outside on all five, among them a likely cause of the "ripple of lines" that the user had felt for days.

The same loop serves any single part: a face against three hundred faces, a hand, a walk, a cloth, a wall. How to invent numbers, and how they lie: [measuring.md](./references/measuring.md).

## Before building

Write `work/brief.md`, one page, and keep it true:

1. **The feeling**, in the user's words, made physical. Then the one to three **anchors** that carry it (the face; the drop under the ledge; the weight of the cape). Anchors get the best hours.
2. **The bar.** At least ten frames, and clips if it moves, of the best finished work of this kind, saved to disk. Real releases, films, photographs. Never your own past version and never a concept you generated. For each one: what is taken from it, and what is not.
3. **What this user already loves**, in any project. Port the best of it whole, with its light and air, before you invent. Four hours of a new look were once thrown away for "use the visuals you did before"; the port took 26 minutes.
4. **Order of goals** when wishes conflict. "Like the reference, but better, and more expressive" is three gates in a row: match, then clean, then exceed. Match mood, shapes and proportions; where the construction in a painting makes no sense, build it properly.
5. **Sources.** What is seen is procedural by default, sound and living motion come from recordings and are never synthesised: [procedural.md](./references/procedural.md). Whatever the user forbade is gone, also as a suggestion.
6. **The form it is used in**: the exact command, window, frame rate, device and viewing size. Speed and render cost are part of quality.

**One minute before the whole.** Build the shortest piece that must already give the feeling, compare it, and only then widen. If the minute is dull, eight hours of it are dull.

**Look for what is new.** Search this month's papers, engines and libraries for the hardest part before you build it the way you remember.

Then find the cheapest honest look for each question: form, contact, light, motion. Seconds, not minutes, and never a queue. How, and when to build a machine of your own: [machines.md](./references/machines.md). If somebody will play or walk through it: [playable.md](./references/playable.md).

## Around it: looking

Run it for as long as you were given: hours, a day. A finished round is not a reason to stop or to report.

1. **Look with fresh eyes.** Full frame at delivery size, large crops of the anchors, and for anything that moves strips of consecutive frames where it jerks most:
   ```
   uv run scripts/look.py shot.png face.png --bar bar/*.jpg --match reference.png
   uv run scripts/look.py strips.png --lens motion
   ```
   Four critics with empty context judge one thing each, a fifth is asked whether to show it to the client, and the same is asked about the bar. The tool remembers every round and prints what is still open, worst first, and in how many rounds it was already named. How to look, and what critics still miss: [looking.md](./references/looking.md).
2. **Look from other sides.** Behind, above, below, very near, from far away, through the camera of the player and from outside at the same moment. What was made for one view falls apart in the next, and the cause of a strange shape is often plain from the side.
3. **Look yourself, third.** *Does this look EXACTLY like real life, or like the best work of its kind?* If not, it is not a result yet and is not shown as one. Beside the rival at the same size. Write the worst thing in the frame before you think about your last edit. Then: *the user has just replied "this is bad": what do they mean?* And for nonsense: what lights this, what holds it, who did it? Asked that way, an agent found eight absurdities in four minutes in a film it had called clean.
4. **Take the worst, not the nearest.** The top line of that list is the work, even when it is hard and a mug or a mushroom would be fun. Something named in three rounds will not yield to a fourth patch: build that part again in another way, alone, large, beside a photograph of the real thing. In a trial of this very skill critics kept saying that the hand lay on the oar and did not hold it, and the agent moved the mug.
5. **Finish it.** Better is not good. After an hour alone, four agents had improved nearly every fault of a scene and really closed a quarter of them: the hour was spread evenly. Stay with the first line until a fresh critic no longer names it, then take the next.
6. **Find the cause, and fix the whole class.** Where is the first stage at which it is wrong? What else was built the same way: the other hand, the other clips, every user of that shader?
7. **Prove the picture is new**, then look again, at the fix and at what the fix touched. A jump in one element turns its neighbours into defects; rank again.
8. **Back to the five.** Critics see what is wrong in a picture, the numbers see what is wrong with all of it. Alternate, and put both into one list.
9. **Keep the best, not the latest.** Same view, before and after, unlabelled, to a fresh judge. If it lost, revert.

**Two things are checked by a program, always and everywhere:**

- **Clipping: zero.** All pairs of drawn parts, all frames, every clip and pose.
- **Physics.** Momentum, angular momentum and energy are conserved: every push, stop, turn and jerk has a contact, gravity or wind that explains it. No sliding feet, no trembling, no part that moves as if it could be taken off.

**Leap when rounds stop paying.** Two attempts at one defect with no clear gain, or several unrelated tells at once (grey shade, flat contrast, plastic skin), mean the method is wrong and not its parameters. Replace the representation, the light, or the source of the motion. The largest gains on record all look like this: a path tracer beat two days of tuning in forty minutes; giving the cape a drawn target shape beat every spring constant in nine. Ask it on purpose every few rounds: *what would make this ten times better, and what am I assuming that forbids it?* You may throw away any tool, engine or representation, including your own of an hour ago.

**A complaint that comes back means you measured the wrong thing.** The user's impression is a fact; their explanation, and yours, is a guess. List everything that could cause the impression, measure all of it in the view they saw, and only then edit.

Working through a whole day, using other agents, and surviving context loss: [long-run.md](./references/long-run.md).

## Taste

What strong work has, what gives slop away, and what people mean by "dead", "plastic", "silly" or "low resolution": [taste.md](./references/taste.md). Read it when writing the brief and again when a critic says "fine" and you are not sure.

The short form: weight; a cause for every motion; a reason for every object; parts that are held by something; restraint in faces; rich colours that agree; crisp at any distance; nothing repeated, nothing random, nothing empty.

## Done, and what you say

You are done when all your numbers are as near to the norm as those of a real one, several searches for a new five in a row have found nothing strong, and fresh critics, asked the neutral question, put it level with the bar as a full frame, up close and in motion, in the form the user will run, and the open list holds nothing that you would be embarrassed to hear from them. Green tests and zero clipping are required and not enough. If time is left, raise the bar.

- No "alive", "wow", "fixed" or "best so far" unless a fresh look said so against a rival. Your enthusiasm is worth a lot when it is earned.
- Open with the worst thing that is still wrong, then show the work.
- Then the table: yours and the real ones, for the numbers that mattered, with every five you found and what is still outside.
- Say what your checks did not cover.
- No full render, film or batch of hundreds before the anchors pass as stills and short strips.

## Tools

Two come with the skill, because they are the things you do not give yourself: [gap.py](./scripts/gap.py), the next five gaps to the real ones and a memory of all earlier ones, and [look.py](./scripts/look.py), fresh eyes and a memory of what they said. Both run with `uv run`.

Every other instrument you write yourself, for this scene and this question: what trembles, what passes through what, how the camera moves, how it sounds. Yours will be shorter and fit better than anything that could be packed here. [measuring.md](./references/measuring.md) says what to measure and where such checks lie. Show each one a known-bad case before you believe it.
