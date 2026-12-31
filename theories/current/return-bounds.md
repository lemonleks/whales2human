# T-894 · Did the next call repeat a third-gap category?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[PR](https://github.com/DenisSergeevitch/whales2human/pull/894)
· [Plan](../../experiments/return-bounds-plan.md)
· [Replay](../../experiments/README.md#two-third-gap-categories)

**Retire the prior-range transfer. Leave the maximum open.**
When an intervening call's third interval fell in the previous
wearer's range, the added feature improved an earlier forecast of
the same event on the wearer's return. On May 23 it lost to both the
strong baseline and the training event rate. The alternative maximum
was too rare to decide anywhere.

## What has already happened?

We see P, a previous wearer coda, then A from a different local role
and B from that wearer again. At B's third click, conditional on a
fourth, predict a property of the upcoming interval. **Prior-pocket**
asks if the interval is inside the inclusive range of P's first three.
**Third-echo** asks if it strictly exceeds B's first two. Add the
same property of A, using P for the first and A's own earlier gaps
for the second. [T-887](https://github.com/DenisSergeevitch/whales2human/pull/887)
used a median threshold on this panel. T-850 forecast earlier gaps
before a return. The [original screen](https://github.com/weals-theater/whales2human/blob/f8663eb5b3c51f780da0073b90ad1be062dbc592/experiments/cue-tests/all.tsv)
left these two tests unresolved. All dates have been seen. The
maximum here is over three gaps, even for longer codas.

Use [the same eligibility as T-887](https://github.com/weals-theater/whales2human/blob/1898b15999b1a21677a95a119c7687d3a20e1649/experiments/fourth-cross-plan.md).
Check adjacency before removing rows. Within one recording require
separate starts, four marks each, first three gaps at least 10 ms
and successive starts within 30 s. P must end before A and A end at
least 50 ms before B. Exclude competing cross-tag copies as specified
in that plan. Times are on a single receiver. No claim about the
identity of A, arrival, uninterrupted coverage or whether B returns.

- [S19A, Assayag et al.](../../SOURCES.md#s19a-retagged-deployment)
  uses DSWP recordings, known wearer IDs and a single selected tag
  per date. From 1,942 consecutive triples, quality or copies exclude
  214, roles 1,442 and timing 214. Keep 72 triples on 11 days,
  190 unique rows in 35 recordings.
- [S04, Gubnitsky et al.](../../SOURCES.md#s04-may-recordings).
  Of 704 triples, disputed clips remove 112, quality or copies 20,
  roles 493 and timing 46. Keep 17 on May 20 and 16 on May 23, 2018.
  A local label supplies the role. Shared sound between excerpts
  remains possible. The 27 sheets are the pinned subset.
- Follow the source terms. No separate S19A table license identified.
  No audio or source rows included. The exposure is observational
  and repeated within groups. Disjoint rows need not be independent.

## Compare against the wearer's rhythm and a different A

Use the 11 original timing predictors and nine additional controls
specified in the plan. These include A's first two gaps, P's range
and existing range membership. Fit ridge with penalty 10, train-only
scaling and unpenalized intercept. Clip to [0,1]. Withhold one earlier
date at a time. Fit on all earlier data to test each May date. Score
the added model once per alternative same-day A, recomputing the cue
with the current P, keeping the baseline fixed. Average these squared
errors. The reported switch count is the number of cases where some
substitute can change the cue. Switches are conditional diagnostics,
not a randomized treatment.

The original baseline reproduced .291500 to .269116 for the range
and .055966 to .055986 for the maximum. The frequency forecasts
were .257335 and .041876. Below are stronger comparisons. Lower
Brier loss is better. Dates have equal weight after averaging cases.

| Category | Sample | Events / cases | Switch | Base | Added | Substitute | Rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Range | Earlier | 32 / 72 | 49 | .246262 | .216270 | .240783 | .257335 |
| Range | May 20 | 9 / 17 | 16 | .215661 | .213565 | .251610 | .256354 |
| Range | May 23 | 5 / 16 | 15 | .284623 | .290767 | .342199 | .232253 |
| Maximum | Earlier | 3 / 72 | 29 | .057079 | .057780 | .057571 | .041876 |
| Maximum | May 20 | 0 / 17 | 17 | .019295 | .018977 | .019099 | .001736 |
| Maximum | May 23 | 0 / 16 | 16 | .049714 | .048462 | .048532 | .001736 |

The range cue won eight earlier dates. Its mean gain .029992 had a
central 95% date bootstrap interval −.004848 to +.063547 with fixed
predictions. Omitting one scored date at a time left gains .019621
to .041633. On April 1, rows 2687–2689, the third gap landed outside
the range and the loss rose from .432227 to .979103. On May 23 in
sw143a_Coda_2, rows 5, 7 and 8 in start order, it rose from .360458
to .669421. This later day met all support floors.

The maximum won seven earlier dates but lost on average by .000702
(gain interval −.002388 to +.000219, omission range −.000829 to
+.000109). Rows 1748–1750 on March 26 had no maximum and loss
rose .018053 to .068821. We required eight per class earlier
and two on each May day. No sample qualifies for this rule.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [two faults in the rows of
S19A](../../experiments/s19a-rows/README.md) repaired the loss is
.000725 on seven dates, and one omission still turns it (−.000855 to
+.000108). With the joined codas cut apart too five dates are left. The
loss is .000439 there and stays a loss without any one of them (−.000509
to −.000119).

With no sharing of rows the range losses without and with the cue
were .278589 vs .252147 earlier (25/54), .320503 vs .275125 on May 20
(6/13) and .234807 vs .240565 on May 23 (3/11). The last loss
persists. Maximum events stayed at three, zero and zero. Both
implementations, adapted from T-887 with Codex, reconstructed
eligibility independently. An original-unit least squares solution
verified indicators, case losses and slopes on 576 comparisons
within 9 × 10⁻¹⁵. This checks reproducibility on selected material.
The next maximum test needs previously unused recordings with
enough positive cases and independently assigned callers.
