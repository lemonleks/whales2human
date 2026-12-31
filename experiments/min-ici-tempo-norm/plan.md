# Does the shortest gap still compress after removing each coda's tempo?

31 December 2026, @antonakulov with Codex. Exploratory follow-up to T-4569
([theory](../../theories/current/min-ici-refractory-floor.md),
[plan](../min-ici-refractory-floor/plan.md), [scorer](../min-ici-refractory-floor/score.py)).
The published outcomes, methods, source headers and fault documentation are known.
This plan precedes new scores. The closest study uses exactly these encounters.
Its pooled reference mixes fast and slow codas. A falling minimum could reflect
shorter gaps throughout longer calls. In fact its synthetic compression example
scales every gap. A negative excess slope surviving removal of any common
multiplier within a call would separate the two accounts under this reference.

## Inputs

SHA-256, checked before scoring. First five relative to external WHALES_DATA_DIR
(default ~/whales2human-inputs), rest relative to repository root. Credits,
access and terms in [SOURCES](../../SOURCES.md#which-recordings-overlap).
Use the parent JSON only as a replay check. Do not execute the parent scorer.

```text
96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf  S02/pacific_coda_data.csv
67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71  S782M/data_MedSpermWhales_AnalysedCodas.csv
53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45  S01/DominicaCodas.csv
7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d  S03/codasp.galapagos.20260423.csv
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S19A/dswp-2014-2016-retagged-maor-2025.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  tools/coda-pairs.csv
ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049  tools/known-faults.csv
cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494  experiments/s19a-rows/rows.csv
32d2ebd36868c73c2266019e06201053fb3e0e76f0fdda3da5c75227b2667bd8  experiments/min-ici-refractory-floor/results.json
b6c2bb0bc7d01465fb78a9918887e57e73c0b49d065b6f0ba08c65f9bc0fc6b5  experiments/min-ici-refractory-floor/score.py
```

## Same rows and group boundaries as the full analysis

One complete annotated coda, assessed retrospectively after its last click.
No forecast, behavioral outcome, horizon, listener, verified caller, training
split or held-out encounter. Use all eligible dates including repeated animals,
sites, sensors and partial views. Dates can recur across cohorts. Keep S19A
separate throughout because it reannotates Dominica recordings in S01. No
independent replication or progress check. No inference from unmarked silence.

Read UTF-8 with optional BOM, strip fields. For S01 and S19A remove the second
mark in each coda-pairs link (table DominicaCodas or S19A respectively, header
line 1, use nonzero click_twice line else larger of line and other_line).
Use int(float(nclicks or nClicks)) as in the scorer, 4 through 10 clicks.
Require all first k = n - 1 ICI fields finite and >= 0.015 seconds, ignoring
later columns except in S03. Keep the first row per cohort, date, n and
ordered vector rounded to six decimals (Python round). Score unrounded gaps.

- S02 FP, PALI, PO, REG, RI, SH, SI by clan_name, valid YYYY-MM-DD only.
  Keep coarse days as in the primary result, ignore coda numbers and row order.
- S782M BAL, HEL by loc, clean codacontam ignoring case, valid year/month/day.
  Exclude codanum 135-148, 278-279, 1029-1030, 1032-1038, 2976,
  3090-3092, 3095-3096, 5917, 6101 (inclusive).
- S01 EC1, EC2 by Clan, no CodaType ending in -NOISE ignoring case.
  Valid day/month/four-digit year, slash or hyphen. The nine available
  intervals limit coverage. Do not repair other count errors in this replay.
- S03 GAL2023, valid YYYYMMDD. Infer k from the nonblank prefix of ICI1-25,
  requiring every remaining field blank.
- S19A_FOCAL, Focal exactly 1.0, Tag length >= 2, group by Tag without final
  letter. Ignore unreliable dates, absolute clocks, voice numbers and histories.
  Focal is a label with possible errors, including shared clicks and echoes.

Apply four additional masks **to retained S19A rows**, singly and in union,
without replacement or repairs. Refit even the reference after deletions.
Report flagged focal rows before the parent filters and losses afterwards.
From [known faults](../../tools/known-faults.csv), remove sw106a (sw14_106a)
with TsTo > 30625 seconds (coda-after-tag-off), both ends of any S19A link
with two focal labels in the original file including partial links
(coda-two-wearers), and [listed lines](../s19a-rows/rows.csv) with multiple
space-separated counts in clicks (s19a-joined-codas) or twice > 0
(s19a-click-twice). Count overlaps once in union. This tests deletions only.

## Estimator and uncertainty

First reproduce the full raw-seconds reference. Then divide every gap g in
each coda by its own arithmetic mean (primary), or by its median (secondary,
average middle pair for even k). No further threshold. In **each** scale,
pool all retained gaps separately per cohort, one vote per gap. For sorted
distinct values v, let S(v) be the fraction >= v and S'(v) the fraction > v.
For k = 3 through 9 calculate the exact expectation for independent draws
with replacement, E(k) = sum ln(v) [S(v)^k - S'(v)^k]. Regress
ln(min gap) - E(k) on x = ln k within dates. For controls also estimate
unadjusted ln(min), ln(arithmetic mean), ln(max) in seconds and ln(max)
minus its symmetric expectation (replace >=, > by <=, <). Show unadjusted
ln(min/mean) to distinguish rescaling the response from changing the reference.
Check whether all three absolute slopes are negative, pooled and by cohort.
Also pool paired differences (mean-normalized adjusted minus original
adjusted, subtracting slopes within each bootstrap draw before taking SD).
No secondary score changes the decision.

For each date d sum squared centered x to obtain w and products of centered
x with response to obtain s. Slope = sum s / sum w. Effective dates have
w > 1e-15. Use the parent's sorted ISO dates or tag-days and cohort IDs.
Seed Python Random with the unsigned big-endian first eight bytes of SHA-256
of UTF-8 `20261228:boot:full:<cohort>` or `20261228:perm:full:<cohort>`.
Restart streams by outcome and mask. Draw D dates with replacement by
randrange(D), all D retained dates, 2000 times. Refit the reference with
date multiplicities on every draw, skip total w <= 1e-15. Report sample SD
and linear percentile 95% bounds at (Bvalid - 1) times .025 and .975.
For minimum excess slopes also report two-sided sign-flip p on effective
dates, fixed fitted reference, 10000 draws of getrandbits(1) per date
(1 positive), (1 + count absolute signed sum >= absolute observed sum
minus 1e-15) / 10001. Refit dropping each effective date, report extremes.

Use all 12 primary cohorts with >= 3 effective dates and positive finite
bootstrap SE. DerSimonian-Laird random effects separately per outcome.
For inverse variance weights a and weighted mean b, Q = sum a(beta - b)^2,
df = K - 1, tau² = max(0,(Q - df)/(sum a - sum(a²)/sum a)),
I² = max(0,1 - df/Q) (zero if Q zero). Reweight by 1/(SE² + tau²).
Pooled SE = inverse square root of total new weight, normal 95% bounds
at +/-1.96 SE and two-sided normal p. Repeat omitting each cohort (LOCO).
This audits the full endpoint only, without terminal or grid subsets.

## Frozen decision on persistence of minimum-specific compression

Require the same counts, per-cohort adjusted slopes and bootstrap SEs and
pooled adjusted slope, CI and p as the parent JSON (absolute tolerance 1e-8,
including separate S19A slope and SE). Input or replay mismatch stops scoring
as an error. Missing eligible primary cohorts in the normalized fit imply
INCONCLUSIVE. Otherwise use the mean-normalized adjusted minimum only, in order.

1. PASS if upper 95% bound < 0, p < .01, at least 8 of 12 slopes negative
   and every LOCO pooled estimate negative.
2. FAIL if PASS misses and the lower 95% bound exceeds -0.169370333641469,
   excluding even half the published excess on this scale. Half is a
   practical benchmark fixed from the known estimate, not a biological limit.
3. INCONCLUSIVE otherwise. Lack of significance alone cannot establish loss.

Normalization constrains gaps jointly, especially for short calls. The pooled
i.i.d. comparator does not enforce that constraint. A reversal cannot prove a
physiological floor, causation or absence of a smaller effect. Next test on
independent dates with a null that also normalizes every simulated call.
