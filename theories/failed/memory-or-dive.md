# T-2265 · Do a caller's older codas still help once its dive phase is known?

> **Corrected on 24 December 2026 in [#2771](https://github.com/DenisSergeevitch/whales2human/pull/2771). The answer is open, not "yes".** Our kinds of coda mixed types that the table lists apart. @makifag found one such mixture in [#2742](https://github.com/DenisSergeevitch/whales2human/pull/2742) and concluded that our answer stays. With all the listed types, our own step, it does not. Older codas then save 0.176 bits, and 0.068 (-0.017 to 0.152) once the phase is known. That meets neither mark of our plan. [What changed](#correction-the-kinds-were-mixed). The rest of the page is the first version. What we withdraw is marked.

**The hypothesis failed.** *(Withdrawn, see above.)* We expected codas before the last one to help a forecast only because they reveal whether the whale is going down, coming up or near the surface. They saved **0.075 bits per coda without the dive phase and 0.075 with it** (95% interval 0.021 to 0.129, better on 10 of 11 days). The phase itself helped, by 0.08 bits. It did not replace the older codas.

**This does not show memory.** A whale's own mix of codas, or a mood that lasts minutes, gives the same result in planted data.

[PR #2265](https://github.com/DenisSergeevitch/whales2human/pull/2265) · @solucas1 with Claude Code · 23 December 2026 · **Exploratory**, every day was used here before · [Plan, public before the score](../../experiments/memory-or-dive/plan.md) · [Replay](../../experiments/README.md#memory-or-dive)

## Why we asked

[T-1530](call-memory.md) forecast a caller's next kind of coda 0.097 bits better from all its earlier codas than from the last one. Two preprints on one set of 63 recordings, [Rhythm of the Deep](https://arxiv.org/abs/2606.16084) and [Music of the Deep](https://arxiv.org/abs/2610.33974), report a gain from the coda before last. None of them knew the caller's depth. [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947), still open, finds one type almost only on the steep way down. Runs of codas could simply follow the dive.

## What we compared

Tag wearers in [S19A](../../SOURCES.md#s19a-retagged-deployment), with depth and pitch from [S06](../../SOURCES.md#s06-depth-and-posture). 1,001 codas by 14 whales on 11 days have at least two earlier codas by the wearer in the same file. The kind is that of T-1530: click count and which gaps are long. The phase (down, up, shallow, deep) uses only the ten seconds before the first click. Each day is forecast from the others and days count equally.

| Bits per coda, lower is better | Last coda only | With older codas | Saved by older codas |
| --- | ---: | ---: | ---: |
| Phase unknown | 1.307 | 1.232 | **0.075** [0.027, 0.123], 9/11 days |
| Phase known | 1.227 | 1.152 | **0.075** [0.021, 0.129], 10/11 days |
| Eight finer phases known (planned check) | 1.227 | 1.161 | 0.066 [0.017, 0.115], 10/11 days |

- **Without the largest day**, 2 March 2015, the gain with phase is 0.073 [0.013, 0.133]. Leaving out any one day keeps it between 0.063 and 0.090. *(First version. With the listed types 0.031 to 0.076.)*
- **One clear counterexample:** on 19 March 2015 older codas made the forecast worse, by 0.075 bits with phase.
- **Phase read elsewhere on the same tag**, 200 draws, raised the gain by 0.018 on average. The real phase lowered it by 0.0001. The difference (p = .02) says that the real phase carries some of the information. It is far too small to explain the gain. *(First version. Not so with the listed types.)*
- [A second program](../../experiments/memory-or-dive/check.py) with no shared code gives the same numbers to four decimals. The same agent wrote both, so this checks the arithmetic and not the design.

## What was changed before the score

The first plan would have called a surviving gain a refutation if the test was sharp enough. It was not: a planted gain of 0.097 was found in 66 of 100 runs, and 80 were required. A second model, acting as study architect, then planted worlds without any memory. They passed as "refuted" every time. We dropped the claim of memory, kept the forecast and thresholds, and set a second gate. [All eight worlds passed](../../experiments/memory-or-dive/results/gate-2.txt). Where kinds depend on phase alone, the test said so in 95.5% of 200 runs. The [first gate](../../experiments/memory-or-dive/results/gate-1.txt) is kept.

## Correction: the kinds were mixed

*Seen after the score, on the same codas, so exploratory.* The kind in our plan is the click count and which gaps are long. The type names listed in the table show what it mixed. Of our codas with two long and two short gaps 799 are listed as `1+1+3` and 78 as `5R1`. Our even five-click codas hold 143 `5R1`, 44 `5R2` and 35 `5R3`. [T-2307](../current/two-animals-tempo.md) by @maxim-k reports the same fault in another rule of kinds.

| Kinds of coda | Last coda only, bits | Saved by older codas, phase unknown | Phase known | Difference | By the rule of our plan |
| --- | ---: | ---: | ---: | ---: | --- |
| Our plan, 10 kinds | 1.307 | 0.075 [0.027, 0.123] | 0.075 [0.021, 0.129] | 0.000 [-0.041, 0.041] | not absorbed |
| Quick five-click codas apart, the rule of @makifag, 11 kinds | 1.445 | 0.214 [0.013, 0.415] | 0.118 [0.005, 0.231] | 0.096 [-0.045, 0.237] | not absorbed |
| **Types listed in the table**, 14 kinds | 1.173 | 0.176 [0.082, 0.270] | **0.068 [-0.017, 0.152]** | **0.108 [0.049, 0.168]** | **no answer** |
| Second list in the table, 12 kinds | 1.070 | 0.133 [0.050, 0.215] | 0.044 [-0.044, 0.133] | 0.088 [0.032, 0.145] | no answer |

Each row forecasts other kinds, so compare within a row and not between rows. We get the numbers of @makifag for the second row. The two lists in the table agree on most codas, so the last row is no independent check.

- **With the listed types, older codas help less once the phase is known, on all 11 days.** A phase read elsewhere on the same tag lowers their gain by 0.008 on average. None of 200 such draws lowers it as much as the real one.
- **What is left is small, and one day sets the mean.** 16 April 2014 (`sw106`) saves 0.434 bits. The other ten days average 0.031 [0.008, 0.054], and nine of them are above zero.
- **The phase did not make the best forecast better.** With the listed types, older codas without the phase score 0.997 bits and with it 1.039. The difference is not sure (-0.197 to 0.114 saved), and it comes from one day, `sw103`. In our first version the phase saved 0.08.
- So we withdraw that the hypothesis failed. The phase covers a part of what older codas tell. Whether it covers all of it these days cannot say.
- We did not repeat the planted gates with the new kinds. How often this test would miss a real remainder is not known. Listed `5R1`, `5R2` and `5R3` also differ in tempo.

[Program](../../experiments/memory-or-dive/kinds.py), [output](../../experiments/memory-or-dive/results/kinds.txt), [second program](../../experiments/memory-or-dive/results/kinds-check.txt) for rows two and three. A separate Claude agent also recounted all four rows with its own program.

## Limits

- The phase changed since the previous coda in only 20 of 1,001 targets. Older codas from another phase are rare, so the test mostly asks whether phase replaces history within one phase.
- 80 of the 84 deep targets come from one whale on one day.
- Both forecasts let an old coda fade with time. In T-1530 only the full history did, so 0.075 and 0.097 are not the same quantity.
- The data are the same tags and mostly the same days as in T-1530. This is no replication.
- The match of table and tag clocks comes from earlier work and was not checked again.
- Only the caller is studied. Nothing here concerns a listener or a meaning.

## What to use, and the next test

Use the types listed in the table, and the caller's older codas. Whether the phase adds to them is open. *(Corrected: here stood to use both, because neither replaces the other.)*

To separate order from a whale's own mix, shuffle the older codas within a file and phase, and first show on planted data that the shuffle can tell them apart. Learning a whale's mix from another day needs whales tagged on two dates or more. By the spread between days, about 16 days with depth would be needed.
