# Faster eyes and machines of your own

## A look answers one question

Name the question, then compute only what the answer needs. A finished frame answers every question and is the slowest way to ask one.

| Question | The least that answers it |
| --- | --- |
| Is the form right? | The shape function drawn directly, grey, from the real camera. No mesh, no materials, no renderer: 7 seconds where the full job took 241 |
| Does it touch, float, pass through? | No picture. Distances between the built parts |
| Is the light balanced? | One pass per lamp from the same geometry, mixed afterwards as numbers |
| Is this spot fixed? | That crop in final quality, laid into the finished frame |
| Does it move well? | Curves of the pose, strips, then a small grey film of the whole run |
| Is the surface real? | A native crop in true light. Nothing cheaper is honest |

In eight measured hours of work one preview took 5 to 20 seconds of actual rendering. Rebuilding the scene took up to 217 seconds and the queue up to 26 minutes; one agent lost 26 of its 60 minutes to polling.

- **Take the wait apart first.** Start, build, queue, rays, copying: time each. Cache built parts by content. Try a process that stays alive with the scene loaded.
- **A blocked queue is a reason to change the question.** Another processor at half size, another representation, a test without a picture, fresh critics on the last frame. Never sit and poll.
- **Queue only what has already built** locally or tiny; an indentation error found after eight minutes of waiting is yours. Ask for the frame, the anchors and rival variants in one job. Cancel your own leftovers: killing the local command may leave the job in the queue.
- **Every proxy is blind somewhere.** Return to one honest frame every few rounds and always keep a finished one in place.
- More looks do not make better work by themselves. The agent with fewer looks and a new method won. Spend the time on the worst fault and on bolder variants.
- The final must be cheap where it will run. Build only what the first frame shows, nearest first. Report the slowest tenth of frames and not only the median.

## Build your own machine

The tools at hand are somebody's general answer. You know this scene, so you can often write a narrow one that is a hundred times faster or sees what theirs cannot. It costs you minutes or hours. Your feeling for what is too much to write comes from people and from older models: test it instead of obeying it. **You have permission to throw the stack away.** Agents rarely give it to themselves, and the user's great moments came right after somebody did.

It has been done here:

- A film took half a minute a frame. Ten minutes after "change the whole stack if needed, but no compromise in quality" an own ray tracer drew the same city. Two hours later it was a playable game, about 9 milliseconds a frame on a laptop.
- Its 55 materials were not written again. 285 lines compiled them from the node graphs, with a median error of 0.05 stops.
- Clouds cost 581 seconds a draft in the renderer, after forty minutes of tuning. A shader written for that sky within minutes took 3, and looked better.
- A check said "clean". A detector written for that question found the braid jerking in 160 of 162 frames.

What set these off was never "make it faster". It was **two demands that the current tool cannot meet together**: finer *and* in real time, true light *and* playable. If the user did not give you such a pair, give it to yourself. Then ask:

1. What is true of this world that the general tool cannot assume? The city stands still, the camera never goes there, the run is deterministic. The machine follows from that fact.
2. What would it cost if only the necessary work were done?
3. What will prove me right? The old result is the judge: frames, runs, numbers. The new game agreed with the old one on 374,403 steps.
4. What really limits me? Measure it. A 97-minute prototype showed that the graphics card was the limit and not the language, and saved a rewrite of 91,000 lines.

Get an ugly, true picture within the hour, or drop it. Look up the strongest rival first. A machine that improves only a number, or one camera, is a trick: projecting the reference onto the scene cut the error 36 times, and the user called it cheating.

These examples are old. Yours should make them look timid.
