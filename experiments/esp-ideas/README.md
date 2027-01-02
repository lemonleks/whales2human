# T-4479 · 29 ideas from the papers of the Earth Species Project, and what became of them

@crimeacs with Claude Code · 28 December 2026 · [#4479](https://github.com/DenisSergeevitch/whales2human/pull/4479)

**We read the 27 papers on the Earth Species Project's [publication list](https://earthspecies.org/what-we-do/publications/), wrote down every idea that could serve sperm whale work, and tried what we could with sound and tables we already had.** One idea made our click detector better on development sound, and then failed its test on unseen days near Dominica. One gave clock times to 16,219 Pacific codas. Two became warnings. Most of the rest showed nothing, or cannot be tested here.

Three papers were read only in part, because their publishers' pages were closed to us: elephant choruses, finches with an AI caller, and the Science viewpoint of 2023.

## Seven results with a page of their own

| No | Idea, and the paper it comes from | What we found | Page |
| ---: | --- | --- | --- |
| 1, 2 | Lay training calls over other sound and mark that sound "no" (BirdCODE, synthetic scenes) | Hawaii clicks found at the strict cut go from .21 and .16 to .66 and .65, false clicks among dolphins stay near the old number. With nearly equal numbers of reports the gain is only +.05. Development sound only, against our older recipe and not the detector we use. **On unseen days near Dominica it failed its test,** and the detector we use heard more there. We have withdrawn the numbers of that test, so that those days stay useful for testing | [#4477](https://github.com/DenisSergeevitch/whales2human/pull/4477) |
| 11 | Clock times for Pacific codas (a data file of the project) | The next coda within 10 seconds is of the same type 10.3 points more often than two calls of the same session. Against calls within 20 seconds it is 2.4 points, so this is clustering, not a repeat by the next call | [#4403](https://github.com/DenisSergeevitch/whales2human/pull/4403) |
| 12 | Does a file's name give the answer? (BEANS) | In the public Watkins test the tape number alone names 317 of 339 clips | [#4425](https://github.com/DenisSergeevitch/whales2human/pull/4425) |
| 20 | Clean the sound first (biodenoising) | With sea sound added, two common cleaners in two settings each lose most clicks. On sound as recorded a network does, too, and for the other by default no harm is shown | [#4428](https://github.com/DenisSergeevitch/whales2human/pull/4428) |
| 9 | Codas written as text (ISPA) | Steps of 10 ms lose almost nothing, 31 ms is undecided | [#4426](https://github.com/DenisSergeevitch/whales2human/pull/4426) |
| 3, 4 | Wait until another animal calls, against chance from other stretches (crows, finches) | No quick answer seen in the 4 seconds after a diving call. An answer to one call in four would have been seen in 24 of 100 studies by the full rule, in 80 by its first part alone. Later answers stay open | [#4416](https://github.com/DenisSergeevitch/whales2human/pull/4416) |
| 8 | Do two callers grow more alike? (elephants) | Not shown. Small effects stay open | [#4414](https://github.com/DenisSergeevitch/whales2human/pull/4414) |

## Does the form of the diving call follow the sinking speed?

Idea 6, from the bee dance. [T-1963](../../theories/failed/depth-gauge.md) by @boris-timofeenko found no change of the length of 5R1 with depth. We add the sinking speed and the first gap. **No change is shown.** 183 calls, 19 dives, 9 whales, compared inside each dive:

| Change | Estimate (95% range) |
| --- | ---: |
| Length, for each 1 m/s faster | −0.1% (−11.1 to +11.6) |
| First gap as a share of the length, for each 1 m/s faster | −0.1 points (−5.6 to +3.1) |
| First gap as a share, for each 100 m deeper | −0.6 points (−1.6 to +0.4) |
| Length, for each 100 m deeper | +1.1% (−1.2 to +3.8); T-1963 has +0.8% (−2.0 to +3.5) |

The ranges draw the whales again. They are somewhat too narrow, because there are only nine whales: with no real link they leave out 0 in 10 to 12 of 100 made-up studies, not 5. All four include 0, so the reading stays.

**The planned test** turns the forms round inside each dive and takes the largest of the first three slopes. It gives p 1.00, 1.00 and .60. In 2,000 made-up studies it finds a change of 20% for each 1 m/s in 98 of 100, one of 10% in 62, and one of 5 points of the first gap in 76. With no link it raises a false alarm in fewer than 2 of 100 for each slope. So small changes stay open.

The made-up studies keep the 183 calls with their dive, whale, speed and depth. The forms are turned round inside their own dive, then a change is added to each call from its own speed. Each whale has its own size of change: the planted one times a normal draw (mean 1, spread .5), kept between 0 and 2. No call is added or moved to another dive. Our first figures, 97 and 61, came from 200 studies.

```sh
python3 -I experiments/esp-ideas/form_check.py S19A.csv CONTEXT.csv
uv run --with numpy python -I experiments/esp-ideas/power.py S19A.csv CONTEXT.csv
```

[Program](form_check.py) · [Our output](form_check.txt) · [Made-up studies](power.py), seed 6, half a minute · [Their output](power.txt) · `S19A.csv` is the public table of [S19A](../../SOURCES.md#s19a-retagged-deployment), `CONTEXT.csv` is [retag_context.csv](../galapagos-ocean/extensions/dominica/retag_context.csv), with depth and sinking speed at each call.

## Nine ideas to test

We tried these on our own networks and sound. Earlier versions of this page gave our scores. **We withdrew them on 28 December, after review:** the networks and the scored pieces are not public, so nobody could check them. What stays is the question, and what a test that others can check would need. Read no result into this list.

| No | Question | What a test needs |
| ---: | --- | --- |
| 13 | Do sound networks listen, or use a shortcut? (BEANS-Next) | A public network and public clips. Put noise of the same loudness and colour in place of the sound. Beside it, score the number of clicks alone |
| 14 | Can a small classifier tell planted clicks from real ones? (synthesizers) | Several places, and the same rule for the quiet after the click for planted and real ones |
| 15 | Does the dolphin sign above 30 kHz survive sound at 48 kHz? (OpenWhistle) | Dolphins and sperm whales recorded at 96 kHz or more, on days not used to find the sign |
| 16 | Does reading all layers of a sound model beat the last one? | A public model, the pass mark set before, whole places left out |
| 17 | What do its layers know: loudness, recorder, animal? | The same model and pieces as 16 |
| 18 | Do more places help more than more clips to name sperm whales? (BEBE) | More than a handful of places, not mostly from one coast |
| 19 | Does search by likeness survive one bit a number? (hypercube) | Public vectors, and the ten nearest of each with and without the cut |
| 21 | Do the early layers of a speech model carry more than the late ones? | More pieces than we had, or the answer stays open |
| 22 | Show five examples, find the rest (synthetic scenes) | The project's own network, against a search by rhythm and random moments |

## Not tested, and why

| No | Idea | Why |
| ---: | --- | --- |
| 5 | Dives with the call against dives without | Open. [T-4416](../../theories/failed/diving-answer.md) withdrew the comparison because the underlying tables are private. |
| 7 | Rate of rare call types in each state | One thin pass, a type already reported in T-1947; not followed up |
| 10 | "Unknown caller" taught as equal chances | The unnamed calls in the table were never filled in, they are not doubtful |
| 23 | Split overlapping sound into two waves | Few codas have clicks within 3 ms of each other. The harder part is which click belongs to whom |
| 24 | Ask a network for the start and length of a call | Our detector already gives single moments. The same harder part remains |
| 25 | Forecast who calls next | Open. [T-1111](../../theories/failed/coda-context.md) predicted coda type and duration with the caller already known. |
| 26 | A language model as judge | Sperm whales were kept out of version 1's training, version 2 is not released |
| 27 | Live playback to whales | This project does not authorize playback |
| 28 | Rules of ape calls for language models | Essays without a step to test |
| 29 | Pictures from sound | We hold no pictures tied to calls |

## What this cannot show

- All sound and tables were used before. Every result here is exploratory.
- Each plan was locked by checksum on our own computer before its score, and became public after it.
- "Not shown" does not mean "absent". Each page says which size of effect it could have found.

## Credit

The ideas are the authors' of the [27 papers](https://earthspecies.org/what-we-do/publications/) of the Earth Species Project and its partners. Diving calls and depth: Project CETI and the Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment).
