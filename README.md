# megacook-3d

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](./CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)
[![Agent Skills Spec](https://img.shields.io/badge/spec-agentskills.io-purple.svg)](https://agentskills.io/specification)

An [Agent Skill](https://agentskills.io/specification) for making 3D that a demanding human would call great, over hours of work without that human pointing at every defect. Characters, worlds, shaders, animation, films, game visuals; any engine; procedural by default.

## The idea

The agent finishes a round and says A is good, B is good, C is good. The user says B is bad. The agent answers "right, B is bad" and makes it good. It could all along. Why did it need the user?

We traced 76 such complaints through the transcripts of several multi-day projects. **In 61 of them the defect was on a picture that the agent had already opened.** It looks at whether its last edit landed, it compares with its own worse version, and it says nothing about the rest.

Then we gave 34 of those pictures to the same model with an empty context, and counted how many of the user's 67 complaints it named by itself:

| How it was asked | Found |
| --- | --- |
| "Is it good to show to the client?" | 46% |
| The same question four times | 57% |
| **Four narrow questions: shape, life, contact, surface** | **75%** |
| Plus a comparison with the reference and the neutral gate | 79% |

Twelve seconds per look. Wrong proportions, the kind that cost the user five rounds about one neck, went from 8% to over 60%. On genres that were held out while the questions were written, the narrow questions found 79%. Details and limits: [looking.md](./skills/megacook-3d/references/looking.md).

The skill is that finding turned into a working day: fresh critics with narrow questions, a calibrated gate that also scores the bar, what to measure where eyes adapt, one list of open defects, and a push to change the method when rounds stop paying.

## Does it make better pictures?

Not proven yet, and here is what we know. Four agents had one hour each to improve two finished scenes without a word from a human, two with version 1.1 and two with 2.0. Blind judges from two vendors preferred the improved picture to the starting one in 15 of 16 comparisons, whichever version made it. Between the versions they were split, 14 to 10 for 2.0, which is within chance. Earlier, when the scenes were built from nothing in an hour, it was 9 to 7, also for 2.0 and also within chance.

What 2.0 demonstrably adds is that defects get named without the user. The trial also showed the next weakness: only a quarter of the known faults were closed completely, two thirds only became "better". The loop now says so.

## Install

```bash
npx skills add chelokot/megacook-3d -g
```

Or link `skills/megacook-3d/` into your agent's skills folder. `look.py` runs with [uv](https://docs.astral.sh/uv/) and needs the `claude` or `codex` command line tool.

## What is inside

| File | |
| --- | --- |
| [SKILL.md](./skills/megacook-3d/SKILL.md) | Why defects go unreported, the brief, the loop, when to leap, when it is done |
| [looking.md](./skills/megacook-3d/references/looking.md) | The experiment, how to look, what critics still miss, blind arenas |
| [measuring.md](./skills/megacook-3d/references/measuring.md) | Distributions of real examples, masks, motion with a cause, correctors, relations, honest checks |
| [procedural.md](./skills/megacook-3d/references/procedural.md) | Procedural first, representations that make bad results hard, light, surfaces, traps |
| [machines.md](./skills/megacook-3d/references/machines.md) | The cheapest look that answers a question, and when to build your own renderer, compiler or detector |
| [playable.md](./skills/megacook-3d/references/playable.md) | Games and worlds: be the player, a world that answers, one law before many hands |
| [taste.md](./skills/megacook-3d/references/taste.md) | What strong work has, what gives slop away, what people mean by "plastic" |
| [long-run.md](./skills/megacook-3d/references/long-run.md) | A day alone: memory on disk, rhythm, other agents, delivery |
| [look.py](./skills/megacook-3d/scripts/look.py) | The only tool: fresh critics, the gate, and the memory of what is still open |

```bash
uv run skills/megacook-3d/scripts/look.py shot.png face.png --bar shipped/*.jpg --match reference.png
```

There are no detectors for motion or clipping on purpose. We wrote them, and in the trial nobody used the clipping one: the agent that needed such a check wrote twenty lines for its own scene and found two real faults. The skill says what to check and where checks lie, and the model builds the instrument.

## Tests

```bash
uv run --no-project --with pillow python -m unittest discover -s tests
```

## License

[MIT](./LICENSE)
