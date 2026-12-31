# A previous feeding buzz helped predict a repeat on two of four pairs

[T-810 · PR #810](https://github.com/DenisSergeevitch/whales2human/pull/810)
· @zelibobi4 with OpenAI Codex · 21 December 2026 ·
[First plan](https://github.com/zelibobi4/whales2human/commit/24501b29dc1d575f0ff321a505e0057d3d490a1b)
· [Frozen scorer](https://github.com/zelibobi4/whales2human/commit/00033412b27de07ffa8286761e27d65e6709820a)
· [Replay](../../experiments/README.md#repeat-after-a-restart)

**Retire the extra boost after a restart.** B had a new feeding buzz
in the following minute in 37 of 66 cases (56%) after a marked buzz
on A, against 45 of 107 (42%) after an explicit zero. Those raw rates
mix different whales and dive conditions. Allowing extra weight for A
right after B restarted improved the adjusted forecast on two pairs,
short of three. No single positive weight can pass both planned
performance thresholds on these forecasts.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):* with the [missing feeding marks put back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds) from the field team's plots the boost helps on one of the four pairs, not two, and the mean saving of .0062 is a loss of .0027. With the affected dives left out it helps on two pairs and saves .0077. Three pairs are asked, so it stays retired.

## How we distinguished a restart from a run

A buzz is a rapid series of clicks associated with a prey capture attempt.
At a minute boundary t on B, require a buzz start in the minute just
completed. Call it a restart if the two minutes before that had zero
marked starts. Otherwise call it an established run. Neither label
identifies a prey patch or the beginning or end of hunting.

Did A start a buzz in the last full minute ending at least 90 seconds
before t? In 2019 this minute ended 35–85 seconds before the **start**
of B's qualifying minute. Predict a further B start during the next
60 seconds from t. This conditions on B already buzzing recently. It
cannot tell us whether A triggered B's first pursuit. A zero allows
ongoing buzzing and ordinary clicks. Unknown marks never count as zero.

[T-368](buzz-direction.md) forecast a return after a gap.
[#175](https://github.com/DenisSergeevitch/whales2human/pull/175)
and [#363](https://github.com/DenisSergeevitch/whales2human/pull/363)
tested two-minute lulls after A repeated or stopped.
[#528](https://github.com/DenisSergeevitch/whales2human/pull/528)
tested 30-second repeats. Here we ask whether A deserves **extra**
weight specifically when B has just restarted, beyond a common effect
of A learned from both kinds of B history.

## Keep the shared situation in the comparison

H fits B's own depth, changes in depth, strokes, earlier starts and
restart status. C adds A's movement and prior starts, depth separation
and lag. M adds A's cue X to C and refits with one common coefficient.
Fit q, the probability of X, from C's inputs. For restarts F adds
log(1.5) × (X − q) to M's log odds, so an unexpected start raises
the forecast and an unexpected zero lowers it. In established runs
F leaves M alone. We separately test that same boost there as a
control. All fits use standardized ridge logistic regression with
penalty 10 and unpenalized intercept. [Exact inputs and decision rules](../../experiments/restart-repeat-plan.md).

We used [Isojunno and the 3S and 2005 field teams, S148M](../../SOURCES.md#s148m-norwegian-minute-records)
for development. Leaving out one deployment at a time, restart savings
on 199, 182 and 186 were +.006460, −.005437 and +.024345 nats.
Equal-group loss fell from .626706 to .618250, still above H (.591907)
and C (.610491). We kept the original rule, fit all 531 older cases,
and tested four separate pairs from [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
These encounters are separate from training but reused across studies,
including [#495](https://github.com/DenisSergeevitch/whales2human/pull/495).
This is exploratory. All seven groups are spent for this rule.

## Test results on 173 restarts

Mean log loss in nats, lower is better. Counts are B repeats per
opportunity. Each pair gets equal weight in the last row of scores.

| 2019 pair and overlap start | A start | A zero | H | C | M | F | Saving M − F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b · Aug 29 | 13/31 | 25/61 | .637751 | .669686 | .667748 | .672566 | −.004818 |
| 244a/245a · Sep 2 | 5/8 | 7/20 | .685568 | .705213 | .711303 | .703222 | +.008081 |
| 255b/c · Sep 12 | 9/10 | 7/17 | .747517 | .683543 | .698667 | .677164 | +.021503 |
| 259a/b · Sep 16 | 10/17 | 6/9 | .725986 | .643404 | .647633 | .647667 | −.000033 |
| Total counts, equal-pair losses | 37/66 | 45/107 | .699205 | .675462 | .681338 | .675155 | +.006183 |

All four groups had at least five of each cue and outcome on restarts
and at least ten established cases. F improved 99 individual forecasts
and worsened 74. Relative saving was **0.907%** versus M and just
**0.045%** versus C, which leaves out X. The established control
saved .000735 against M on 990 cases (438, 88, 287, 177 in table order).
The unadjusted established repeats were 277/399 after starts and
382/591 after zeros. The two strata need not share prey conditions.

The largest loss followed 259b row 43989. A start raised the forecast
for 259a row 43691 from 70.1% to 76.6%, but no new start was marked.
The largest win followed 241a row 28483. B did repeat at row 29824
even though the forecast only rose from 14.7% to 19.6%.

## Why changing the multiplier cannot rescue this rule

Group 259 missed by just .000033. Could a smaller boost put it over
the line? [Post-score diagnosis](https://github.com/zelibobi4/whales2human/commit/39f8beb3e15dbe4dca31365313c68676d51f79e8)
using the planned derivative check. Write r = X − q and let p(w) be
the probability after adding w r to M's log odds. Log loss has slope
(p(w) − y) r and curvature p(w)(1 − p(w)) r² ≥ 0. Averages retain
that convexity.

- **Up to log(1.5)** the equal-pair loss is decreasing. Its derivative
  at that upper endpoint is still −.008510. No smaller weight can save
  more than 0.907%, below the required 1%.
- **Above log(1.5)** both 241 and 259 must still lose. Each loss curve
  is already above its value at zero, so convexity forces it higher.
  At most two groups can improve. Even the hindsight optimum (w ≈ .662,
  odds multiplier 1.94) saves 1.067% but misses the three-group gate.

This bound holds for the fixed forecasts and nominal alignment only.

## Challenges

- Dropping a pair left gains from .001076 (omit 255) to .009850
  (omit the largest, 241). Dropping one direction gave −.003907
  without 259a→b to +.013583 without 259b→a. The two directions
  on 259 gave +.029566 on 15 and −.040396 on 11. These are sensitivity
  ranges with four groups, not population confidence intervals.
- Of 1,999 circular shifts of r within direction and UTC hour, 592
  matched or beat the gain. The middle 95% ran from −.005313 to
  +.013128. Identity shifts were allowed. 153 rows had a shift partner
  and 100 were in blocks with both cue values. M stays fixed, so this
  challenges only the extra weight. Restricting to both tags' initial
  baseline runs gave +.011347 with 85 restarts, just 14 on 241.
- With simulated independent outcomes given M plus log(2) r, only
  630/1,000 draws had a positive mean and at least three wins. This
  checks two gates under a particular alternative. The failure does
  not rule out a real effect.
- Move A's timestamps by −20 or +20 s. The same 173 B rows remain,
  but 77 or 68 use a different A minute and 19 or 18 change X.
  Savings become −.002294 or +.011598. After scoring, we changed
  just the lag input (+.005900 or +.006752), then just the A row
  (−.002454 or +.011099). Row selection explains the sign reversal.
  These artificial offsets do not estimate clock error.

[T-1092](reciprocal-clocks.md) separately varies one clock per tag
and the minimum lead. The nominal result above is unchanged.

## Coverage and attribution

Start_UTC in 2005 and 2017, datetime in 2019. A common 2005 clock
offset cancels. See [Teloni et al., S95T](../../SOURCES.md#s95t-norway-deployment-clocks)
and [Lam et al., S101T](../../SOURCES.md#s101t-paired-tag-times).
The trio uses a→b, b→c, c→a. Each pair contributes both directions.
Exclude [double deployments, S164F](../../SOURCES.md#s164f-double-deployments),
254a and 255d. No B target minute repeats. Keep overnight records
together. Overlapping histories and opposite directions are dependent.

Sequential exclusions below. Require five complete baseline minutes
ending at each boundary plus baseline first depth there. Use Session
Baseline or fitBool_baseline, which can include post-exposure time.
Shallow means B below 100 m in depth magnitude (closer to the surface).
No missing B targets remained after A coverage.

| Group | B minutes | B coverage failed | Shallow | No prior start | A coverage failed | Kept | Restarts |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 199 · 18 Jul 2005 | 3110 | 498 | 1357 | 875 | 32 | 348 | 82 |
| 182 · 1 Jul 2017 | 1951 | 1243 | 426 | 214 | 0 | 68 | 44 |
| 186 · 5 Jul 2017 | 1834 | 764 | 256 | 634 | 65 | 115 | 27 |
| 241 | 2660 | 628 | 751 | 720 | 31 | 530 | 92 |
| 244/245 | 2848 | 535 | 781 | 1033 | 383 | 116 | 28 |
| 255 | 1551 | 249 | 429 | 529 | 30 | 314 | 27 |
| 259 | 1715 | 384 | 398 | 497 | 233 | 203 | 26 |

An independent implementation scanned forward from A, recovered all
531 training and 1,163 test cases, then refit with BFGS and matched
test probabilities and savings within 1e-6. Both use the teams'
wearer assignments. Minute summaries cannot check echoes, other
callers, direct arrivals, proximity or whether B heard A. Shared prey
or dive stage could produce the association. On new pairs measure
arrivals on B, range and prey depth, then test the first repeat at
individual buzz times with clocks synchronized independently.
