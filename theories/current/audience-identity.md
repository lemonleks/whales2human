# T-446 · The number of annotated other voices did not predict the clan's identity coda

*Earlier title (before review 5): "Does a larger calling audience bring the
clan's identity coda?"*

**Status: inconclusive (exploratory).** Owner @Takexito · [#446](https://github.com/DenisSergeevitch/whales2human/pull/446) · [Frozen plan](../../experiments/audience-identity-plan.md) · [Scorer](../../experiments/audience_identity.py) · [Independent check](../../experiments/audience_identity_check.py) · [How to rerun](../../experiments/README.md#audience-size-and-the-identity-coda)

## In plain words

Sperm whales in the Eastern Caribbean "EC1" clan share a coda, three
evenly spaced clicks after two slower ones (written 1+1+3), that marks
their clan more clearly than any other coda
([Gero, Whitehead and Rendell 2016, S24G](../../SOURCES.md#s24g-identity-cues)).
If that coda serves to say "I belong to this clan" to listeners, a whale
might use it more when more other whales are calling around it.

We asked: when more distinct other voices had just finished a coda on a
tagged whale's recorder, was the tagged whale's next coda more often a
1+1+3, beyond what its own recent codas and the other whales' coda types
already predicted?

**Counting annotated other-voice labels added no held-out skill once the
whale's own recent codas, the amount of other-voice calling and the other
voices' 1+1+3 share were known. The pooled rise in raw counts is not
evidence about audience size: each of its steps tracks something else
(annotation coverage, copying and recording date, two bouts).**
*Earlier version of this sentence: "Raw counts point that way, but the cue
added no skill once the whale's own recent codas and the other voices'
1+1+3 share were known."*
The data are compatible with anything from halving to doubling the odds
per extra label: the date-cluster-robust 95% interval for the odds ratio
per extra label is **0.48–2.20** (post hoc). The planted-effect check
shows that this design would miss a moderate effect (odds × 1.5 per
extra label on top of the base model) most of the time, so this does not
rule an audience effect out.

Related: [#189](https://github.com/DenisSergeevitch/whales2human/pull/189)
used 1+1+3 as a cue for reply timing. [#128](https://github.com/DenisSergeevitch/whales2human/pull/128)
tested whether several voices preceded a listener's dive, a quorum idea
from [Bousquet et al. 2011 (S-BQ11)](../../SOURCES.md#s-bq11-quorum-calls).
Coda-type copying was tested in [#252](https://github.com/DenisSergeevitch/whales2human/pull/252)
and [#317](https://github.com/DenisSergeevitch/whales2human/pull/317). Here
the identity coda is the outcome and the number of calling voices is the cue.

## What was tested

- **Caller:** any annotated non-wearer voice on the tag (`Focal` = 0).
  These role labels are local to a deployment, and no identity is claimed.
- **Recipient:** the tag wearer (`Focal` = 1) on EC1 tags. sw103a is EC2
  in S01 and was excluded, and sw133b has no wearer labels.
- **Prediction time t0:** the first click of the wearer's next coda.
  Every feature uses only codas whose last click is known and at or
  before t0.
- **Cue:** `voices`, the number of distinct non-wearer labels among
  non-wearer codas that ended in `[t0 − 60 s, t0]` (capped at 3).
  `voices = 0` means "no annotated other-voice coda ended in the 60 s".
  It does not mean the wearer was alone or the sea was silent. Throughout
  this page, "voices" means **annotated labels, not verified whales**:
  one whale split into two labels cannot be excluded (see
  [review 5](#voices-are-annotated-labels-not-verified-whales-post-hoc)).
- **Outcome:** whether that next coda is `1+1+3` (`guy_coda_type`).
- **Base model (rivals):** whether the wearer's previous coda was 1+1+3,
  the wearer's 1+1+3 share in the window, the log count of other-voice
  codas and the other voices' 1+1+3 share (copying). This is a ridge
  logistic regression (λ = 1, standardised) scored by leave-one-date-out
  log loss. All tags of a date share a fold.
- **Predicted direction:** more voices → more 1+1+3. A negative
  association counts against the hypothesis.

## Cases and exclusions

Cases are wearer codas, not animals. **1,423 candidate wearer codas** =
47 not on an EC1 tag + 281 duplicate in target + 315 wearer already
calling + 67 no recent own coda + 57 feature unknown + 77 duplicate in
history + **579 retained** (the scorer prints this by tag).
The 315 "wearer already calling" exclusions are one stretch: the rest of
the sw061b deployment (see below).

- **Cross-view duplicates:** 457 rows are flagged (a wearer coda with the
  same click count and every gap within 2 ms on another same-day tag,
  with both sides flagged). Blocking any case whose target or 120 s
  history touches a flagged row **removed 331 cases** (44 of them with
  two or more voices). 2014-04-29 keeps 2 of 113 candidates and 2015-04-01
  keeps 21 of 110.
- **"Wearer already calling", 315 on sw061b:** the frozen plan excludes
  a case if any earlier wearer coda has an end after t0 or an unknown
  end, with no time limit. sw061b has two wearer rows with unknown ends
  (file lines 182 and 396, one with 54 clicks, so only 40 gaps are
  stored). Every later sw061b coda is therefore excluded. **So the
  primary sample contains no sw061b case after file line 182 (tag clock
  7,196 s): all 315 sw061b wearer codas from there to the end of the
  deployment (25,087 s) are excluded for this reason alone, not because
  of anything about those codas.** sw061b keeps 74 primary cases, all
  at or before line 182. (Stated explicitly after review 5,
  @siriusfreak.) Our first run
  used a 120 s limit that the plan does not state. The independent
  checker found the difference (see [the correction](#correction-after-the-first-run)).
  Both versions are reported. After review, a third reading bounds an
  unknown end at the coda's first click + 10 s, the repository's REACH
  convention (post hoc, see [review revision](#review-revision-2026-12-21)).
- Retained: 579 cases, 355 of them 1+1+3. By `voices`: 0: 78, 1: 418,
  2: 74, 3: 9. The dominant tag for `voices ≥ 2` is **sw100b, with 25 of
  83 such cases**.

## Result beside the comparison

The 1+1+3 share at each `voices` level, stratified by date and tag (counts are identity codas / cases):

| Date | Tag | 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- | --- |
| 2014-04-16 | sw106a | 0/7 | 8/26 | 0/3 | 0/8 |
| 2014-04-16 | sw106b | 0/5 | 6/21 | – | – |
| 2014-04-24 | sw114b | 2/8 | 14/16 | – | – |
| 2014-04-29 | sw119a | 2/2 | – | – | – |
| 2015-03-02 | sw061b | 7/12 | 21/56 | 3/5 | 0/1 |
| 2015-03-19 | sw078a | 0/3 | 23/28 | 10/10 | – |
| 2015-03-19 | sw078b | 0/7 | – | – | – |
| 2015-03-19 | sw078c | 3/7 | 0/6 | – | – |
| 2015-03-26 | sw085a | 3/8 | 104/134 | 9/9 | – |
| 2015-03-31 | sw090a | 1/3 | 41/44 | – | – |
| 2015-03-31 | sw090b | – | 1/1 | 11/11 | – |
| 2015-04-01 | sw091a | – | 8/13 | 4/4 | – |
| 2015-04-01 | sw091b | – | – | 2/4 | – |
| 2015-04-07 | sw097a | – | 2/11 | – | – |
| 2015-04-10 | sw100a | 9/9 | 10/10 | 1/1 | – |
| 2015-04-10 | sw100b | 0/2 | 14/20 | 23/25 | – |
| 2016-04-24 | sw115b | – | 0/4 | 0/2 | – |
| 2016-05-12 | sw133a | 0/3 | 0/15 | – | – |
| 2016-05-13 | sw134a | 1/2 | 12/13 | – | – |
| **all** | | 28/78 (35.9%) | 264/418 (63.2%) | 63/74 (85.1%) | 0/9 (0%) |

Pooled, the share rises from 0 to 2 voices. **This pooled gradient is
not the result and does not measure audience size.** The post hoc
diagnostics in [review 5](#what-the-pooled-gradient-measures-post-hoc)
show that 0 → 1 is mostly annotation coverage and is already in the base
model by construction, 1 → 2 runs with copying and date (stratified odds
ratio 1.11, 95% CI 0.27–4.61), and the 3-voice 0/9 comes from two sw106a
bouts (8 cases) and one sw061b case. Within dates the pattern is
mixed: sw106a goes the other way and sw100a is all 1+1+3 at every
level. In the fitted model the rise is carried by the rivals. The
wearer's own previous coda has coefficient +1.34 and the other voices'
1+1+3 share +0.52 (standardised).

| Gate (plan) | Primary (579 cases) | Pass? |
| --- | --- | --- |
| G1 direction: `voices` coefficient > 0 overall and in every fold | +0.0159 overall; positive in 9 of 13 folds (−0.141 to +0.141) | fail |
| G2 held-out skill | log loss 0.3067064653 with the cue vs **0.3032428915** without (gain −0.00346 nats per case); 0 of 4 eligible dates improved | fail |
| G3 within-tag rotation null (10,000) | S = +0.4076, p = 0.671 | fail |
| G4 drop the dominant tag's date (2015-04-10) from training and test | gain −0.00210, coefficient −0.141 | fail |
| Power: odds × 1.5 per extra voice planted (plan: 20 replicates) | "supported" in 15% (3 of 20) | below the planned 80% |
| Power, post hoc: 200 replicates (the first 20 are the plan's) | "supported" in **7.5%** (15 of 200); each gate alone: G1 70%, G2 32.5%, **G3 12.5%**, G4 38% | below 80% |
| Reverse effect planted (odds ÷ 1.5) | "supported" in 0 of 20 (plan); **1 of 200** (post hoc) | see below |

**Verdict: inconclusive.** All four gates failed. Because power was
only 15% (7.5% over 200 replicates, post hoc), the plan's rule does not
allow "refuted". With 200 replicates, the planted reverse effect passed
all four gates once (0.5%). The plan asked that it never be "supported".
So the direction safeguard is not absolute, although a reverse effect
passed in 1 of 200 runs and the planted effect in only 15. This does not
affect the verdict, because the real data fail all four gates.

**Sensitivity: the first run's 120 s rule (812 cases, 307 on sw061b).**
The coefficient is +0.132 and positive in all 13 folds. The held-out
gain is still negative (−0.00176), 3 of 5 eligible dates improved,
rotation p = 0.379, and without 2015-03-02 the gain is −0.00520. Power
was 10%, so this version is also inconclusive. Here the dominant tag is
sw061b, with 100 of the 177 cases that have two or more voices. Without
its date the coefficient stays positive (+0.069), but held-out forecasts
still get worse.

**Post hoc sensitivity after review: an unknown end bounded at first
click + 10 s (812 cases).** The repository's REACH convention (from
[#403](https://github.com/DenisSergeevitch/whales2human/pull/403)) treats
a coda with an unknown end as finished 10 s after its first click. The
longest stored S19A `Duration` is 3.453 s, and both scripts assert that
every stored `Duration` is below 10 s. Under this bound, only 4 sw061b
cases are "wearer already calling". Every case within 120 s of the two
unknown-end rows still abstains as "feature unknown" (plan step 5), so
the retained cases are **the same 812 as under the 120 s rule**. All
numbers are identical: gain −0.00176, coefficient +0.132 (13 of 13
folds), p = 0.379, power 10%. **Inconclusive.**

## Review revision (2026-12-21)

A pre-publication review raised three points. We checked each against
the frozen plan, which stays unchanged. None of them changes the
primary analysis or the verdict.

1. **Unknown coda ends on sw061b (315 cases).** Plan step 3 says "its
   last click is after t0 **or unknown**", with no time limit. Excluding
   these cases is the plan as written, not an implementation bug, so the
   primary stays at 579 cases. The REACH = 10 s bound is added to both
   scripts as a labelled **post hoc** sensitivity, with self-tests.
   Result above: 812 cases, inconclusive. It is the same case set as the
   first run's 120 s rule.
2. **Truncated `sw061b00` label.** S19A labels 838 sw061b rows
   `sw061b00`. Matching Tag + exact `TsTo` to the
   [S01](../../SOURCES.md#s01-dominica-dialogues) dialogue table splits them
   into sections sw061b002, 003 and 004 (74, 724 and 40 rows, none
   unmatched). This does not matter here. Both scripts place codas on
   the tag clock (`TsTo`, which never decreases along sw061b) and never
   read `REC`. The sections are 629 s and 2,735 s apart, longer than the
   120 s history, so no case's window or history spans a boundary.
   Applying the split would change no case, so the analysis is
   unchanged. [`audience_identity_sections.py`](../../experiments/audience_identity_sections.py)
   (post hoc check) prints these facts.
3. **Zero stored gaps.** 14 S19A rows have a stored 0 among their first
   `nClicks − 1` gaps. The plan says an end is unknown when a stored gap
   is non-positive and that missing gaps are never filled with 0. Both
   scripts already do exactly that, so the primary is unchanged. As a
   **post hoc** sensitivity, a row is recovered when its first
   `nClicks − 1` positive stored gaps exist and add up to `Duration`
   (within 1e-9 s). That holds for 11 rows (file lines 110, 156, 182,
   465, 555, 1644, 1645, 2860, 3313, 3368 and 3641). Lines 396 (54
   clicks), 1637 and 1802 stay short and keep unknown ends. Line 182 is
   one of the two sw061b wearer rows behind the 315 exclusions. Once it
   is recovered, only line 396 still blocks the later sw061b codas under
   plan step 3. The duplicate flags are unchanged (457 rows).

All readings, same seed, gates and power check. Only the first row is
the plan's primary. The others are sensitivities, and the last three
were added after review (post hoc).

| Reading | Retained | `voices` coef. (folds > 0) | Gain (eligible dates improved) | Rotation p | Without dominant date: gain, coef. | Power, 20 (plan; earlier version) → 200 replicates (post hoc) | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Primary: plan as written** | 579 | +0.0159 (9/13) | −0.00346 (0/4) | 0.671 | −0.00210, −0.141 | 15% → 7.5% | **inconclusive** |
| First run: 120 s step 3 | 812 | +0.132 (13/13) | −0.00176 (3/5) | 0.379 | −0.00520, +0.069 | 10% → 9.0% | inconclusive |
| REACH = 10 s (post hoc) | 812 | +0.132 (13/13) | −0.00176 (3/5) | 0.379 | −0.00520, +0.069 | 10% → 9.0% | inconclusive |
| Zero-gap recovery (post hoc) | 710 | −0.0323 (2/13) | −0.00236 (1/5) | 0.675 | −0.00596, −0.008 | 5% → 15.0% | inconclusive |
| Recovery + REACH (post hoc) | 913 | +0.0825 (12/13) | −0.00171 (4/5) | 0.315 | −0.00596, −0.008 | 25% → 19.0% | inconclusive |

No reading passes G2, G3 or G4, and none reaches the 80% power that
"refuted" needs. Under every reading the held-out gain from the cue is
negative. The verdict does not change. For each reading, the
scorer's and checker's case tables are byte-identical.

## Post hoc diagnostic: how much within-tag contrast is there? (third-party review)

Added after a third-party review comment on #446 by @vezmenov, who
independently reproduced the 457 flags, the 579 retained cases and the
per-level counts. This section is **post hoc** and descriptive. It fits no
model and changes no gate, case or number above. The scorer prints it right
after the primary verdict, and we recomputed every count with our own code.

**Exact matching on the base predictors.** We grouped the 579 primary cases
by tag and the exact values of the four base predictors: the last own coda
being 1+1+3, the wearer's 1+1+3 share as a reduced fraction, the number of
other-voice codas (before the log) and the number of those that are 1+1+3
(equivalent to their share given the count). That gives 364 strata.
`voices` varies in only **7 strata (19 cases)**, three on sw078a and four on
sw106a. Both `voices` and the outcome vary in only **1 stratum (4 cases)**.
These are sw078a file lines 1439, 1441, 1444 and 1445 (header = line 1),
with own share 1, eight other codas and six of them 1+1+3. The two-voice
case is 1+1+3, and so are two of the three one-voice cases. The four sw106a
strata are all non-1+1+3 at 1, 2 and 3 voices. The other two sw078a strata
are all 1+1+3. Exact matching is strict, but it shows that the fitted
`voices` contrast comes almost entirely from pooling across histories that
differ in other ways. It adds no within-tag support for the hypothesis.

**Distinct labels versus concurrent calling.** `voices` counts distinct
labels, and the codas need not overlap in time. Using half-open
[first click, last click) intervals on the same completed other-voice codas:

| Histories | Cases | Two labels overlap in time | 1+1+3 with overlap | 1+1+3 without overlap | Distinct overlapping row pairs | Most labels calling at one instant |
| --- | --- | --- | --- | --- | --- | --- |
| `voices` = 2 | 74 | 25 | 20/25 | 43/49 | 11 | 2 |
| `voices` = 3 | 9 | 8 | 0/8 | 0/1 | 3 | 2 |

So only 25 of the 74 two-label histories show two labels calling at once,
and those 25 reuse 11 overlapping row pairs. No three-label history needs
three simultaneous sources by this timing check. This does not invalidate
the label count, which the plan defined. It does mean that `voices` mostly
measures distinct labels in turn, not a concurrently calling audience.

**The verdict is unchanged: inconclusive.** No earlier number changed.

## Review 5: independent recount by @siriusfreak (2026-12-21)

A third-party review on #446 by @siriusfreak recounted the analysis from
the frozen plan with their own code. They reproduced the primary funnel,
the outcome table, both log losses to 10 decimals, the gates and every
sensitivity. We checked each of their further points with our own code.
The plan file is unchanged. Every addition below is **post hoc** and
labelled as such in the scorer output.

### Wording of the duplicate rule (clarification, no number changes)

- The plan says a duplicate needs "every stored gap within 2 ms". Both
  scripts compare the **first n − 1 gaps**, the ones that belong to the
  coda. Read the plan's phrase as "the first n − 1 gaps".
- S19A file line 3608 (sw119b, 5 clicks) carries a stray `ICI40 = 6.95`
  beyond its four real gaps. It is the only row with all first n − 1 gaps
  positive and a non-zero stored value after them. The other 11 such rows
  are the zero-gap rows of review revision point 3.
- Read literally (all 40 stored columns compared), the rule flags 455
  rows instead of 457 (lines 3513 and 3608 drop out). One case moves from
  "duplicate in target" (281 → 280) to "duplicate in history" (77 → 78).
  The 579 retained cases and every statistic are unchanged. The scorer
  prints this as a post hoc wording check.

### What the pooled gradient measures (post hoc)

The reviewer asked that the pooled 36% / 63% / 85% gradient not be the
headline, because each step measures something other than audience size.
We agree, and the title and summary sentence above were reworded. The
scorer (and, for the coverage and odds-ratio counts, the checker with its
own code) prints these post hoc diagnostics after the primary verdict.

- **0 → 1 voice is "any annotated other-voice coda".** `voices = 0`
  exactly when no other-voice coda ended in the window, which is also
  exactly when `oth_log = 0`. So the base model already encodes this step
  by construction. corr(`voices`, `oth_log`) = 0.69. Replacing `oth_log`
  by `voices` in the base model gives almost the same held-out log loss
  (0.3033530614 vs 0.3032428915). The step is also largely a **coverage**
  effect. 51 of the 78 zero-voice cases have t0 outside the span from the
  first to the last other-voice coda start in their recording section
  (S19A `REC` before `_`), and 12 lie in sections with no other-voice
  annotation at all. Keeping only cases with t0 inside that span, the
  1+1+3 share is 15/27 (55.6%) at 0 voices, 260/404 (64.4%) at 1, 63/71
  (88.7%) at 2 and 0/4 at 3. The 0 → 1 step shrinks from 27.3 to 8.8
  percentage points.
- **1 → 2 voices runs with copying and date.** Mantel–Haenszel odds
  ratios of a 1+1+3 target, 2 vs 1 voices, with Robins–Breslow–Greenland
  95% intervals:

  | Stratified by | Odds ratio (95% CI) |
  | --- | --- |
  | nothing (crude) | 3.34 (1.71–6.53) |
  | the wearer's previous coda (`own_prev`) | 3.17 (1.11–9.10) |
  | plus the other voices' 1+1+3 share (0 / in between / 1) | 2.08 (0.71–6.11) |
  | plus date | 1.11 (0.27–4.61) |

  Unpenalised, the `voices` coefficient (per voice, log odds) is +0.63
  alone, −0.08 with `oth_log` and +0.02 in the full M1. These data cannot
  separate the number of voices from copying and date, the plan's
  strongest rival (shared bout context and copying; see
  [S131S](../../SOURCES.md#s131s-coda-matching-study) on coda overlap and
  matching). The reviewer's
  values (3.33, 3.16, 2.09, 1.10, CI 0.27–4.57) agree to rounding. Their
  share classes may differ slightly from ours.
- **3 voices is 0/9 from two bouts.** Eight of the nine cases come from
  two sw106a bouts (S19A `Bout` 2: lines 3262–3265, `Bout` 8: lines 3324,
  3326, 3328, 3330) and one from sw061b (line 182). This "drop" to 0%
  is two bouts, not a pattern.

  *Added 29 December 2026 by @sergey-nechaev
  ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
  with [two faults in the rows of
  S19A](../../experiments/s19a-rows/README.md) repaired no coda lacks its
  end any more, and the 315 later calls of sw061b are no longer shut out.
  The share after three voices is then 71 of 103, from 12 bouts (71 of 101
  with [every click listed once](../../experiments/s19a-rows/README.md)
  only). All five readings of this page become one, with 945 cases: gain
  −0.00124, rotation p = 0.448, power 25%. The verdict stays inconclusive.

### "Voices" are annotated labels, not verified whales (post hoc)

The cue counts distinct S19A `Whale` labels. The reviewer pointed out that
labels need not be distinct whales, and we reproduced their check. For
each coda we take the median of its positive S19A IPI values (ms), and
for each label the median over its codas.

- In the window, **41 of the 83** cases with two or more labels have two
  labels whose median IPIs differ by less than 0.05 ms. The same-whale
  range across deployments in
  [#71](https://github.com/DenisSergeevitch/whales2human/pull/71) is
  0.000–0.058 ms. (1+1+3 in those 41: 27/41; in the other 42: 36/42.)
- On sw106a, over all its codas, labels 1, 2 and 4 have median IPIs of
  2.838, 2.850 and 2.831 ms. The two tagged whales sw106a and sw106b
  (label 1 on each) differ by only 0.008 ms (2.838 vs 2.829; the reviewer
  reports 0.009).
- IPI similarity does not prove that two labels are one whale. Whales of
  similar size have similar IPIs. But it means the label count cannot be
  read as a count of whales. We now write "annotated labels" where it
  matters. The plan's cue definition, which already said "annotated
  voices only", is unchanged.

### Uncertainty (post hoc)

- **Interval for the cue.** In the unpenalised full M1 (base predictors
  plus `voices`, unstandardised), the odds ratio per extra label is 1.02.
  With a sandwich variance clustered on the 13 recording dates and the
  CR1 small-sample factor, its 95% interval is **0.48–2.20** (0.49–2.13
  without the factor; the reviewer reports 0.48–2.19). This says more
  than the power figure alone: these data cannot tell a halving from a
  doubling of the odds per extra label.
- **"Moderate" means** odds × 1.5 per extra label on top of the base
  model's fitted probabilities, which is the effect planted by the plan's
  power check.

### Power with more replicates (post hoc)

The plan's power check uses 20 seeded replicates. The reviewer asked for
more. The scorer now runs 200. The seeded stream is sequential, so its
first 20 replicates are exactly the plan's 20, and the plan's figures
(used for the verdict rule) are unchanged.

| Reading | Plan: 20 replicates (earlier version) | 200 replicates | G1 / G2 / G3 / G4 alone | Reverse supported (200) |
| --- | --- | --- | --- | --- |
| Primary (579) | 15% | 7.5% | 70% / 32.5% / 12.5% / 38% | 1 |
| 120 s step 3 (812) | 10% | 9.0% | 81% / 48.5% / 20.5% / 36% | 0 |
| REACH = 10 s (812) | 10% | 9.0% | 81% / 48.5% / 20.5% / 36% | 0 |
| Zero-gap recovery (710) | 5% | 15.0% | 80.5% / 43.5% / 24.5% / 38.5% | 0 |
| Recovery + REACH (913) | 25% | 19.0% | 85% / 54% / 42% / 39.5% | 0 |

The reviewer's own 200-replicate figures (10%, 12%, 14.5% and 20%,
different random streams) are in the same range. Every reading stays far
below the 80% that "refuted" needs. The verdict rule is unaffected.
The one reverse-effect pass in the primary is discussed under the gate
table.

## Correction after the first run

The scorer was committed before it touched the data and run once. The
checker (written by a separate agent from the plan text alone, with its
own `Decimal` parser, selection loop and Cholesky-based Newton solver
for the same penalised objective) found that plan step 3 has no time
limit, while the scorer only looked back 120 s. We changed the scorer to
follow the plan text and kept the 120 s version as a labelled
sensitivity. With the plan's rule, the two programs' 579-row case tables
are byte-identical. Every coefficient, both log losses (10 decimals),
the per-date gains, G4 and S also agree. With the 120 s rule, the
checker's throwaway variant matched the scorer's 812 cases and log
losses. The verdict is the same under both rules. This checks the
calculation (same analyst team, same data), not the biology.

## What this cannot show

- **Strongest limitation: power.** Once the wearer's own recent codas are
  known, the cue varies little within dates. Cases with two or more
  voices are few (83) and concentrated on a few tags. A moderate audience
  effect (odds × 1.5 per extra label, on top of the base model) would
  pass the gates only 15% of the time in the plan's 20 replicates and
  7.5% in 200 (post hoc). This is the power of all four gates together.
  The rotation test G3 is the most restrictive single gate in every
  reading (12.5% primary, 20.5% for 812 cases, 24.5% for 710, 42% for
  913). The date-cluster-robust 95%
  interval for the odds ratio per extra label is 0.48–2.20 (post hoc,
  [review 5](#uncertainty-post-hoc)).
- `voices` counts **annotated labels**, not verified whales. In 41 of
  the 83 cases with two or more labels, two labels in the window have
  median IPIs within 0.05 ms, inside the same-whale range of
  [#71](https://github.com/DenisSergeevitch/whales2human/pull/71). One
  whale split into two labels cannot be excluded. Segments where annotators
  separated more voices may differ in recording quality or distance.
  Missing annotation makes the count an undercount.
  Coda ends that cannot be computed (more than 40 clicks or a stored
  zero gap) drive most of the 315 "wearer already calling" and 57
  "feature unknown" exclusions in the primary. With recovery and REACH,
  those counts fall to 2 and 20 (see the
  [review revision](#review-revision-2026-12-21)). It cannot create a
  positive link, but it can hide one.
- Role labels are local to each tag, and the 2014–2016 tags overlap S01
  and every earlier S19A study. These are not independent encounters.
- The fitted rivals (own repetition, other voices' type share) are
  *consistent with* copying or shared bout context explaining the raw
  rise. Overlapping and type matching of codas in Dominica exchanges were
  described by
  [Schulz, Whitehead, Gero and Rendell 2008 (S131S)](../../SOURCES.md#s131s-coda-matching-study).
  The reviewer's name for this rival, *chorusing* (more 1+1+3 when the
  group calls more), is the same as the plan's bout-context rival. It is
  our framing, not a claim we take from that paper. This test does not
  identify that cause. Nothing here shows that
  the wearer heard the other voices or chose its coda for them.

## Next decisive test

Fully annotated recordings where the audience changes for reasons other
than the bout itself, such as a second social unit joining or leaving.
These should come from at least five EC1 wearers. Freeze the same model
and gates and require at least 200 cases with two or more voices, with
no tag supplying more than a third of them.

Following the third-party review above (@vezmenov), the next sample
should also require **within-recording contrasts at comparable call
counts**: cases on the same tag where `voices` differs while the number
of other-voice codas and their 1+1+3 share are matched. Report how many
exactly matched strata vary in `voices` and in the outcome. It should
also report concurrent calling (overlapping intervals) separately from
distinct labels.
