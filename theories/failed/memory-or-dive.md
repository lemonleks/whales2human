# T-2265 · Do a caller's older codas still help once its dive phase is known?

> **Corrected on 24 December 2026 in [#2771](https://github.com/DenisSergeevitch/whales2human/pull/2771). The answer is open, not "yes".** Our kinds of coda mixed types that the table lists apart. @makifag found one such mixture in [#2742](https://github.com/DenisSergeevitch/whales2human/pull/2742) and concluded that our answer stays. With all the listed types, our own step, it does not. Older codas then save 0.176 bits, and 0.068 (-0.017 to 0.152) once the phase is known. That meets neither mark of our plan. [What changed](#correction-the-kinds-were-mixed). **With the faulty rows of S19A put right or left out (1 January 2027) it is still open,** and [more days are needed than we had said](#on-the-repaired-table). The rest of the page is the first version. What we withdraw is marked.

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

## On the repaired table

*Added on 1 January 2027 in [#5584](https://github.com/DenisSergeevitch/whales2human/pull/5584), on the same codas, so exploratory.* 76 rows of S19A have a click entered twice or several codas in one row. Several people had met such rows. @sergey-nechaev listed and repaired them and asked which results change ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)). Our program for the listed types was too slow for that audit, so the last table had not been tried. We ran the same forecast now.

**The answer stays open: 0.064 bits with the phase known (-0.029 to 0.157).** When the type is the outcome, [#4592](../../experiments/s19a-rows/README.md#use-it) lets the table without the changed rows decide, because the repair itself names their types. With the repaired rows kept the gain is 0.133 (-0.021 to 0.287), and one of them makes nearly all of the difference.

| S19A, listed types | Codas | Phase unknown | Phase known | Without `sw103`, phase known | By the rule of our plan |
| --- | ---: | ---: | ---: | ---: | --- |
| As published | 1,001 | 0.176 [0.082, 0.269] | 0.068 [-0.017, 0.152] | 0.072 [-0.022, 0.166] | no answer |
| **Without the 77 changed rows, decides** | 984 | 0.148 [0.031, 0.264] | **0.064 [-0.029, 0.157]** | 0.068 [-0.036, 0.172] | **no answer** |
| Every click once | 1,003 | 0.203 [0.027, 0.380] | 0.139 [-0.040, 0.317] | 0.071 [-0.037, 0.180] | no answer |
| Joined codas cut apart too | 1,014 | 0.192 [0.018, 0.367] | 0.133 [-0.021, 0.287] | 0.079 [-0.029, 0.187] | no answer |
| The same, but line 3137 as published | 1,014 | 0.140 [0.038, 0.242] | 0.067 [-0.014, 0.147] | 0.071 [-0.019, 0.161] | no answer |

- **Line 3137** is a coda of `sw103a` with one gap of 0.0000001 s, listed as `10R`. Without the doubled click it has nine clicks, and the repair names it `9R`, after the most similar codas. S01 does not hold this tag and cannot confirm it. A type that is rare on other days and differs from the last coda costs 7 to 11 bits at once. This coda and the next one now cost the forecast from the last coda 18.0 bits together instead of 1.1, and the one with older codas 4.9 instead of 1.6. The gain of that day, with only 25 scored codas, goes from 0.028 to 0.673 bits. About a ninth of the change comes through `sw106`, because the settings learned from the other days shift.
- **Our pooling of rare types looked at the day it forecast.** Types with fewer than ten codas are scored as "other", and [score.py](../../experiments/memory-or-dive/score.py) counts them over all days. @DenisSergeevitch found this in the review of [#5584](https://github.com/DenisSergeevitch/whales2human/pull/5584). On the table that decides `9R` has exactly ten codas, two of them on `sw103`, so that day helps to decide how it is scored itself. Counted over the other days only, the gain is **0.058 [-0.044, 0.160], still no answer**, and `sw103` goes from 0.021 to -0.136. Other days move too, `sw078` from 0.041 to 0.121. On every table the answer stays open:

  | Phase known, rare types pooled over | all days, as planned | the training days only |
  | --- | ---: | ---: |
  | As published | 0.068 [-0.017, 0.152] | 0.056 [-0.036, 0.147] |
  | **Without the 77 changed rows** | 0.064 [-0.029, 0.157] | **0.058 [-0.044, 0.160]** |
  | Repaired rows kept | 0.133 [-0.021, 0.287] | 0.074 [-0.033, 0.182] |
  | The same, but line 3137 as published | 0.067 [-0.014, 0.147] | 0.067 [-0.026, 0.160] |

  So the jump to 0.133 needs both: line 3137 and the pooling that counts its own day. With training days only, this line moves the gain by 0.007 bits instead of 0.066. The tables further up this page, also those of the first version, use the pooling over all days.
- **The phase still takes a part,** 0.084 bits [0.022, 0.145] on the table that decides, above zero on all 11 days.
- **Two other repairs hardly matter** (tried with the repaired rows kept). With [the codas that stand on two tags](../../tools/coda-pairs.md) (@lemonleks, [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)) taken from the list and not by our rule, all numbers are the same. With depth and posture put right by [tools/s06.py](../../tools/s06.md) the gain is 0.138 and not 0.133.
- **The kinds of our plan give no answer there either,** 0.087 [-0.004, 0.177] with the repaired rows kept. On the published table they had given "not absorbed".

### How many days would settle it

**About 16, as this page said, is too few.** With 16 days the lower end of the interval would lie just above zero in the average case. That is no good chance of an answer. We asked for an answer in four studies of five.

| If older codas really save, with the phase known | Without the changed rows, pooling as planned | The same, rare types pooled over the training days | Repaired rows kept, pooling as planned |
| --- | ---: | ---: | ---: |
| 0.10 bits: "not absorbed" in 80% | 11 | about 16 | about 33 |
| 0.07 bits, close to what we measured: "not absorbed" in 80% | about 33 | **about 44** | about 88 |
| nothing: upper end of the interval below 0.05 in 80%, a scenario | 66 to 88 | 66 to 88 | 132 to 200 |

- **How.** The gains of the 11 real days were shifted to the true value in the first column and drawn again, 20,000 studies for each number of days from 11 to 200. If the true gain is 0.05 itself, no number of days settles it.
- **The last row tests the interval alone.** "Absorbed" in our plan asks more: without the phase the gain must be at least 0.05 and its interval above 0. The row also assumes that days differ as much without a gain as the real ones do with it. So it is a scenario for one condition and no bound on the days needed. *(Corrected on 1 January 2027 after the review by @DenisSergeevitch. Here stood "at most" and "upper bound".)*
- **Planted days** on the real timetables: a gain of about 0.08 bits is found in 47 of 100 studies with 11 days, 51 of 60 with 22 and 39 of 40 with 44. Without a gain 97 of 100 with 11 days say "absorbed". The planted days differ less from each other than real ones may, so this does not limit the days needed either.
- **The columns differ by the pooling and by a few codas.** The spread between days is 0.138, 0.152 and 0.229 bits. With the repaired rows kept and rare types pooled over the training days it is 0.159, and the days are about 16, about 44 and 66 to 88. Without the changed rows one day, `sw106`, makes most of it. Read the table as an order of magnitude.

There are 14 days with depth and calls of the wearer in these sources, and 11 reach 15 scored codas. **Near the gain we measured, these days cannot settle it.** A new test should also fix before the score which types are pooled, from training days only, because that choice and one renamed coda together doubled the result.

[Program](../../experiments/memory-or-dive/mended.py) and its output for [the tables](../../experiments/memory-or-dive/results/mended.txt), [the pooling](../../experiments/memory-or-dive/results/vocabulary.txt), [the days from real gains](../../experiments/memory-or-dive/results/redraw.txt) and [the planted days](../../experiments/memory-or-dive/results/planted.txt). A separate Claude agent recounted the table of five rows and the one of the pooling with a program of its own and got the same numbers.

## Limits

- The phase changed since the previous coda in only 20 of 1,001 targets. Older codas from another phase are rare, so the test mostly asks whether phase replaces history within one phase.
- 80 of the 84 deep targets come from one whale on one day.
- Both forecasts let an old coda fade with time. In T-1530 only the full history did, so 0.075 and 0.097 are not the same quantity.
- The data are the same tags and mostly the same days as in T-1530. This is no replication.
- The match of table and tag clocks comes from earlier work and was not checked again.
- Only the caller is studied. Nothing here concerns a listener or a meaning.

## What to use, and the next test

Use the types listed in the table, and the caller's older codas. Whether the phase adds to them is open. *(Corrected: here stood to use both, because neither replaces the other.)*

To separate order from a whale's own mix, shuffle the older codas within a file and phase, and first show on planted data that the shuffle can tell them apart. Learning a whale's mix from another day needs whales tagged on two dates or more. *(Corrected: here stood that about 16 days with depth would be needed. It takes [clearly more](#how-many-days-would-settle-it).)*
