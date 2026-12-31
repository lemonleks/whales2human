# T-3546 · Do the pulse intervals inside a coda drift, and when do they scatter?

**Exploratory. All 14 dates were studied here before.** @lebedevilya with Antigravity, corrected with an AI agent · [#3546](https://github.com/DenisSergeevitch/whales2human/pull/3546) · 26 December 2026, corrected 27 December after review · [Plan](../../experiments/within-coda-ipi-drift/plan.md), frozen in `294d743c9` · [Report](../../experiments/within-coda-ipi-drift/report.md) · [Replay](../../experiments/README.md#t-3546-pulse-intervals-inside-a-coda)

A sperm whale click is a short row of pulses. The time between them is the inter-pulse interval (IPI). [S19A](../../SOURCES.md#s19a-retagged-deployment) gives one IPI per click. We used 3,897 codas: 1,422 with `Focal` = 1 (labelled as the tag wearer), 2,336 with `Focal` = 0 (labelled as another whale) and 139 with no label.

**In codas labelled as the wearer, the IPI falls a very small amount from the first click to the last. The shift is mostly downward. Without stray clicks it is below the size set in the plan. Its cause is open. In codas labelled as another whale, the IPIs scatter more.** Both were known here. This page checks them again with fixed rules. It says nothing about listeners or meaning.

## Known before

- **The small fall.** [T-295](ntp-rangefinder-controls.md#2-cross-tag-ipi-within-coda-drift-no-coda-to-coda-agreement-shared-average-shift-open) measured last minus first IPI in 1,421 wearer codas from worksheets of the same recordings: median -0.0083 ms, p = 5e-13. In 375 codas heard by two tags, both tags showed the same median, but the shift of one coda on one tag did not predict its shift on the other.
- **The scatter.** [T03, whose clicks follow the closing gap](closing-voice.md#why-this-does-not-settle-the-question), already gave a median spread inside a coda of 0.009 ms for `Focal` = 1 and 0.028 ms for `Focal` = 0.
- **The errors.** Against the sound, the table's IPI was wrong in about 22% of other-whale views and in none of the wearer views on the one tag that could be checked ([caller labels](caller-audio.md), [pulse intervals](audio-ipi.md), row `coda-ipi-of-others` in [known faults](../../tools/known-faults.csv)). [T-685](../failed/ipi-clarity.md) used steady IPIs of other whales as a cue for listeners and found no effect.

## Results of the plan

MAD is the median distance of the IPIs of a coda from their median. CV is their standard deviation divided by their mean.

| Test | Result | Verdict by the plan |
| --- | --- | --- |
| **1.** Slope of IPI over click number, `Focal` = 1 | Mean -0.0037 ms per click, p = 0.034. Every date alike: -0.0048, p = 0.026, 95% -0.0093 to -0.0014. Every whale alike: -0.0043, p = 0.159, 95% -0.0117 to +0.0015 | `MIXED` |
| **2a.** Do slower codas scatter more? Same wearer, date and number of clicks | MAD: pooled r = +0.022, p = 0.142. CV: pooled r = +0.017, p = 0.492 | `NULL` for both, but see the choices below |
| **2b.** `Focal` = 1 against 0. Same tag, date and number of clicks | MAD -0.0327 ms, CV -0.067, both p = 0.001. Lower on 12 of 13 dates | `SUPPORTED` for both |
| **2c.** Overlapping codas against others, `Focal` = 1 only | MAD: every date alike +0.0006 ms, 95% -0.0044 to +0.0047. CV: +0.0104, p = 0.026 | MAD `NULL`, CV `MIXED` |

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the CV of test 2c reads `NULL` too. A thirteenth date comes in, and with every date alike the difference is +0.0077 (−0.011 to +0.028). Without the 77 changed rows it stays `MIXED`. All other verdicts of the table stay.

In 2b the MAD of `Focal` = 0 is 2.0 times as large by the median (0.0167 against 0.0083 ms) and 4.1 times by the mean (0.0454 against 0.0111 ms).

## The small fall (added after scoring)

| `Focal` = 1 codas | IPI falls | IPI rises | No slope |
| --- | ---: | ---: | ---: |
| All | 801 | 514 | 107 |
| 3 or 4 clicks | 31 | 18 | 4 |
| 5 clicks | 633 | 426 | 93 |
| 6 clicks or more | 137 | 70 | 10 |
| Without the first and last click | 662 | 439 | 268 |

- **One test:** we put the IPIs inside each coda in random order 999 times. A difference as large as 801 against 514 never came up (p = 0.001). On 11 of 14 dates more codas fall than rise.
- **It is not specific to codas labelled as the wearer.** With `Focal` = 0 too, more codas fall (1,218) than rise (1,061), and 57 have no slope. Only their mean slope is null (p = 0.121).
- **It is very small.** The median of last minus first is -0.0083 ms, as in T-295. That is one step of the table, which gives most IPIs in steps of 1/120 ms.
- **Why the planned test was mixed.** It used the mean slope, and a few clicks far from the rest move it. Without the 342 clicks that lie 0.05 ms or more from the median of their coda, the slope is -0.0012 ms per click with every date alike (95% -0.0021 to -0.0005, p = 0.001). That is clearly below zero and also below the 0.002 that the plan asked for. So this page and T-295 agree.
- **Withdrawn:** our first version said that the slope "reverses sign" without the first and last click (mean +0.0031, p = 0.323) and that this speaks against a drift. It does not. Among those clicks too, more codas fall than rise.

## Choices the plan did not fix

We made these in the program and should have named them. The verdicts above stay.

| Choice | Other reading |
| --- | --- |
| Test 1 is `NULL` only if both p, by coda and by date, are 0.05 or more | By the p for whales (0.159) it would be `NULL` |
| In 2a the pooled p decides | By the p for dates (0.007, r = +0.159, 95% +0.074 to +0.240) CV would be `SUPPORTED`: slower codas scatter more. MAD stays `NULL` (p = 0.123), but with every cell alike r is +0.109, p = 0.032 |
| Inside a date, larger groups count more | With all groups alike 2c CV is +0.0091 (95% -0.0022 to +0.0219), so `NULL`. 2b stays `SUPPORTED` |

## Limits

- **The order of the IPI columns is not documented** as the checked order of the clicks ([T-1958](../failed/ipi-octave-recurrence.md#limits-and-next-evidence)). This is the main limit of Test 1. If the order is wrong, the slope means nothing.
- **`Focal` and `Name` are labels of the table, not proof of the caller.** Of the 461 codas listed for two tags, 51 have `Focal` = 1 on both, and T-295 found the same number. At least one label of each such pair must be wrong. How wrong labels change Tests 1 and 2b is not tested.
- **2b is consistent with a measurement effect: a near whale is measured better. It does not prove it.** Three rivals stay open. The two groups hold different codas and whales. Where two codas overlap, about one pair in five has a click entered in both rows ([S19A](../../SOURCES.md#s19a-retagged-deployment)). And `Focal` may have been given with the help of the IPI ([plan of the voice marker](../../experiments/ipi-roles-plan.md)).
- **The same coda on two tags (added after scoring).** 213 listed pairs have `Focal` = 1 on one tag and 0 on the other. The MAD is lower on the `Focal` = 1 tag in 120, higher in 39 and equal in 54. All four dates agree. So different codas are not needed for the gap. The third rival stays.
- **Copies.** The plan's rule for one coda on two tags ignores time. It finds 2,081 pairs of look-alike rows, of which only 406 are among the 461 [listed pairs](../../tools/coda-pairs.md). It takes out 212 rows that are not listed and misses 70 that are. Without all listed rows (added after scoring) 2b gives MAD -0.0366 ms, p = 0.001, and Test 1 gives -0.0054 ms per click with every date alike (p = 0.017), still `MIXED`.

## Notes on the plan, 27 December 2026

The plan stays as it was. Two of its sentences are wrong. It says that nobody had tested the IPI from click to click, but T-295 had. It says that `Name` and `Tag` match one to one, but there are 23 tags and 16 names.

**Next:** measure the IPI again from the sound, with the order and loudness of each click known, on tags not used here. Until then expect more scatter in IPIs of `Focal` = 0.
