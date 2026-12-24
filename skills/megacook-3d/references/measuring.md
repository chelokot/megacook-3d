# Measuring

Defects that agents caught by themselves were almost never caught by one more look at the same sheet. They were caught when a **second source** disagreed: a number, another renderer, another variant, a count of outputs, a comparison of two things that should be equal. Create second sources on purpose.

## The next five, in detail

The method comes from one question that a user asked: "which are the five most ridiculously primitive checks that show a strong difference between us and the distributions of real footage?" After the repair came "it got clearly better; I am sure there are more global metrics like that, look for more", and then "the next five". [gap.py](../scripts/gap.py) is that loop.

How well do primitive numbers see? Four computer-made rooftop films whose user had given a verdict, against seven real clips, 142 built-in values, all from one run:

| Film | Verdict | Outside |
| --- | --- | --- |
| Lovely night city, eight hours, never measured | "no hyperrealism, boring" | 74 |
| First demo | "that's NOT it!" | 56 |
| Tuned by three fives | "clearly better", still "fully CG" | 49 |
| Path traced, checked against the same numbers | "wild, shock" | 45 |
| A real clip against the others | | 23 to 78, usually 35 |

The order is the user's. The real clip at 78 is why nobody should count to zero.

**Primitive first.** Brightness, black and white, contrast, colour by shadow and light, sharpness, noise, straight lines, order, sameness, stillness, loudness. An eye reads these before it knows what the picture shows.

**Then invent.** Ideas that worked: the share of nearly colourless pixels; long straight lines per frame; whether small details point in the same direction; how alike neighbouring details are; the hue of midtones; whether detail sits at the sides or in the centre; how much of the movement one flat shift explains; how fast sharpness and colour change. For a face: distances between landmarks, brightness of the eye against the skin, how much one face differs between shots. For a walk: slip of the planted foot, time in the air, sway of the head. For a place: exact copies in a frame, things per square metre.

**Prepare both sides the same way**: one decoder, one size, one frame rate, similar compression, similar light, similar speed of the camera. Two decoders once gave 51 and 60 for the same frame, and black pixels fell from 6.7% to 0.8% when that was repaired. Check your tool on a frame whose values you know.

**Is it real?** Keep a few takes of every real source apart, search on the rest, and believe a difference that also holds on those you kept. Look whether it comes from one place: leave out the first seconds, split yours in thirds.

**Second layer, what only eyes can count.** `--questions` asks a fresh model the same questions about every source without telling which is yours: metres of air under the feet, different actions in ten seconds, exact copies, how believable the weakest contact is. Let a fresh model invent the questions from the real sources and the wish. It finds boredom and missing danger, which no pixel shows. It adds to the primitive numbers and never replaces them.

**Sound the same way**: level of events against the background, rumble, hiss, silence, sudden starts, against recordings of the real place. Nobody in this loop can hear, so say so.

How numbers lie:

- They are closed in the wrong layer. Grey materials "repaired" by tinting the shadows pass, and move the picture towards a drawing. Repair the light that is missing. After every five, show old and new blind, side by side.
- A gap may be the habit of a few sources. More sources, and other people.
- **Never let an optimiser set lights, colours or details from a picture.** A pixel loss rewards blur and hides its corrections in lamps and tints. Six hours of it brought no praise; the 22 fill lamps it left erased all shade for another day.
- Behaviour too has a distribution. In 65,000 real frames of smiling, the invented smirk that felt creepy occurred zero times.

## One shape against another

- **Flat masks.** When a shape complaint repeats, render only that feature black on white for both, overlay, print the overlap and the signed gap. Eyes went from 0.88 and 0.84 to 0.98 and 0.91 in this way after many rounds by eye.
- **Tiny pictures.** Both at 64 by 64 compare the first impression and ignore detail. Mask nothing you have not judged elsewhere: one mask hid exactly the flat skull.
- **The reference as a ruler.** Signed distance from your surface to a scan or a rough model with good proportions, without taking its triangles.
- **Speed of two versions as a duel**: alternating bursts on the same machine, release build, uncapped. Separate runs of one build differed fourfold.
- **Truth render.** One frame from the strongest offline renderer, same camera. Then a real-time approximation has an error in stops, a 90th percentile and a map, not an opinion.

