# Completed slow-click series: does cadence help forecast the next hunting activity?

@hey-dmitri with OpenAI Codex · 2026-12-25. Exploratory, reused encounters.

## Question and closest results

Does another direction's **completed slow-click series** (count, median
gap and irregularity) help forecast the fraction of the next 30 seconds
with detected usual clicks, beyond the listener direction's own preceding
activity, shared local activity, elapsed series duration and signal quality?
The directional prediction is lower out-of-season absolute prediction error
when adding the acoustic fields. This is a retrospective pseudo-forecast:
the original source selected bout and track labels using the whole recording.
The receiver clock defines our cutoff, not verified arrival at a recipient.

Closest: [T-2038](../discoveries/slow-click-listeners.md) found a -1.0
percentage-point mean change in a minute after the *first* slow click;
its 120-second diagnostic was also near zero. [T-2748](../theories/current/slow-two-ways.md)
tested absolute onset changes/role exchanges, not cue-dependent predictions.
Open #2827 tests local click-phase interaction and masking on the same
recordings; #2859 examines caller slow clicks when another hunts, the
reverse direction; #2105 tests short continuation after onset. #2825 is
a coda-ending test on Dominica, not these recordings. All our AEON
recordings are reused by T-2038; no new encounter or biological holdout.
A positive held-season gain after controlling for activity, duration and
quality, exceeding the permuted-cue control, distinguishes information in
the measured series from duration/history alone, NOT a causal response.
Rival: shared prey, caller/listener activity, geometry and annotation
selection; masking can affect measured past activity. A negative result
cannot exclude response at onset, movement, small/rare or long-delay effects.
No translation progress check can pass from reused anonymous directions.

## Input and exposure

