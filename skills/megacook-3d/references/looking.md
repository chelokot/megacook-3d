# Looking

## What was measured

34 pictures that agents had produced and considered good, 67 complaints that a demanding user then made about exactly those pictures. The same model (Claude Opus 5.6, medium effort, December 2026) looked again with an empty context. How many of the complaints did it name on its own?

| Way of asking | Characters (43) | Other genres, held out (24) | All |
| --- | --- | --- | --- |
| "Is it good to show to the client?", once | 40% | 58% | 46% |
| The same, four times, findings merged | 53% | 62% | 57% |
| **Four narrow questions: shape, life, contact, surface** | **72%** | **79%** | **75%** |
| Those plus the gate and, where there was a reference, the match question | | | 79% |

Four narrow against four neutral: 17 complaints only the narrow ones caught, 5 the other way (exact McNemar p = 0.017). One look takes about 12 seconds.

- **Wrong proportions are nearly invisible to a general question**: 8% found, against 62 to 69% when only proportions are asked about. A neck that took the user five rounds was named at once.
- **Surfaces and physics are found by any fresh look.** A flat skull that cost three complaints and 19 hours was named by every critic. Nobody had asked one.
- **The neutral gate is calibrated.** It passed shipped AAA frames (7.4 to 9.1 of 10) and refused all 21 rejected character renders (3 to 6). On other genres it passed 2 rejected pictures of 13. Tell it "the client says this is bad" and the calibration is gone: it refuses the AAA frames as well. So suspicion generates findings, and only the neutral question decides.
- Zooming in without a question, grids over the picture, harsher wording and "find the best and the worst" added nothing measurable.

Limits: one model, one user's taste, small samples, and the narrow questions for characters were written after seeing misses, which is why the held-out column exists.

## How to look

1. **Few subjects, shown large.** Critics judge one picture at a time. Give the full frame as delivered, then the anchors at two to four times: face, hands, contact points, the place the user complained about last time. A contact sheet is for coverage and never for approval.
2. **From where people will look, and from where they will not.** Turn around the thing: back, top, below, in motion, at gameplay size, the light variant and every LOD. With covers removed: hair, hat, armour and fur hide the wrong skull.
3. **Never alone.** A real rival of the same kind at the same size, in the same glance. "Good" without a rival means "better than before".
4. **Reference and attempt as a pair** (`--match`) when a design must be reproduced. It is the only question that finds "cleaner, and lifeless": the mouth line that lost its bend, the eye that became a circle.
5. **Motion as motion.** Eight consecutive frames of one spot, one row per spot. Let a measurement choose the spots, see [measuring.md](./measuring.md), and give the sheet to `look.py --lens motion`. Then watch the whole thing once in a cheap low resolution: secondary actors, transitions and the moment after the fixed moment live there.
6. **Two skeptics before a milestone.** Another vendor's model sees other things (`--with codex`). Its score has another scale: GPT passed at 8 of 10 a frame that Claude refused three times out of three, so compare scores within one judge only, and take from the other one its findings.

Critics return more findings than you should fix, so `look.py` joins them into a short list with the rounds in which each was named. An anchor goes before the background. Check a finding on the picture before you believe it: about the image they are mostly right, about the cause mostly guessing.

## What this still misses

Critics missed twisted wrists, a double chin in small tiles, hard lines at the eyelids, a broken kerb, too few trees in the background, flat daylight, and an office that did not read as an office. Two habits cover most of these:

- **Ask your own narrow question** about the thing this work lives on: `--lens "Would a climber hold a ledge like this? Judge only the hands and wrists."` Domain questions beat general ones for the same reason that the four lenses beat the gate. For worlds and films one is always worth it: "Look only for nonsense. What lights this, what holds this, who did this, what happens before its cause?"
- **Measure** whatever a craftsman of that field would measure: [measuring.md](./measuring.md).

## Judging between versions

- Same camera, same moment, same size, neutral names, shuffled, fresh context, and **both orders**. For two pictures of equal quality the judges simply took the second one, eight times out of eight. Ask which is stronger and why, and keep the prompt frozen between rounds: softened questions and flattering crops produce false victories.
- **The arena** is the strongest form. Your frame goes unlabelled among ten or more frames of released work in the same genre; judges from different vendors score all of them with a forced spread and give the worst thing about each. In one project it lifted the best entry for a screen from 73/73/78 to 83/83/88 in one round, because the first round told *why the winners win* and that became the law for the next one. Then every remark was answered by adding something, and all three judges named the crammed screen. Answer remarks by removing first.
- **Know the noise.** The same released frame moved by 3.5 to 6.4 points between rounds with the same judge. Keep a few fixed frames in every round; a gain smaller than their drift is no gain. Three copies of one model are one judge, whatever role you give them.
- **The arena cannot see a wrong direction.** Two hours of jury rounds improved one game a little, and the user still called it garbage. If three rounds hardly move it, stop patching and change the idea.
- The builder's own bet on the winner carried no signal at all.

## When you are a newer model than the one measured

Your eyes may have changed, so test before you trust. Take ten pictures with known defects, ask once in general and once per lens, and count. If the general question finds it all, drop the lenses. If a new blind area shows up, write a lens for it. The method that lasts: collect what the user had to tell you, ask how a fresh context could have said it first, and keep the question that would have.
