# Do interior clicks help recover weak endpoints?

Synthetic methods experiment by @eugeneasib with OpenAI Codex, 2026-12-31.
See the [frozen plan](plan.md) and [interpretation](../../theories/current/joint-edges.md).
The unit is one background group across all conditions and counterfactuals.
One complete four-channel window is available per decision. This is an
offline test. The last sample in the window can affect the answer.

## Scope of the local follow-up

The [local endpoint experiment](local/plan.md) is **development only**.
Its [development output](local/dev.txt) is separate from the 400-group
J2 versus H400 test reported here. No held-out results for the local
experiment are included in this PR. The commands below reproduce the
parent experiment and do not require the `local/` directory.

## Replay

Use a clean checkout with LF line endings, CPython 3.12.7, NumPy 2.3.5
and SciPy 1.16.3. From this directory run the following commands with
assertions enabled. No downloads or external inputs are used by the scripts.
The expected summary files are already present. Replay checks them for
equality and refuses to overwrite local arrays. Keep the three generated
NPZ files local. For an independent run use an empty output location
containing just the code, checks directory and plan, then compare the text
reports. Source hashes cover plan.md and the reader and score modules in
this directory. The separate boundary tests do not enter inference.

```sh
python -m checks.boundaries
python run.py check
python run.py dev
python score.py dev
python run.py test
python score.py control
python score.py primary
python score.py cost
python score.py edges
python score.py drift
```

Expect 4, 80 and 400 groups checked. Only the first two methods enter the
development cap comparison. No settings are learned. The [development
comparison](dev.txt) found zero pair gains and losses for J1 relative
to H400 in every cell. [Control](control.txt) fixes H400 before
[primary scoring](primary.txt). All secondary reports use the saved calls.

* [Cost](cost.txt) matches the number of false full calls over 4,000 single
  deletions per condition and family. Thresholds depend on these controls.
  Intervals keep those thresholds fixed. Results diagnose ranking only.
* [Edge attribution](edges.txt) evaluates candidate-only correct pairs.
  `survived` counts groups with all four endpoint errors at most four samples
  and no complete call on any of the four matched endpoint deletions.
  `survived_minus_lost` debits every lost pair. It is intentionally asymmetric.
* [Drift](drift.txt) shows changing frequency and adjacent-channel slope
  together. Even and odd index the lower and higher amplitude bands.
  The plan misnamed the alternating strata. [The reader freeze](https://github.com/eugeneasib/whales2human/commit/6d5502b92aeea5f84ed52ce7626d4ec25b56a695)
  corrected this before any simulation. Base frequency is tabulated
  separately at the generator midpoint of 3,385 Hz. Neither split trains
  a reader. Noise-only and ends-only controls are shared between families.

## Denominators and independent checks

Each group has 6 modes times 30 views. Each family has two complete targets,
two swaps and ten deletions per mode. The row order is shuffled before
processing, then restored after the calls. `conditions.py` independently
rebuilds the signal using the clocks, masks, noise and pulse parameters.
The scalar path in `reader_check.py` reconstructs the maxima and assignments
without calling the batch reader. It checks 720 implementation windows and
four shuffled windows per later group across all five methods.

C, R and W mean correct with six interval signs, refusal including partial
report, and wrong. CC is a pair. With 400 groups the count denominators
are 400 for CC, any wrong group, each direction, one-sided groups,
background and ends alone. They are 800 for refusals, swaps summed across
directions and each omission position. Accuracy and span use issued calls.
`s12` through `s34` count sign mismatches on those calls. All signs are
computed on estimated timestamps, with exact equality as a third sign.

`recount.py` recomputes every joint table and gate with scalar loops.
Bootstrap intervals use the same 10,000 within-amplitude group draws.
The two implementations use direct group indexing and frequency weights.
`intervals_pp` gives percentile limits in percent. Contrast arrays give
change, lower and upper limits in percentage points. Recompute the minimum
over the four primary cells inside each draw. A point mass at zero only
describes the resampled observations. Only J2 versus H400 is primary.

## Reuse

Synthetic [S4955M](../../SOURCES.md#s4955m), @eugeneasib (2026),
repository MIT terms. [T-5263 source](https://github.com/eugeneasib/whales2human/tree/c126a0c5a745e02204899a5908014d4268f3bb64/experiments/robust-peaks)
supplied scenes.py, estimate.py, d3.py, independent.py and peak_audit.py
unchanged, plus the H400 front end and scoring conventions. Inputs use
fresh PCG64 streams. No recordings, individual observations or field
outcomes. One simulated source, no separate echo or second-source test.

## Whole-pair upper bounds (post hoc)

Even perfect selection of one complete answer from five readers misses 360/400 in all ten distorted conditions. The best reaches 342. The J2 versus L counts tighten the retrospective bounds. Test recovery of pairs missed by all five on fresh backgrounds. [Calculation, exact inputs and replay](pair-ceiling.md). The original protocol and scores stand. <!-- w2h50-M03 -->