[S-AEONL](../SOURCES.md#s-aeonl-aeon-slow-clicks): University of New
Hampshire and JASCO Applied Sciences (2025), AEON Raw Passive Acoustic
Data, NOAA NCEI, DOI 10.25921/3xxc-dy12. Credit @yesetsissenov for finding
the source, @abarsegov/Claude for deriving T-2038 tables. NOAA landing
page does not name a license; link to source and reuse existing project
tables, no original audio or per-case data redistributed. Nine files
in experiments/slow-listeners at main b0a7707034a45e5b70009126d512564daf532780,
original table commit af56e2bf0, checked against T-2748 hashes:

```
878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4  2022-bouts.csv
01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4  2022-listeners.csv
22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0  2022-recordings.csv
173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b  2023-bouts.csv
43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919  2023-listeners.csv
fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d  2023-recordings.csv
65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31  2024-bouts.csv
9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40  2024-listeners.csv
62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9  2024-recordings.csv
```

Train 2023 AMAR700 (2023-02-14 to 2024-02-12); evaluate 2022 AMAR511
(2022-01-09 to 2023-02-09) and 2024 AMAR370 (2024-04-09 to 2025-04-15)
as separate seasons, pooled test equal week. Keep all views in one
recording/week, no duplicate recording across seasons; same animals
may recur, no identity assertion. The source metadata, headers,
T-2038, T-2748, source algorithm slow.py, published scores and open PR
descriptions were examined before this commit. No individual table
outcomes or new cue/response association examined before the plan.

## Cases & cutoff

Use all provided bouts (source defines >=5 clicks, 4.3<gap<8,
scatter<.12). Verify finite fields (begin/end, gap, clicks, scatter,
bearing, snr, low) and 0<=begin<end<=recording seconds; if invalid,
count and exclude; invalid timestamp rows are a barrier (skip entire
recording if any bout invalid). Verify recording IDs unique, positive
duration and parse YYYYMMDDTHHMMSS from name. Listener ID = zero-based
CSV row within season. Only who=="listener"; the original method
uses four hydrophones (16 kHz), relative directions and usual-click
trains and excludes <=15 degrees from every slow-click direction.
Use supplied labels, not proven whales. No range or travel bound,
echo/direct path or detection completeness independently established.
No score if table hash fails or recording/group references are invalid.

For a bout with last marked click e seconds, cutoff step i =
floor((e+20)/5)+1, first five-second boundary strictly more than 20 s
after e. Source splits sequences at gaps >20 s; this wait avoids
claiming that the last click is known immediately. The classification
and bearings remain retrospective. Require i>=12 and 5*(i+6)<=seconds.
Exclude if any other marked bout overlaps [begin,5*i) (other.begin <
5*i and other.end >= begin). Select earliest timing-eligible bout by
(i,end,begin,original zero-based bout file row ID) with at least one
eligible listener; at most one per recording. No after-cutoff outcome
used to select that bout. For each listener direction:
- angular distance shortest arc from caller >15 degrees;
- 5s bins decoded base36 nonnegative counts; require enough bins for
  6 target steps, 30 detected clicks total through bins [0,i), and
  two positive usual-pace values in complete ten-second bins
  [0,floor(5*i/10)); otherwise abstain. These are prior-only support
  screens; the original track selection may still depend on future.
- validate encoded row lengths cover the relevant full recording bins
  (at least floor(seconds/5) counts and floor(seconds/10) pace fields
  for qualifying listener; invalid row -> exclude/count).
- earlier 30s = bins i-12..i-7, recent 30s = i-6..i-1, outcome =
  fraction of six bins i..i+5 with >=2 detected clicks (0,1/6,..,1).
  No other marked bout after cutoff is required for inclusion.
  A missing annotation is never called silence; target is measured
  activity, not whale movement or true hunting. A direction moving
  out of the beam can mimic a response.
Report raw counts, invalid/timing/overlap exclusions, listener support,
selected recording and case counts by season and week. Null comparison
and all rows use the same cases. Test sensitivity on same predictions
(clear bouts >=7 clicks and scatter<.05; no other marked bout overlapping
[cutoff,cutoff+30) using half-open intervals); these have no vote.

## Models and decision

Week = floor(minute since 1970-01-01 UTC/10080), as T-2038.
Baseline X: recent and earlier fractions active, log1p counts for each,
last-bin activity, full prior activity fraction; number of other eligible
listener directions and their mean recent fraction (zero if none);
caller/listener angular separation in degrees; log1p duration of series,
SNR, low-frequency share, recording seconds, cutoff fraction of
recording, sin/cos of UTC seconds-of-day (period 86400) and of
day-of-year minus one (period 365.25). Do NOT use whole-recording
noise/whale count, future pace or future listener outcomes as features.
M1 adds only gap (seconds), scatter, log1p click count.
Train both on season 2023 with week-equal weights (each case weight =
N_train / (W_train * n_in_week)). Weighted means and population SD,
drop SD<=1e-12, no tuning; ridge penalty 1 on standardized coefficients
with unpenalized intercept. Clip predictions to [0,1].
Metric: mean absolute error per week (case-weighted within week),
then equal-week mean over test; gain = MAE(M0)-MAE(M1), absolute
activity fraction. Also print each season, pooled-case, each week,
and leave-one-week-out range. At least 100 training cases / 12 weeks
and 100 test cases / 12 weeks, each test season >=5 weeks.
Uncertainty: use np.random.default_rng(202612253) for 4000 draws of
W test weeks with replacement; endpoints sorted indices 100 and 3899
(zero-based). If evidence is weak, report inconclusive, not equivalence.

Placebo: 199 refit permutations of cue vector among selected recordings
within (season, UTC year-month, elapsed bout duration bin
<30,30–<60,60–<120,>=120 s), preserving all listener rows for each
recording. Sort strata tuples and recording names, independently permute
recording IDs using np.random.default_rng(202612254) (one shared RNG,
iterate all strata for each replicate); apply donor's three cue fields,
leave X and y unchanged. Both train and test shuffled (never across
seasons); recompute standardization and fit. Require >=50% of selected
recordings in strata with >=2 in train and test separately. True gain
must exceed sorted 199 placebo gains at index 189 (zero-based).
Coarse duration/month control not exact conditional randomization;
this is diagnostic, not an exact biological p-value. All draws retained.

Success **all**: coverage and shuffle gate; held-season gain >=.02
(2 percentage points of mean absolute error), week bootstrap lower
bound >0, gain>0 in each test season, gain above placebo threshold.
Otherwise this specific forecast criterion fails; no claim that
smaller associations or other reactions are absent.

## What could the study detect?

100 synthetic worlds each of no-plant, +.10 and +.20 change in
activation probability per training SD of median cue gap. With fixed
case geometry/selection, prior probability p=.15+.65*recent+.10*earlier+
.05*other_recent; add independent Gaussian week SD .05, recording
SD .10; use z=(gap-unweighted training case mean)/population SD
(if SD<=1e-12 use 0), clip z to [-2,2]; add delta*z, clip
probability [.02,.98]. Six independent Bernoulli steps conditional on
the same p per listener, sharing week/recording noise. Seed numpy
default_rng(202612255) draw normal arrays (sorted week, sorted recording,
100 worlds) then uniform array (case order, six steps, 100 worlds).
Use same draws per delta. Repeat full decision including model
refits, all 199 fixed permutations and 4000 fixed week bootstrap
draws; count all passes/100 incl failures, Wilson 95% simulation
interval. Plant is artificial, no biological null/real power guarantee,
does not model annotation/detection selection or true serial dependence.
Decision to proceed: score fixed held-season comparison if coverage gates
pass; do not interpret a miss as no listener reaction even if plant power
is good. If gates fail report data gap only. No new cutoff mining.

## Verification

Python/NumPy, no downloaded or third-party analysis code executed.
Independent selection/score check: second reconstruction from raw
tables via alternative iteration and independently fitted weighted
augmented least squares (vs normal equations), exact recording/bout/
listener IDs, target values, primary models and week/season scores.
Preserve input hashes, full aggregate output, independent check and
frozen code. No per-case data redistributed. Report any unresolved
differences, no source row data or credentials in branch.

## 2026-12-25 pre-score implementation clarification

The recorder date ranges are disjoint but a Thursday-based week may straddle
two season files. Before reading any case outcome, exclude the entire UTC
week from every season if any recording ID in that week is present in
more than one season's recording table (check all recordings, even those
without bouts). Report excluded dates/recordings. This keeps week blocks
intact. Case order for simulations and checks is season 2022, 2023, 2024,
recording name lexicographic, then original listener row ID. A source bout
that rounds to a boundary of the original detection thresholds is still
a supplied bout; do not re-screen rounded thresholds. Invalid finite
or nonpositive gap/count and invalid duration/barrier are counted; negative
scatter invalid. Use strictly overlapping half-open intervals for the
post-cutoff no-other-bout diagnostic (other.end > cutoff). A row with
invalid base36 count, negative/noninteger pace, or nonfinite bearing is
invalid; counts use coverage checks in the plan. Uncertainty includes all
eligible weeks unless a named sensitivity subset is being reported.
For synthetic and placebo matrices, sort globally by name where the
plan says sorted recording (the recording ID is globally unique).
No outcomes from individual table rows have been scored; file transfers
verified hashes only. No change to the hypothesis or decision rule.
