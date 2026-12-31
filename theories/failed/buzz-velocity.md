# T-518 · Does a second minute of feeding buzzes predict matching vertical speed?

**The forecast got worse on all four pairs.** When one whale made
another burst of rapid feeding clicks, we shifted our prediction for
the other whale toward the first whale's earlier rate of ascent or
descent. When there was no new marked burst we shifted it away.
This raised mean squared error by 6.8% compared with using both
animals' histories alone. Even a smaller positive weight on this
same adjustment would have lost on every pair.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964)):*
with the [missing feeding marks put
back](../../experiments/buzz-marks/README.md#same-verdict-but-a-sentence-no-longer-holds)
from the field team's plots, or the affected dives left out, a smaller
weight would no longer lose on every pair: not on 244a/245a. The forecast
as planned still loses on all four, so it stays retired.

@SergeyRolich with OpenAI Codex · [#518](https://github.com/DenisSergeevitch/whales2human/pull/518)
· [first plan](https://github.com/SergeyRolich/whales2human/blob/fa0e0dada45898d68adbc3fee4ad5ce7d43eacb7/experiments/buzz-velocity-plan.md)
· [commands and row replay](../../experiments/README.md#matching-vertical-speed)

## What the tags show

On 29 August 2019 tag 241a recorded a repeat during a minute when
its wearer rose 30 m (R row 27959). At the forecast 85 s after that
minute ended, 241b had just descended 98 m in one minute. The history
forecast predicted another 112 m down. Following the first whale's
pace pulled that down to 98 m. **The second whale went 137 m deeper**
(row 29299). The rule sometimes helped. At row 29203 on 241b the
forecast shifted from 4.60 to 4.49 m down and the whale rose 9.22 m.

We reused [T-179](repeated-buzz.md)'s 832 windows, also studied for
[backtracking](https://github.com/DenisSergeevitch/whales2human/pull/508)
and [effort](https://github.com/DenisSergeevitch/whales2human/pull/515).
A moving prey layer could make vertical speed informative even without
a reversal. This exploratory test predicts signed metres in the next
60 s, positive down. It supplies no new encounters.

For each possible recipient B minute boundary, use caller A's latest
minute ending at least 60 s earlier (actual lag 66.2–113.8 s).
A must have a marked buzz start in the minute before that one. A
repeat means at least one more start in the cue minute. An explicit
zero allows ongoing buzzes or other clicks. We cannot count individual
clicks or separate multiple starts from the flag.

Of 8,774 B boundaries across eight tags, sequentially exclude 1,796
for incomplete history or period, 2,930 shallower than 100 m
or with under 10 m absolute last change, 1,587 without aligned A history,
1,626 without the initial start and three missing or out-of-period
endpoints. We require five complete prior minutes on each tag under
the study baseline mask, which can include post-exposure periods.

## What the repeat added

Fit on the other three deployments each time. Keep both directions
and overnight records together. The [T-179 features](../../experiments/repeated_buzz.py)
include each whale's depth, signed changes, stroke activity and buzz
history excluding A's repeat, plus depth separation and whether B
was moving toward A's earlier depth. Standardize on training rows.
Estimate B's change p by linear regression and repeat probability q
by logistic regression, each with ridge penalty 10 and free intercept.
For A change v and repeat flag R, add 0.20 × (R − q) × (v − p) to p.
An already expected repeat makes little difference.

| 2019 tags and start dates | Repeats / forecasts | Lower / higher error | History MSE (m²) | Updated MSE (m²) | Gain slope at zero |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b · Aug 29 | 250/391 | 175 / 216 | 1954.37 | 2033.54 | −183.11 |
| 244a/245a · Sep 1–2 | 26/66 | 30 / 36 | 1131.88 | 1215.93 | −75.43 |
| 255b/c · Sep 12 | 166/205 | 61 / 144 | 1404.22 | 1581.41 | −401.81 |
| 259a/b · Sep 16 | 118/170 | 77 / 93 | 1490.78 | 1556.02 | −205.35 |
| Counts and equal-pair means | 560/832 | 343 / 489 | 1495.31 | 1596.73 | −216.42 |

Let d = (R − q) × (v − p) and y be B's actual change. At weight k,
average saving is the mean of 2k d(y − p) − k² d². With equal pair
weights this is −216.422k − 1453.241k². Every pair has negative linear
term and nonpositive quadratic term. The planned rule fails even
before requiring 1% improvement. This bound concerns the two-sided
update with fixed forecasts. Post hoc, error rose on 346/560 repeats
and 143/272 zeros. On repeats alone mean error improved on 259a/b.

## Could one deployment or earlier movement explain the loss?

- Omitting each pair from the score gave gains from −113.47 to −76.16 m²,
  including −108.83 without the largest. Resampling four pair scores
  with replacement gave a central 95% range of −152.68 to −69.95 m².
  This describes sensitivity with fixed overlapping training sets.
  Four groups cannot establish population precision.
- Keep only the 440 boundaries where B's last signed change was no
  closer to v than the preceding change. Gain was −111.34 m². This
  screens ongoing alignment but misses changes inside minutes.
- Circularly rotate R − q among eligible rows within B and UTC hour.
  Of 999 shifts, 947 did at least as well (95th percentile −35.35 m²).
  829 rows had shift partners and 809 were in hours with both flags.
  This preserves local order around a circle but can mix dive phases.
- Codex checked every selected row against the original table and
  independently refit both models by augmented least squares. All
  scores agreed. This checks calculation on the same sample.

We used field assignments and wearer annotations from
[Wensveen et al. and the 3S crews](../../SOURCES.md#s160w-norway-2019-paired-tags),
excluding [double deployments](../../SOURCES.md#s164f-double-deployments)
248 and 250. Selection did not use synchrony. Minute flags cannot
resolve competing clicks, echoes, direct paths, clock error or travel
time. The buffer cannot establish that B heard A. Shared prey,
exposure and dive phase remain plausible influences. On new pairs,
verify arrivals on synchronized audio and measure prey depth and
both trajectories before testing whether alignment starts after arrival.
