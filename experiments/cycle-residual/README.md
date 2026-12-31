# T-5221 · Rebuild the Norwegian earlier-cycle comparison

[Result](../../theories/failed/cycle-residual.md) ·
[Plan](plan.md) · [Secondary checks](challenge.md) ·
[#5221](https://github.com/DenisSergeevitch/whales2human/pull/5221)

Performed by: @weals-theater (with OpenAI Codex)

## Input and commands

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals).
Credit the Norwegian 3S field and acoustic audit teams, including
3S-2019-OPS, for the recordings and annotations. Alec Burslem, Patrick
Miller and Saana Isojunno supplied the derived tables in
[*Body condition predicts foraging strategy and response to sonar
exposure in a deep-diving top predator*, digital supplementary material](https://doi.org/10.17605/osf.io/g698z),
OSF 2025, [article](https://doi.org/10.1002/eap.70382) 2026,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Save [v1 of 8 October 2026](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
of `Pipeline/experiment_clean.RData` outside the repository.
Expect 320,502,077 bytes, SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.

Run from the repository root with DATA set to the local file path.
Tested with CPython 3.12.14 and NumPy 2.3.5. Allow about 2 GB of RAM.
No R code runs and there is no manual labelling step.

```sh
set -eu
s=experiments/cycle-residual
tmp=$(mktemp -d)
for name in score verify challenge
do
    python3 -IB -W error "$s/$name.py" "$DATA" > "$tmp/$name.txt"
    diff -u "$s/$name.txt" "$tmp/$name.txt"
done
```

* [score.py](score.py) uses [#5141's first reader and matches](../past-cycle/score.py)
  and [#4475's forecasts](../before-dive/forecast.py). It checks the
  earlier scores, includes artificial cases for agreement, opposition
  and a partial optimum, and writes [one row per day and omission](score.txt).
  Expect D = −0.072424082, A(1) = +0.001147019 and `decision failed`.
* [verify.py](verify.py) starts again from the OSF file with
  [#5141's independent selection and matching](../past-cycle/verify.py).
  It computes the mean earlier outcome minus the mean earlier forecast,
  and fits a quadratic through losses at weights 0, ½ and 1. The
  [952 records](verify.txt) across the main fit, all 33 single-day
  omissions and the earlier window have the same SHA-256 digest as
  the first program. Each record includes the fold and target, number
  of earlier cycles, prediction, residual, offset, earlier error,
  direct copy, fitted fraction and recalibrated offset as exact fractions.
  This checks the arithmetic. Both programs share @codeproger's
  [primitive R vector reader](../tagged-course/norway/table.py) and
  @sergekzhr's sound-table offset. Both extensions here were written
  by Codex. They cannot validate the original annotations independently.
* [challenge.py](challenge.py) reads timing fields, checks restricting
  earlier candidates before matching and compares copying against
  carrying forward the error. [Output](challenge.txt) includes models
  with and without 17_186, clipping and paired deletions. For loss
  differences, negative favours the rival over the coda correction.
  For gains, positive favours adding the correction to that rival.
  `plus` denotes the copy with the coda correction added. The three
  comparison models on the main roster stay within [−1, 1].

The reference revision is `971c68309e60c84f57757a9465ce6bdea3a924f6`.
The scripts check the data and the relevant upstream programs by
hash. The only depth exclusion is sw19_255d in
[known faults](../../tools/known-faults.csv). We read Deploy, seconds,
depth first/min/max, ship Session, UPAS and SON from `mtab_all` and
ind, seconds, duration, label and original label at byte 527381899.
We additionally check tagon, tagoff, datetime and mark GMTtime.
Locations, headings and buzz counts do not enter these comparisons.

## How to read the comparison

The [frozen rules](plan.md) use the same opportunities, movement
measure and support requirements as [#5141](../past-cycle/plan.md).
Denote day-weighted averaging over **all supported onsets** by E.
For each test target let b be its motion forecast, y the observed
direction, r = y−b, and c the held-out coda correction where an
earlier match exists. Let h be the mean residual on the matched
earlier controls. Both c and h are zero without a match.

* For a common multiplier λ the squared loss of b+λh is
  E[r²] − 2λE[rh] + λ²E[h²]. The minimum over [0,1] gives a
  hindsight bound. Subtract the loss of b+c to get D. For a usable
  alternative learn λ on training codas, excluding the entire test
  day and each training coda's own day from its forecasts.
* Adding c on top of b+λh saves A(λ) = E[2c(r−λh)−c²]. Its endpoints
  on the main roster are +0.018138 and +0.001147. As a linear
  function it stays positive across this range on the full roster.
  The old matched contrast +0.028292 averages 2c(r−h) on a different
  denominator, the 15 changed onsets on 11 days. Using it as a
  prediction gain would also omit the cost c².
* The direct copy m averages the observed y on the same earlier
  minutes within cycle and then equally by cycle. On changed targets,
  b+h equals m plus the difference between the current baseline and
  the mean earlier baseline. The copy needs neither the fitted offset
  nor the earlier prediction values. It still uses forecast availability
  to match support, the coda screen for controls and the marked sample
  for evaluation. It cannot score detection of a coda.

## Timing, coverage and record of decisions

The [main plan](https://github.com/weals-theater/whales2human/blob/9e71b4a663cb4eb9c4098caa3b25ba1ec003ed7c/experiments/cycle-residual/plan.md)
preceded the new scoring. The parent results and daily summaries were
known. On 31 December 2026, after seeing the main estimates and the
influence of 17_186, we saved the [secondary plan](challenge.md)
locally at 05:17:44 UTC before those added calculations.
Its [public commit](https://github.com/weals-theater/whales2human/blob/81ac32a110a2656c555e37a83421b16d33d5972d/experiments/cycle-residual/challenge.md)
is dated 31 December at 05:18:44 UTC and was uploaded that day,
after the additional work began. Public order alone does not establish
prospective registration of these checks.

* The [deployment labels](verify.txt) are year and day of year. Keep
  simultaneous tags together. These are the same data as [#4430](../../theories/current/norway-coda-dives.md),
  [#4475](../before-dive/README.md) and [#5141](../past-cycle/README.md),
  including 2019 overlap with [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
  and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  No dates were reserved. The earlier-year check keeps the original
  split minima and loses 13 targets to baseline support and 9 more
  to the eight-training-day rule.
* Deployment labels can miss overlap across midnight. A descriptive
  check after scoring found six pairs of labels sharing a UTC date
  in the minute data, including two with overlapping recording spans.
  All six are inside the planned 23 blocks of consecutive deployment
  dates. Use that comparison for stricter separation. It keeps the
  original equal-day scoring weights. The grouping does not establish
  independence of whales or ship conditions.
* For 57 distinct earlier references in 49 target-cycle matches, the
  labelled last earlier depth sample preceded issue by at least 2,220 s
  and the first onset by at least 2,168 s. The minimum gap was 300 s
  to the 30-minute screen and 1,920 s to the three-step history.
  Three earlier windows overlapped the hour of ship history, at most
  720 s, with no positive activity flag there. Requiring an 80-minute
  gap leaves 54 earlier references and no such overlap. Four pairs
  of earlier windows overlap each other. Cycle and phase also depend
  on earlier depth. The old measurements are available, correlated
  history. One control has another coda mark between its issue and
  outcome end. Unmarked at issue does not imply later silence.
* Additional descriptive checks after both scores found every minute
  inside the recorded tagon–tagoff span, with at least 120 s after
  attachment and 62 s before release even including the last minute.
  This supports using recorded depth as wearer movement, subject to
  the source metadata. Attachment and slippage were not independently
  checked. Mark GMTtime and the reconstructed tag clock differ by
  at most 0.041 s. The depth clock labels are minute boundaries.
  Neither comparison measures acoustic travel time.
* There were 74 marks in 29 onset minutes, 17 minutes with multiple
  marks. Original labels were 50 `coda`, 3 `coda?` and 21 blank
  within the included CODA category. The first interval ended after
  issue twice, by 17.745 and 32.340 s. In a **post-score** check we
  removed these targets from both fitting and scoring, preserving the
  control screens. D was −0.080098 on 26 supported targets and
  −0.029845 on 25 without 17_186. Completion still cannot establish
  recognition latency. Neither this check nor the additional timing
  counts change the primary comparison.
