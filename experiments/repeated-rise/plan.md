# Does a cluster of codas predict a lower chance of rising?

1 January 2027 · @AlexandrYZ with OpenAI Codex · exploratory follow-up to T-5480

Closest is [@khakhulin #5480](../rise-clock/README.md) on **all the same
six Dominica dates below**. If repeated calls signal continued activity at
depth, reducing the probability of rising only after **two or more** other
codas should beat the same reduction after **any** such coda, after a
minute-old cluster and without regard to calls. General overprediction of
rises or persistent bout activity could otherwise look like a useful cue.

The [listener guide](../../theories/current/listener-summary.md),
[#5417](../rise-prefix/README.md), [#5480](../../theories/failed/rise-clock.md)
and their published outcomes including example rows were visible. I checked
the log, sources, failures, open PRs (including [#5563](https://github.com/DenisSergeevitch/whales2human/pull/5563)
on preceding calls and paired depth errors) and the
[request register](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No unused sample claimed. I checked the local S19A header and digest but
have not joined counts or scored these rules. This audit can separate
a bad choice of adjustment size from a failure of the entire family on
published forecasts. It cannot bound a biological response or pass a
progress check.

## Freeze the cases, change only the correction

Use all 194 numeric case lines of [results.txt](../rise-clock/results.txt)
at 25d66829f3, SHA-256
`ef6972e76cc8291955548b1be08bd3adce5ac64bb4c54ccaca53c4adc6a84808`.
The tick, side, low_gain, pre_gain and seven-decimal B probability are
fixed data. No new sensor selection, training or tuning. See the
[parent plan](../rise-clock/plan.md) and [pins](../rise-clock/inputs.sha256).
Keep all overlapping windows, individuals and S01/S19A reannotations of
each date together. The parent held each date out in turn. All are spent.

| Date | S06 tags (suffix) paired to same S19A suffix | Use |
| --- | --- | --- |
| 2014-04-29 | 119a, 119b | Reused |
| 2015-03-02 | 061b | Reused |
| 2015-03-19 | 078a, 078b, 078c | Reused, no eligible ticks on 078c |
| 2015-03-26 | 085a | Reused |
| 2015-03-31 | 090a, 090b | Reused |
| 2015-04-10 | 100b | Reused |

Time t is 10 times the tick in tag seconds. The parent required covered
10 Hz pressure from t−310 through t+30 within attachment and fault
limits, finite acceleration for the last 100 samples, depth 10–400 m
with range ≤2 m at whole seconds from t−30 through t, and a listed
coda of either role ending in (t−310,t−10]. Side +1 means the first
ten-sample run ≥2 m away from depth at t within the next 300 samples
was shallower. Score it as 1, deeper first or neither as 0. B already
uses pressure history, acceleration, both prior mark counts and a
current wearer mark. Inherit the parent's pressure masks and early
stop for skipped time on 078c. No body angles or wall-clock joins.

Recount from [S19A](../../SOURCES.md#s19a-retagged-deployment), hash in
the parent pins. Match swYY_DDDx to swDDDx, header line 1. Count each
nonblank Focal = 0 row with nClicks ≥3 except lines in
[S5064R](../../SOURCES.md#s5064r-s19a-repair-list), using the
[repository pins](../rise-clock/repo.sha256). Use binary64 TsTo + Duration
as the nominal end. Count in (t−10,t] and (t−70,t−60]. Check exact
agreement with the parent current presence flag. Two ends are the
minimum repeat, possibly different whales. Treat annotation as available
at the end. No listed mark does not establish silence.

A is a putative nonwearer, B's movement is measured on the receiving
tag. Labels may depend on loudness and later information. No verified
individual, direct path, separation of echoes, clock or filtering delay
bounds or arrival before movement. This is prediction from annotations
only. No split across recorders or claim that A was heard. Repeated
whales, shared dive state and changing detectability remain possible.

## Test and attempted refutation

Use p = published B. Multiply p by 1−d for ticks selected by each rule,
otherwise leave it alone. Primary d = 1/5, a ten percentage point change
at even odds, large enough to move a marginal warning. Compare:

- R, at least two current other ends
- H, history alone (no change)
- A, any current other end
- L, at least two other ends a minute earlier, preserving local activity
  while breaking the immediate alignment
- G, every tick, testing generic overprediction

Use mean squared probability error, equal ticks within tag, equal tags
within date and equal dates. Require R to beat **each** rival strictly
on all ticks. Require ≥4 dates with R and ≥4 with exactly one current
end for interpretation, else inconclusive. A main tie or loss with
support retires this fixed prediction. A win must survive all the checks
below or remain inconclusive. No test of an absent listener response.

- Delete each date from scoring, keeping published probabilities fixed.
  Also thin within tag in time order, taking the first and then the
  first at least 30 s from the last kept. Recompute weights per subset.
- Separately restrict to low_gain = 1 (less than 0.5 m gained from the
  deepest point in each trailing ten seconds at t and t−10). Count
  pre_gain = 1 among R (same 0.5 m threshold just before the earliest
  current other start). The forecast concerns remaining movement.
- Separately shift other ends by −1 and +1 s for both counts as clock
  stresses. Separately drop S19A line and other_line from both
  tools/shared-clicks.csv and tools/coda-pairs.csv when counting.
  These perturb only the correction, never the population or history.
  Each check needs R and singletons represented and strict wins.
- Analytic challenge, no second forecast. For every selector X compute
  a = weighted sum over X of 2p(p−y), b = weighted sum over X of p².
  Gain over H is d(a−db). Intersect the strict linear conditions
  a_R−a_X > d(b_R−b_X) for all rivals over 0 < d ≤ 1, overall and
  across all checks. Report bounds, even if empty. This tests whether
  changing size alone could save the rule. No inference beyond these
  fixed predictions.

Run `python3 -I experiments/repeated-rise/score.py "$CALLS"` with the
external S19A CSV. Report counts, losses, date influence and every
changed forecast with outcome, including misses at probability ≥0.5.
Check a synthetic singleton and repeat, boundaries and invariance to
future marks. Independently re-bin and recompute the main comparisons.
Stop after this audit. A biological test needs new paired recordings
with separate callers, verified arrivals, comparable activity and
pressure histories ending before the first arrival.