## Motion

- **The laws of conservation are the test.** A body in the air follows one parabola and keeps its angular momentum: arms that swing turn the trunk the other way. On the ground every change of momentum comes through a contact, so a push needs a foot, a stop needs a slide or a step, a landing needs a bend that takes the energy. Hair, cloth and ropes lose energy unless wind or the body gives it. Compute momentum, angular momentum and energy of the whole and of the loose parts for each frame, and list every jump that no contact, gravity or wind explains.
- **Every motion needs a cause.** Compute acceleration beyond what the driver, gravity, wind and contacts can produce, and normalise by it. A fixed threshold chosen by feel reported zero bad frames in a shot where 94 of 96 moved a braid without any cause.
- **Measure in the frame the viewer uses.** Attached parts relative to their parent, amplitude and number of reversals. A nose looked still in the world and moved 0.75 cm on the face, 78 reversals. Better than lowering an amplitude is removing the possibility: fuse the part.
- **Contacts**: planted feet, gripping hands and seated bodies have zero slip against what they touch, in every mode, turn, start, stop and landing.
- **Independence**: the same shot started from two different histories must be equal; so must 30, 60 and 144 updates per second. Loop seams count as frames.
- **Search the finished clip without knowing the scene.** Dense optical flow, its change from frame to frame, minus the motion of the camera, ignoring cuts. Take the few worst spots in time and place and lay out eight consecutive frames of each, one row per spot. In eight seconds this found the braid in a film that had been delivered as clean. It is blind to small parts, blur, flat surfaces and clipping, and a moving camera raises everything, so compare with a clip that you trust.

## Your own correctors

Anything that pushes geometry after the fact (anti-clipping, grip, foot locking, smoothing, retargeting) is the first suspect.

- Log how far it moves things. Active at rest or saturated means a bug upstream.
- After it reaches zero on its own number, check smoothness and silhouette of what it moved.
- Solve over time, not per frame: few knots with smooth motion between them. Plan the path ahead instead of pushing back after contact.

## Parts, relations and places

- **Clipping: all pairs of parts, all frames, on the geometry that is really drawn**, after skinning and simulation. Lists of pairs written by hand missed exactly the pair that clipped. Pairs that cross in the rest pose are either joined on purpose or broken at the source; decide once. Nothing else sees a part swallowed whole or a finger in the palm of its own mesh. Twenty lines written for one still life found a loupe floating in the air and a spoon through the glass, which the agent admitted it would have missed.
- **Enumerate neighbours.** One small scene for each "A stands next to B": road into tunnel, forest beside city, wall on slope. In one map 104 such cases exposed 12 broken groups that nobody had seen in the big picture. Generate the list as a table of every kind against every kind: written from memory it missed a river through mountains.
- **Paint back faces a loud colour** and look at every new part once from all sides. Six builders independently made surfaces turned inside out, and in a normal picture that looks like odd shading.
- **Derive colliders, contacts and shadows from the drawn geometry**, and check both ways: nothing solid without something visible, nothing visible and heavy without something solid.
- **See the whole set at once.** Sameness of a hundred items appears only in the set. Cut-outs show their errors on a loud contrasting background.
- **Switch effects off one at a time.** Grade, bloom, fog, grain, sharpening. More than once the ugliness was the layer added to make it pretty.

## A check that says "clean"

- Lists every failure and prints an end marker. Silence is not success.
- Prints how many items, pairs, frames, variants and views it covered, and what it did not. Zero items is a failure.
- Has caught a known-bad case before it was believed. Save every defect the user had to report as such a case.
- Is never loosened to pass without saying so in the first line of the report.
- Runs on a **fresh** result. Stale pictures were judged in every project here, at least 14 times: a build that silently skipped the part, an error swallowed by a pipe, a cache, a video still being written. Make the build fail when a requested part was not rebuilt, and stamp the build into the picture.
