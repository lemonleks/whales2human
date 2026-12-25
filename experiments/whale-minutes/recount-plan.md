# Plan: two failed tests once more, with the right vertical

Written on 25 December 2026, before any of the numbers below was worked out with the new directions. Owner @lemonleks, with a Claude Code agent. Both tests, their programs and their rules are the work of @abarsegov.

## Why

[#1782](../../theories/failed/shared-course-elsewhere.md) asked whether hunting whales share a course at four shallow places, [#2069](../../theories/failed/start-stop.md) whether they start and stop clicking together. Both fitted the vertical of each recorder to the directions of the clicks. For most recorders that fits the makers' guide, the mast and the echoes off the surface. For a few it is tens of degrees off, among them **HAT2018-501 and JAX2018-511, two of the four recorders of the test of #1782**. @YevgeniyMovsesov, who made the whole test again from the sound, got the same bearings in 92% of the rows at VAC, but in 51% and 19% at these two. @DenisSergeevitch found that the verdict of #1782 would turn round with one of six verticals that are wrong by 10 degrees. So it can matter. It need not: 101 of the 112 pairs of that test came from VAC, where the vertical was right but upside down, which changes nothing. The score moves only if the right directions show more pairs at Hatteras and Jacksonville.

With a wrong vertical a whale that only dives or rises seems to move sideways, and one whale can look like two.

## What changes, and what does not

- **Only the directions change.** They come from the shape in the makers' guide, and the vertical is the mast. A recorder that leans gets its lean from the echoes alone (`place.py lean`). We use it if there are 20 minutes with echoes from 8 recordings or more, if the lean is 3 degrees or more, and if both halves of the recordings agree within 4 degrees. No course, start or stop plays a part in this.
- **Everything else stays:** the recordings, the clicks, the tracker by bearing alone (`far.tracks`, `start_stop.py`), the days left out, the scores and the limits.

## Changed at 01:17 UTC the same day, still before any new course, start or stop

- **Whales may be deeper than the recorder.** Some recorders stand on a slope beside deep water. `place.py` looked for whales between the surface and the recorder only, and made up a lean of 6 degrees at VAC2019-510 to explain the rest. Now it looks down to 1,500 m. We saw this in the echoes, on a sample of 25 to 40 recordings for each recorder.
- **Which recorders are affected.** On the same sample the published vertical is 50 degrees off and upside down at HAT2018-501 and 77 degrees off at JAX2018-511. At the other two recorders of #1782 it is 7 and 11 degrees off.

## Changed at 01:21 UTC, again before any new course, start or stop

Another model (GPT-6.3 Astra) worked out the arrays from the clicks alone, without our programs or numbers. It confirmed the shape and the two bad verticals, and refuted two details. So:

- **The arms are not all 50 cm.** They are 46 to 53. We take their lengths from the loud clicks of each recorder (`place.py arms`), with the right angles kept. With lengths from one half of the recordings the clicks of the other half fit the speed of sound better at nearly every recorder.
- **A lean must also show in the planes alone.** Layers of water bend sound up and down and can pretend a lean. They do not push it out of its plane. So the lean from the planes alone must agree within 4 degrees too.

## Steps

1. **Are the clicks the same?** With the verticals of #2069 our clicks must give back 95% of the published rows of #1782 (same recording, same half minute, bearing within 3 degrees) at VAC and CHB, and 95% of the published starts and stops of #2069. If not, we look for the reason first and give no score.
2. **#1782:** `far.py score` as planned there, for the four recorders with the new directions, with the six verticals that are wrong by 10 degrees.
3. **#2069, second test:** the starts and stops of every recorder whose vertical was more than 10 degrees off are worked out again, the others stay. Then `others.py score`.

## How we will read it

| What comes out | What we say |
| --- | --- |
| #1782 meets both of its conditions (95% interval above 0, and above 95% of the strangers) | With the right vertical the rule would have been met. **The test still counts as failed**, because we changed the directions after the outcome was known. A shared course at shallow places is open again and needs new days |
| It misses one of them | The wrong vertical was not the reason. The failure stands on firmer ground |
| #2069 stays within 3 in 100, and the lead (a start after a stop) is not above 0 | Nothing changes |
| Otherwise | We say so, and correct the page |

We report both scores side by side whatever they are, and thank those who measured first. This is a correction and no new evidence: the recordings and the days are the same.

## Outcome, 25 December 2026, 14:48 UTC

The arms were measured from 37,409 recordings with loud clicks. They come out at 45 to 53 cm. The leans were measured from the 4,604 recordings with echoes, by the rules above: 7 of 32 recorders met them, none of the four of #1782. Then we scored once, on the recordings that both tests ask for ([output](recount-first.txt)).

1. **Step 1 is met.** All published half minutes of #1782 come back at each of the four recorders, 10,316 together ([output](recount-same.txt)), and 64,278 of 64,281 starts and stops of #2069 ([output](clicks.txt)).
2. **#1782 misses both of its conditions again:** +0.17 (-0.01 to 0.43), and 95% of strangers stay below +0.24. Published was +0.06 (-0.12 to 0.32). By the table above: the wrong vertical was not the reason, and the failure stands on firmer ground. With the six verticals that are wrong by 10 degrees the score is +0.08 to +0.21.
3. **#2069 stays as it was:** a start after a stop +0.4 in 100 (-0.1 to 0.9), joint starts +1.0 (0.1 to 1.9), joint stops +0.8 (0.1 to 1.6), all within 3 in 100. Worked out again were the starts and stops of 13 recorders.

## The leans were too small. Written on 25 December 2026, 16:55 UTC, before a second score

After the score we read [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968): @abarsegov had found that BLE2018-384 tilted in autumn 2019. Our search had not told us so, and that was a fault of the search:

- **It stopped too early.** The depth of a whale is looked for in steps of 2 m, so the misfit has small steps too, and a search by its slope gets stuck in them.
- **It chose the echoes with the vertical it was looking for.** Only sound from nearly the same bearing passes for an echo, and the bearing depends on the vertical. Beginning with the mast, a lean comes out too small.
- **It knew one lean for a whole deployment.**

**The search now.** The lean comes from the planes of click and echo alone, without any depth. The echoes are looked for again with the lean that came out, until it stays. The program also finds the days on which a recorder began to lean another way: two verticals must gain more than in any of 40 random orders of the days.

**The rule now.** A lean of 1 degree or more counts, no longer 3, if there are 20 minutes with echoes in 8 recordings. Two halves of the recordings, each worked out alone, must lie nearer to each other than the lean to the mast. And the horizon may not speak against it: the share of half minutes in which a whale lies more than 5 degrees below it may grow by 1 in 100 at most. No course, start or stop plays a part in this.

**What comes out** is in [recorders.csv](recorders.csv) and [moved.csv](moved.csv) ([all numbers](lean.txt)). BLE2018-384 leans by 3 degrees at first, 11 from 3 October 2019, 18 from 28 October and 24 from 5 November. A second recorder, which had no part in it, gives 17 and 23 degrees for the last two, 2 and 4 degrees away from ours ([output](two.txt)). Of the four recorders of #1782 CHB2018-507 now leans by 4.8 degrees and VAC2018-510 by 1.2 from 17 March 2019. HAT2018-501 and JAX2018-511 stay upright.

**We score both tests once more with these**, by the same programs, and read the numbers by the same table. The first score stays here beside the second, whatever comes out. After that we do not score again. The files of the first score are in commit 450fb3c0e, its output in [recount-first.txt](recount-first.txt).

## Second outcome, 25 December 2026, 16:59 UTC

The leans, the tables and the section above are commit f0f44276e of 16:55 UTC. Then we scored once more, and for the last time ([output](recount.txt)). **Hardly anything moves, and both tests stay failed:**

| | Published | First score | Second score |
| --- | ---: | ---: | ---: |
| #1782, all pairs | +0.06 (-0.12 to 0.32) | +0.17 (-0.01 to 0.43) | +0.17 (-0.01 to 0.43) |
| 95% of strangers stay below | +0.19 | +0.24 | +0.23 |
| #2069, a start after a stop, in 100 | +0.4 (-0.1 to 0.9) | +0.4 (-0.1 to 0.9) | +0.5 (-0.1 to 1.0) |
| joint starts | +1.4 (0.6 to 2.3) | +1.0 (0.1 to 1.9) | +1.1 (0.3 to 2.0) |
| joint stops | +1.0 (0.3 to 1.8) | +0.8 (0.1 to 1.6) | +0.8 (0.0 to 1.6) |
| a stop after a start | -0.8 (-1.4 to -0.2) | -1.1 (-1.8 to -0.6) | -0.9 (-1.5 to -0.3) |

With the six verticals that are wrong by 10 degrees #1782 gives +0.07 to +0.24. For #2069 the published vertical is now more than 10 degrees off at 12 recorders: BLE2018-384 and WIL2019-532 came in, and WIL2017-511, WIL2018-504 and WIL2020-371 went out. The sound and the days left out are the same in all three columns, but not every recording and day that gives a pair: of the 29 station-days in each score of #1782 26 are the same. By the table above the wrong vertical was not the reason that #1782 failed, and for #2069 nothing changes.
