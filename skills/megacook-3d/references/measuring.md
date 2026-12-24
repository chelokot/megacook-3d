# Measuring

Defects that agents caught by themselves were almost never caught by one more look at the same sheet. They were caught when a **second source** disagreed: a number, another renderer, another variant, a count of outputs, a comparison of two things that should be equal. Create second sources on purpose.

## Against the distribution of real examples

Taste says "looks fine". A table of real examples says "the chin is wider than on 91 of 100 people". That was the difference between five rounds of guessing and one correct edit.

1. Collect many independent real examples: faces, buildings, gaits, frames of released games. Fifteen or more; ten frames from one video are one example.
2. Measure many things about each, on the final picture or the final motion as the viewer gets them, not on your source parameters. A landmark model, a segmentation, a pose estimator or a depth model turns pictures into tables.
3. Measure yours the same way and sort by how far outside it is, in units of the spread of the real ones. Then put each real example through the same test against the others: that tells how many outliers are normal.
4. Compare with each *family* separately when the style is a mix. Stylised between photo, game and cartoon is fine; outside all three is a defect.
5. Behaviour too. In 65,000 real frames of smiling, the invented smirk that felt creepy occurred zero times.

**What the numbers cannot do.** A demo once stood inside the real range on 34 of 34 metrics and still looked like a cartoon, while a real clip measured against the others failed 10 to 21 of them. Therefore:

- Count outliers against how often real ones have them, never against zero. Fewer than any real example means tuned to the metrics.
- Keep some metrics sealed. If the open ones improve and the sealed ones get worse, you painted over it.
- Fix in the layer where the cause is. A light problem closed by colour grading passes the metric and stays a light problem.
- Structure separates real from synthetic better than colour: disorder of directions, how alike neighbours are, where detail sits in the frame.
- **Never let an optimiser set lights, colours or details from a picture.** A pixel loss rewards blur and hides its corrections in lamps and tints. Six hours of it brought no praise; the 22 fill lamps it left erased all shade for another day. Use it to see where to look.
- Compass for direction, eyes for the verdict.

## One shape against another

- **Flat masks.** When a shape complaint repeats, render only that feature black on white for both, overlay, print the overlap and the signed gap. Eyes went from 0.88 and 0.84 to 0.98 and 0.91 in this way after many rounds by eye.
- **Tiny pictures.** Both at 64 by 64 compare the first impression and ignore detail. Mask nothing you have not judged elsewhere: one mask hid exactly the flat skull.
- **The reference as a ruler.** Signed distance from your surface to a scan or a rough model with good proportions, without taking its triangles.
- **Speed of two versions as a duel**: alternating bursts on the same machine, release build, uncapped. Separate runs of one build differed fourfold.
- **Truth render.** One frame from the strongest offline renderer, same camera. Then a real-time approximation has an error in stops, a 90th percentile and a map, not an opinion.

## Motion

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
