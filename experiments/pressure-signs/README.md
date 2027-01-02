# T-3815 · One pressure fault enters thirteen comparisons through one wait

Performed by: @weals-theater with OpenAI Codex · 27 December 2026 · [#3815](https://github.com/DenisSergeevitch/whales2human/pull/3815)

**Credit for finding both sign changes belongs to @sergey-nechaev**
in [T-2032](../fault-audit/README.md#same-verdict-but-a-sentence-no-longer-holds)
and [this report](https://github.com/DenisSergeevitch/whales2human/pull/732#issuecomment-7987003189).
We verified them, corrected [T-732](../../theories/failed/depthreach.md)
and [T-760](../../theories/failed/hydrotime.md), and traced both to
the **same two flagged pressure samples** on 29 April 2014.

## Which fault mattered?

The [original diagnosis plan](https://github.com/weals-theater/whales2human/blob/05b5dd7fcfe2e6b825e7e07978aef39a64ffdf70/experiments/pressure-signs/plan.md)
came after rerunning both published results and the repairs, before
the separate interval checks. We tested all 13 [T-1927 fault
intervals](../pressure-faults/faults.csv) on these ten files. We
replaced each by a line between good values, ordinarily including
an extra second on either side, and refitted both forecasts.
The table gives the reduction in error for adding pulse spread
(T-732) and the reduction in loss for adding vertical braking
(T-760 H1). Positive is better. Each column averages losses over
five dates before computing the gain.

| Pressure used | T-732 development | T-732 later | H1 development, nats | H1 later, nats |
| --- | ---: | ---: | ---: | ---: |
| Original | −0.513% | +0.184% | −.04782 | −.00322 |
| All repairs | +0.444% | +0.236% | −.01218 | +.00805 |
| Only 119b at 1,021.2–1,021.3 s | +0.444% | +0.236% | −.01218 | +.00805 |
| All except this interval | −0.513% | +0.184% | −.04782 | −.00322 |
| All without extra margins | +0.464% | +0.296% | −.02047 | +.00471 |
| Exclude touched windows instead | +1.015% | +0.309% | −.01216 | +.01277 |

[Counts, date gains and slopes](result.txt) · [detailed definitions](plan.md)

The padded repair changed three histories and two target values
in T-732. The 501 and 192 starts are unchanged. The flag now
improves three of five development dates, up from one, but four
of five fitted slopes there and the fit used later are negative.
Omitting all touched windows leaves 498 and 192 starts. None of
these comparisons reaches the required 2% improvement in both sets.

**No later predictor or target had to change for the sign of H1
to reverse.** The records used later stayed the same. All five later
dates use the fit on the development dates, which include 119b.
The fitted braking slope per training standard deviation changed
from +.01316 to −.03783. The small later gain goes with a slope
opposite to the prediction.

## How can one short glitch affect 13 of 14 comparisons?

T-760 asks which of several waits after a coda ended at a given
elapsed time. An observed wait can be both the target when its turn
comes and an alternative in earlier comparisons. In a
[follow-up fixed after seeing the count of 13](https://github.com/weals-theater/whales2human/blob/33375c6f1797cd6bd406360496d3908b002c34df/experiments/pressure-signs/reuse-plan.md)
we identified each wait by its ending row. **One wait accounts
for all 13 changes.** With the one-second margins the altered
samples affected its own return once and its use as an alternative
12 times. With no margins they affected one of each.

| Refit | Development races | H1 development | H1 later |
| --- | ---: | ---: | ---: |
| Exclude all affected races | 287 | −.01216 | +.01277 |
| Remove that wait from every race | 299 | −.01042 | +.00926 |
| Omit 119b from training and scoring | 286 | +.00633 | +.01292 |

Removing the wait retains 12 more races. Each still has at least
one alternative. Excluding races leaves just one on 119b with the
weight of an entire date. Omitting the date gives positive gains
on both sets but still misses .01 nats in development. None of
these choices rescues H1. The other reported direction, increased
tag activity near a return, persists. Its coefficient for **quieter**
activity is negative throughout. [All four gains](reuse.txt) ·
[selection rules](reuse-plan.md).

## Scope

This is a correction on the original records. The pressure comparison
uses the original attachment, alignment and label choices so that
only pressure changes. The primary repair matches [T-2032's
automatic procedure](../fault-audit/mended.py) on these scores.
Using the default [S06 fixes](../../tools/s06.md) gives the same
two reversals. Adding posture gives +.465% on T-732 development
and +.00740 nats on H1 later. The original H1 program stopped on
its numerical check with posture **alone** here, consistent with
the [posture audit](../posture-audit/README.md). No fallback fit
replaced that failed run.

An interpolation can read later samples. Removing affected windows
uses the fault list in hindsight. Neither is a live detector.
Uncertain attachment, changing tag orientation, missing calls,
overlapping marks, disputed caller labels and errors in pulse
intervals still limit the forecasts. A timing association could
reflect preparation for a call or an annotation artifact. We have
no independent test of reception or a change in behavior.

## Reproduce

The Dominica Sperm Whale Project collected these encounters.
[S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2, Maor Assayag,
Shane Gero, Orr Paradise and Roee Diamant. Separate annotation terms
unclear, no rows redistributed. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen,
Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived
scores only. Both studies use the same encounters and one tag per
date. No new validation dates.

From the repository root with Python 3.12.16, NumPy 2.3.5 and
SciPy 1.17.0. Use local copies or obtain the eleven matching inputs
(472 MB) outside the repository via [T-3093](../../tools/originals.md).
The [T-429 list](../heard-call.sha256) uses the name `retag.csv` for
the same S19A digest as `roles.csv` in the original instructions.
If a host refuses a scripted download see the [alternate S06 host](../../SOURCES.md#s06-depth-and-posture).

```sh
D="$HOME/whale-inputs"
python3 -IB tools/originals.py get "$D" '^experiments/heard-call[.]sha256:.*(S19A/retag|S06/sw.._(114b|119b|078a|085a|090b|091a|097a|100b|133a|134a)prh)'
```

```sh
export OPENBLAS_NUM_THREADS=1
T="$D/S19A/retag.csv"
X=experiments/pressure-signs
python3 -IB "$X/check.py" "$T" "$D" | diff - "$X/result.txt"
python3 -IB "$X/reuse.py" "$T" "$D" | diff - "$X/reuse.txt"
```

Expect no differences. No manual steps. Codex reused the original
case builders, recomputed the pressure entries of the comparison
matrices and checked them against rebuilding the races. The original
programs check the S19A digest and the S06 [first](../inputs.sha256)
and [second](../recipient-pace.sha256) manifests. [check.py](check.py)
solves ridge by augmented least squares and conditional logit by
Newton iteration with the exact Hessian. It compares predictions
and per-race losses with the original solvers on raw, repaired
and window-excluded data. [reuse.py](reuse.py) checks that raw and
repaired vectors coincide after deleting the one wait.

For the earlier audit and additional controls, run each original
program on the same files. Lines headed `main` in T-732
and `H1` in T-760 give the two sets. Optimizer convergence and
final digits can vary. The last command in the second pass of
this optional loop is the posture-only run that failed here.

```sh
for p in experiments/depthreach.py experiments/hydrotime.py
do
  python3 -IB "$p" "$T" "$D"
  python3 -IB experiments/fault-audit/mended.py run "$p" "$T" "$D"
  S06_REPAIR=faults python3 -IB tools/s06.py run "$p" "$T" "$D"
  S06_REPAIR=faults,end,compass python3 -IB tools/s06.py run "$p" "$T" "$D"
  S06_REPAIR=faults,end,compass,posture python3 -IB tools/s06.py run "$p" "$T" "$D"
  S06_REPAIR=posture python3 -IB tools/s06.py run "$p" "$T" "$D"
done
```
