# Procedural first

Write the thing. Shape, surface, ornament, light, growth and wear as code: sharp at any distance, never repeated, editable after a remark, small, fast, and with a reason in it. Your hands are better than they were a year ago and will be better again; if a form seems to need a generator or a stock pack, first suppose that the representation is wrong.

## Where things come from

1. **Code** for everything that has a rule: geometry, materials, ornament, scatter, architecture, terrain, vegetation, sky, effects, user interface.
2. **Recordings** for what is a recording of the living world: human motion, faces in motion, gait, voices, real sound. Invented curves for a walk, a smile or a landing lost every time; noise generators never became wind. Use them as data to drive your own forms.
3. **Real things** when they exist and are free to use: a public-domain painting on the wall is the photograph of that painting. Measurements of real things always.
4. **Generated pictures**: for mood at the very start, never as the bar and never as the ornament, room or texture in the result. Generated detail has no reason, and people feel it.
5. **Generated or stock meshes and texture packs**: only when the user has said so for this work. Do not offer them as the way out of a hard form.

## Choose a representation in which the bad result is hard to make

This is the largest lever you have. When a form refuses to become good in two rounds, the parameters are innocent.

| The form needs | Representation that can hold it | Where the obvious one stops |
| --- | --- | --- |
| Bodies, creatures, hands, soft stylised things | One continuous skin from blended distance fields or sculpted volume, meshed late; landmarks fitted to measurements | Assembled spheres and capsules always read as assembled |
| A believable human face | A model whose space contains only faces (built from scans), fitted to measured proportions; expressions from recorded faces | Free vertex or bump tuning wanders outside the human range |
| Cloth, capes, hair, tails | A drawn target shape per pose, and physics for inertia around it | Free simulation has no taste; keyframes have no weight |
| Folds, lobes, foam, popcorn, bark | Volumes with overlap and warping | A radial or height function cannot fold over itself |
| Machines, furniture, buildings, armour | Real construction: profiles, bevels, thickness, joints that could be built; outlines traced from the drawing | Boxes with details stuck on |
| Cities, forests, gravel, crowds | Grammars and instancing with real geometry near and far, rooms behind windows | Clones; critics find the repeated crate first |
| Surfaces | Functions of position: crisp vector-like edges plus fractal fine grain, layered by cause | A bitmap stretched over a large thing, or noise without structure. Low resolution next to sharp is the ugliest single defect; dense tiles painted by code are fine |
| Fire, smoke, clouds, water | Fields with structure at several scales, lit by the scene and lighting it | Soft sprites and blurred blobs |

Two habits: build one example to the end before writing the generator, because one finished example teaches more than any brief; and separate the program from the dress (architecture in code, culture in a table), which made fifty distinct halls out of five.

**Settle the look on five to ten very different items before you make hundreds.**

**Neighbours join by construction.** Things that repeat side by side read one function of world position and the state of their neighbours, so seams cannot exist. Twelve farms became one landscape that way.

**If several neighbouring parts are all weak, the thing that should join them is missing.** Rebuild the group as one object: one rock with a trunk growing out of it instead of seventeen stones and a stump.

## Light before surface

Most of "plastic", "flat", "computer" and "grey" is light. Before tuning materials, render one frame with the strongest light transport you have: bounces, soft contact, coloured shade, a real sky. If that frame jumps, stop tuning and bring the real thing closer to it. If it does not, the problem is form or surface. Lights have sources in the scene. Expose for the subject and let shadows have colour. Night is a few large, weak, cool fills and small warm sources that one can see, with real darkness between them and no lamp glued to the hero; measure the clipped and the black area, because agents swing from one to the other.

In real time: hardware ray tracing, caching light in a static world, or baking are all within reach, and an offline frame of the same scene is the truth to compare with. Compile materials from one source instead of writing them twice.

When a real-time picture looks fake, some piece of real light is often missing. A few common examples, to show the way of thinking:

- The car seems to hover: there is no soft dark contact where the tyres meet the sand.
- The water looks like blue plastic: it reflects nothing, and no light ripples over the stones on the bottom.
- The fire looks like a sticker: it is no brighter than a white wall and lights nothing around it. Fix that first, then add bloom.
- The sun is a flat white hole: brightness was cut off too early. Keep the full range to the end, then compress it softly, as film does.

This is not a checklist. Your scene may need none of these, and its worst problem is probably not here. Look at the frame, ask what light would do in that place in real life, and add what is missing. A path tracer already does most of this for you, so do not paint it on top.

## Surface with a story

- Large form, then what it is made of, then what happened to it. Wear, dirt and moss have causes: hands, water, feet, sun.
- Direction: hair, fur, wood, fabric, brushed metal and grass lie along something.
- Borders between materials are events: pressed, sewn, rusted, grown over. A straight pasted edge is a tell.
- Same amount of detail per screen area on everything that stands side by side.
- When a surface looks flat, soapy or low in resolution, do not guess. Switch one factor off at a time (relief, gloss, each lamp, mesh, denoiser), then make four variants that differ in principle. Ten minutes of this beat a morning of explanations. Noise must move the surface and not only tint it.
- Plants: many species and ages, dry and broken ones, colonies and bald spots, zones that blend, light through the leaf, darker inside. Eighty variants instead of six stamped clumps turned "poor and copy-pasted" into the loudest praise of that project, for 5% more render time.

## Motion

Weight first: who carries it, on which leg, what follows late. Take timing from recordings, retarget, then correct contacts. Eyes lead the head, the head leads the body. Faces: less, symmetric within human limits, reaching the lids and cheeks. Trembling cloth is often trembling animation underneath: find the first stage where it is wrong.

## Freeze what is loved

What the user praised becomes data: record the motion, export the shape, save the camera. A new method first reproduces it, is compared with it frame by frame, and only then replaces it.

## Traps that already cost hours

- Meshes imported at run time in Godot get no mipmaps: fur and fine textures sparkle. Soft shadows there stipple without temporal antialiasing.
- Vertex colours and extra UV sets can vanish on import: check in the engine, not in the modelling tool.
- Automatic exposure must read the scene and not the bloom buffer.
- Subsurface light looks flat when its lamp casts no shadow.
- Negative colour into a power function gives white explosions; thin grass gives black specks at multisampled edges.
- Many small lamps with a light tree in Cycles can drift in brightness and slow down: compare once without it.
- Headless Chrome may fall back to software rendering without saying so: print the renderer name.
- Welding vertices of a simulated mesh per frame changes their numbering and ruins motion blur and caches.
- One shared random stream reshuffles the world when you add a stone. Give every object its own seed.
- A lamp wider than its lantern burns a stripe and casts no shadow; parent it to the lantern. Sky at the horizon darker than the fog gives dark blobs in the gaps.
- Sparse video keyframes make mist and night pop; force them at cuts.
- Two heavy jobs on one card are slower than one after another, and killing a running render can hang the card.
