# The crossing cue is inconclusive on the 58 additional returns

T-947 · [#947](https://github.com/DenisSergeevitch/whales2human/pull/947)
· @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

[Plan](https://github.com/weals-theater/whales2human/commit/3b1878c7680c46014d123701e33408c53a55b1bc)
· [Replay](../../experiments/README.md#third-gap-thresholds)
· [Independent check](../../experiments/threshold_transfer_check.py)

**The 58 additions are inconclusive. They do not establish a reversal.**
Across 130 returns, indicating that another call's third gap exceeded
the wearer's previous median lowered Brier loss from .065733 to
.058742 beyond continuous timing. Among the 58 additions, loss rose
from .081616 to .103627. Omitting any one scored date preserved
both directions. Each score averages first within date then across
dates. Equal case weights give .035825 to .036271 on the additions,
which have only five positive events. Keep both
original questions open.

## What changed

[T-887](https://github.com/DenisSergeevitch/whales2human/pull/887)
predicted a median crossing in 72 returns with eight events.
[T-894](https://github.com/DenisSergeevitch/whales2human/pull/894)
tested a strict maximum, with three events. Those results include
a previous check of the position of the third gap. Here we use
only the opening of the intervening call A. It need no longer
have ended. We also ask whether a step at the proposed boundary
improves on using the gap as a continuous feature.

Use three consecutive starts P, A, B in one recording. P and B carry
the tag wearer credit and A the other local credit. At B's third
click, conditional on reaching four, predict the following events.

- Median. B's third gap exceeds the median of P's first three.
  Compare A to that same threshold.
- Maximum. B's third gap exceeds both its earlier gaps. Compare
  A's third gap with its own first two.

Keep all rows when establishing adjacency. In
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
use one tag per day with the most valid recorded calls of a known
wearer (at least three clicks and REC with suffix, lexical tie break).
Require Whale 1, Focal 1 and the same positive IDN other than 9999
for P and B. At A use Whale 2, Focal 0 and IDN 0. In
[Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) use
the May 2018 focal flags 1,0,1. Exclude disputed sheets sw140b_Coda_27
and sw143a_Coda_8.

Require unique starts, valid gaps and at least four marks each
with first three gaps ≥10 ms. Veto same-day alternate-tag copies
of equal length within 2 ms at every gap, both with wearer credit
in S19A, any role in S04. P ends strictly before A. Both start
separations are at most 30 s. The end gate requires A to finish
≥50 ms before B starts. The opening gate requires A's fourth click
≥50 ms before B's third. Stick to recorded time. This cannot
establish a propagation delay or who heard a call. B has begun
already. The quality rules and role assignments condition on
complete annotations, so this is a retrospective timing study.

| Sample | Candidate triples | Disputed | Quality | Roles | History | End kept | Opening kept |
|---|---:|---:|---:|---:|---:|---:|---:|
| Earlier | 1,942 | 0 | 214 | 1,442 | 122 | 72 | 130 |
| May | 704 | 112 | 20 | 493 | 16 | 33 | 55 |

Of the 58 additions on earlier dates, 57 involve overlap. All
22 May additions involve overlap. The broader gate gives 339
distinct rows in 47 earlier recordings and 136 in 13 May sheets.
For the separate disjoint test take earliest returns first
(chronologically on each earlier date, by sheet then time in May),
never using a row twice. Require two cases per date.

## Forecast comparison

History uses logs of the three opening P intervals, P duration and
click count, the first two intervals of A and B, P-to-A and A-to-B
start separations, and the median of P's three intervals. Add both
log ratios of B's two gaps to its threshold and their two indicators
for exceeding it. Flag adds only A's indicator to history. Smooth
adds log third A gap and its log ratio to A's threshold to history.
Both includes smooth timing and the flag.

Fit ridge 10 with training population scaling and free intercept,
clipping predictions to [0,1]. Withhold full dates on the earlier
sample. Never train on May. Compare against training prevalence
and a donor using each other third A gap on the test date, updating
the two continuous inputs and flag, averaging losses. This diagnostic
may use later calls and need not preserve eligibility. Brier losses
below are date means over eleven earlier dates. Each row uses its
own gate and fits except the additions, which take the same scored
predictions as the full opening test and average over the ten affected
dates. The controls are the history and smooth models without the
flag, prevalence and donor. We also compare to the simpler flag
forecast to avoid favoring the more complex model.

| Event | Cases | Positive | History | Flag | Smooth | Both | Prevalence | Donor |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Median | End 72 | 8 | .069480 | .058521 | .069166 | .058041 | .120914 | .060643 |
| Median | Opening 130 | 13 | .065977 | .058536 | .065733 | .058742 | .121368 | .061267 |
| Median | Added 58 | 5 | .082266 | .103817 | .081616 | .103627 | .158497 | .091998 |
| Maximum | End 72 | 3 | .056222 | .056136 | .056160 | .056082 | .041876 | .057102 |
| Maximum | Opening 130 | 5 | .044515 | .045525 | .045651 | .046673 | .049985 | .046896 |
| Maximum | Added 58 | 2 | .082474 | .081424 | .084754 | .083225 | .109909 | .086575 |

The full opening median model beat smooth timing on 8/11 dates,
with a standardized mean flag coefficient of +.079532. Replacing
the flag was possible on 38 returns. The gain over smooth timing
was .006991, central 95% range .000237 to .016055 across 9,999
resamples of fixed date scores (seed 43887). The single-date
omission range was .003326 to .008228. For the additions alone
it was −.026899 to −.009642. On S19A rows 3227–3229 A did not
cross and B did. Adding the flag increased loss .336193 to .469520.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired this range is
−.0288 to −.0090. With the joined codas cut apart too it is −.0162 to
+.0068, so one omission turns the loss into a gain.

Against the donor the full opening median gain was .002525,
range −.001969 to .007525. Against the simpler flag forecast
it lost .000206, gain range −.000440 to −.000009. Retire the claim
that the combined fit beats all alternatives under the broader gate.
The flag itself is still competitive on the earlier pooled sample.
For the end gate the gain over smooth timing was .011125, range
−.002332 to .029188. No interval allows for selecting among tests
or dependence between dates. Maximum had only five events even
after expansion, short of the planned eight.

## Why the additions are inconclusive

After review we separated the added cases by date. These use the
same opening-gate forecasts as above, with no refitting. The two
loss columns concern **only the additions** for median crossing.

| Date | Added | Events | Smooth | Both |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1 | 1 | .336193 | .469520 |
| 2014-04-29 | 1 | 0 | .031186 | .108251 |
| 2015-03-02 | 10 | 1 | .004319 | .005352 |
| 2015-03-19 | 4 | 0 | .000000 | .000000 |
| 2015-03-26 | 12 | 1 | .008195 | .013581 |
| 2015-03-31 | 11 | 1 | .024130 | .011633 |
| 2015-04-01 | 8 | 0 | .075252 | .053261 |
| 2015-04-07 | 2 | 1 | .327183 | .372454 |
| 2015-04-10 | 6 | 0 | .006000 | .001285 |
| 2016-05-13 | 3 | 0 | .003707 | .000930 |

Resampling the ten fixed date gains (smooth minus both) with replacement
9,999 times, ten dates per draw, seed 43887, gives a central 95% range
of −.054119 to +.003592 around the observed −.022010. Dates with
one or two additions contribute 30% of the date weight with only
four cases. Weighting all 58 cases equally gives .035825 versus
.036271. On the other seven dates alone (54 additions), equal-date
loss falls from .017372 to .012292. That restriction is a post hoc
sensitivity check. We retain the original date-weighted scores.

With five events the additions fall short of eight. Two dates each
have just one added case, below the two-case floor if assessed
separately. Omitting one date leaves other small dates in the mean.

## Date sensitivity

| Date | Opening cases | Added | Median events | Smooth | Both |
|---|---:|---:|---:|---:|---:|
| 2014-04-16 | 7 | 1 | 4 | .154455 | .159263 |
| 2014-04-24 | 4 | 0 | 0 | .000024 | .000000 |
| 2014-04-29 | 3 | 1 | 1 | .225739 | .182101 |
| 2015-03-02 | 20 | 10 | 1 | .012108 | .017490 |
| 2015-03-19 | 12 | 4 | 0 | .005370 | .004847 |
| 2015-03-26 | 24 | 12 | 4 | .096751 | .086375 |
| 2015-03-31 | 15 | 11 | 1 | .020481 | .014645 |
| 2015-04-01 | 18 | 8 | 0 | .054070 | .035319 |
| 2015-04-07 | 7 | 2 | 2 | .134048 | .126629 |
| 2015-04-10 | 14 | 6 | 0 | .016491 | .018941 |
| 2016-05-13 | 6 | 3 | 0 | .003519 | .000550 |
| 2018-05-20 | 31 | 14 | 1 | .058010 | .060568 |
| 2018-05-23 | 24 | 8 | 1 | .015207 | .033784 |

On May 20 the sole crossing in sw140a_Coda_3 lines 13–15 received
loss .688905 from smooth and .892149 from both. On May 23 lines
51–53 of sw143a_Coda_7, B did not cross and loss rose .044990 to
.172441. Even the end gate lost on both dates (.109733 to .111579
and .014887 to .021743). Neither May day met two positive events.
No May return had a strict maximum.

The disjoint date means followed the same pattern. Earlier median
loss fell .079612 to .070177 on 94 opening triples but rose
.114689 to .147890 on the 42 added. For maximum it rose .058190
to .060024. In May the disjoint median comparison lost on both
days (.078363 to .084912 and .023034 to .045400).

Codex separately reconstructed rows, threshold events and all
losses using decimal arithmetic, different eligibility logic,
raw-unit penalized QR and explicit donor substitutions. All 992
case comparisons across two gates, two outcomes and both reuse
policies agreed to 1e−9. They reuse observations. Distinct sources,
unambiguous assignment and independent dates with multiple positive
events in both timing regimes are still needed.
