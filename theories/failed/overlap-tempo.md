# T-435 · No 5% slowdown when the wearer starts into another whale's clicks; smaller effects inconclusive

@Takexito · [#435](https://github.com/DenisSergeevitch/whales2human/pull/435) ·
[frozen plan](../../experiments/overlap-tempo-plan.md) ·
[scorer](../../experiments/overlap_tempo.py) ·
[checker](../../experiments/overlap_tempo_check.py) · parent
[T02 shared rhythm](../current/shared-rhythm.md) · closest earlier test
[#328](https://github.com/DenisSergeevitch/whales2human/pull/328)

**Verdict: failed for the planned 5% slowdown (refuted under the frozen
gates). Smaller effects of 1–3% are neither shown nor excluded.** Sometimes a
tagged sperm whale started a coda within half a second of another whale's
click. Its coda was then **+0.90%** slower than its own previous coda with
the same number of clicks, compared with codas that had no other-voice
click annotated in that half second. The 95% date-bootstrap interval was
−0.87% to +3.83% with the frozen seed (post hoc, median over 200 seeds:
−0.88% to +4.13%). In this sample, adding the cue did not improve held-out
forecasts (gain −3.86 × 10⁻⁵ in squared log tempo). The within-tag
permutation gave p = 0.13. A synthetic 5% slowdown passed the same gates in
18 of 20 trials, so the test could detect a 5% slowdown, and the frozen
rule returns "refuted". That rule speaks only to the planned 5%. A [post
hoc detectable-effect check](#what-size-of-effect-this-sample-can-detect)
shows that the date-level sample has 80% power only at about +4% to +4.6%.
The planned gates pass a planted 1%, 2% or 3% slowdown in 11%, 36% and 70%
of runs. A slowdown of 1–3% is therefore not excluded, and neither is a
small speed-up. A [post hoc
missed-click check](#post-hoc-missed-click-sensitivity), added after review,
shows that the +0.90% is not a clean tempo bound. Cue cases more often have
the gap pattern of a lost click, and without those cases the contrast
reverses to −0.71% or −0.91%. Two further [post hoc checks by
@vezmenov](#post-hoc-recognition-and-gap-recovery-checks) also leave the
verdict at failed. Requiring the other voice's second click by t0 gives
−0.40%. Recovering incomplete gap vectors gives +0.92% on 872 cases.

*Added 29 December 2026 by @sergey-nechaev
([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):*
with [every click listed once](../../experiments/s19a-rows/README.md) the
frozen rule still returns "refuted" (+0.89% on 889 cases, p = 0.11). With
the joined codas cut apart too it returns "inconclusive": on 905 cases the
cue then adds a little to held-out forecasts (gain +0.8 × 10⁻⁵, p =
0.042), but not without 2 March 2015.

*Earlier version of this page:* title "Starting into another whale's clicks
did not slow the wearer's coda" and "Adding the cue made held-out forecasts
worse … Effects of a few percent either way remain possible." Narrowed
after review by [@siriusfreak](https://github.com/siriusfreak): "refuted"
applies to the planned 5% effect only.

## The question

A recipient's next vocal move is the tempo of its own coda. We asked
whether that tempo depends on another whale's clicking at the moment the
recipient starts (t0 = its first click).

- **Recipient:** the tag wearer (`Focal` = 1 on its own tag, [S19A](../../SOURCES.md#s19a-retagged-deployment)).
- **Cue:** a non-wearer coda that began before t0 has a click in
  `[t0 − 0.5 s, t0]`. Only marks at or before t0 are used. The comparison
  group has **no annotated other-voice click in the 0.5 s**. That does not
  mean the water was silent.
- **Outcome:** `y = ln(mean gap of the target) − ln(mean gap of the
  wearer's latest same-count coda that ended in the previous 60 s)`.
- **Prediction:** slower (y larger) after the cue, as in the "repair"
  idea of #328.
- **Rival:** shared bout context. A placebo marks another voice's
  clicking 3.0–3.5 s before t0, using only marks up to t0 − 3 s.

## Who was scored

Cases are wearer codas, not animals. All 1,423 wearer rows on 22 labelled
tags (14 dates) were candidates. `sw133b` has no wearer labels. Every
candidate is counted once:

| Reason | Cases |
| --- | ---: |
| target end unknown (over 40 clicks or a non-positive gap) | 2 |
| too few clicks (< 3) | 0 |
| duplicate in target (cross-view flag) | 281 |
| wearer already calling at t0 | 17 |
| no recent own baseline | 219 |
| cue or placebo unknown (unknown-end row) | 48 |
| duplicate in history | 30 |
| **retained** | **826** |
| total | 1,423 |

The cross-view duplicate rule flagged 457 rows. A wearer coda matches a
row on another same-day tag when it has the same click count and every
gap is within 2 ms. Both rows are flagged. The rule removed **271
cases**, 55 of them cue cases, that would otherwise have been retained.
Two selection steps look past t0. Both are stated in the plan. The
duplicate rule compares the target's full gaps. "Wearer already calling"
(17 cases) excludes a target that starts while a wearer coda that began in
the previous 60 s still has clicks after t0, or has an unknown end (see
[plan clarifications](#plan-clarifications)). The baseline also looks past t0, which the
review pointed out. It is chosen by the target's eventual click count,
and that count is known only once the coda ends. Every comparison here
is therefore **conditional on the eventual click count**. It is not a
forecast made at t0 alone. Of the 826 retained cases, 253 are cue cases. **124 of them (49%) come
from one tag, sw061b (2015-03-02)**. Dates come from the S01 `Date`
column of each tag's codas.

**Clustering** (added after review by [@siriusfreak](https://github.com/siriusfreak);
files from the S19A `REC` column, bouts from its `Bout` column within each
tag). The 253 cue cases come from 18 tags, 13 dates, **56 recording files**
and 69 tag bouts. The 826 retained cases come from 106 files and 126 bouts.
On sw061b, the 124 cue cases fall in 11 files and 24 bouts, and **one file,
`sw061b00`, holds 85** of them. That file is a third of all cue cases. The
effective sample for the cue is therefore far smaller than 253 codas. It
is closer to a few dozen bouts, and the date-level uncertainty above is
the honest unit.

## Prior work

The frozen plan lists the repository PRs it checked (#328, #42, #177,
#319, #104 and others). It did not cite the published study of overlap
itself, and it did not name tempo convergence as a rival. *Added after review by [@siriusfreak](https://github.com/siriusfreak):*

- **Schulz, Whitehead, Gero and Rendell (2008)**, [Overlapping and matching
  of codas in vocal interactions between sperm whales](https://doi.org/10.1016/j.anbehav.2008.07.032)
  ([S131S](../../SOURCES.md#s131s-coda-matching-study)). This is the
  published analysis of coda overlapping and matching in Dominica
  exchanges, and it discusses their communicative function. It is
  background only. The "repair" slowdown tested here is our hypothesis,
  not a claim of the authors. They treat overlapping as a regular part of
  exchanges. The plan's premise, that a whale adjusts its timing to avoid
  mixing clicks, does not come from their work.
- **Rival not addressed: tempo convergence toward the caller.** Sharma
  et al. (2024) ([S01](../../SOURCES.md#s01-dominica-dialogues)) describe
  "rubato", a gradual change in coda duration across consecutive codas.
  They report that whales in an exchange match each other's rubato. If the
  wearer drifts toward the overlapping voice's tempo, its coda would slow
  after a slower caller and speed up after a faster one. A one-sided
  "slower" contrast averages these together and can show nothing even when
  the wearer adjusts strongly. The frozen plan did not name this rival,
  and this test does not address it. A test of convergence would need the
  caller's own tempo relative to the wearer's baseline as the cue. That
  would be a new, separately frozen question.

## Plan clarifications

Added after review by [@siriusfreak](https://github.com/siriusfreak) on
#435. The frozen plan is unchanged. The scorer, written before the outcomes
were computed, implements two of the eligibility steps more narrowly than
the plan's literal wording. The plan does not state either reading, so the
frozen counts above depend on them:

1. **Step 4, "wearer already calling".** The scorer looks only at wearer
   rows that started in `[t0 − 60 s, t0)`. An unknown-end wearer row
   (over 40 clicks or a non-positive gap) counts as calling only if it
   started in that window. Read literally ("another wearer row started
   before t0 … unknown"), a single unknown-end row on sw061b would exclude
   every later sw061b coda. That gives **314** exclusions, all on sw061b,
   instead of 17.
2. **Step 6, "cue unknown".** The scorer excludes a case only when the cue
   or the placebo is still unsettled after all rows are read. A known click
   from another row in the window therefore settles the cue. Read row by
   row, each unknown-end row must settle both windows by its own clicks.
   That gives **58** exclusions instead of 48.

The literal readings, scored as a **post hoc sensitivity** with the frozen
gates and seeds:

| reading | wearer already calling | cue unknown | retained (cue) | Δ | date bootstrap 95% | held-out MSE M0 → M1 | p | power | verdict |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: | ---: | --- |
| frozen implementation | 17 | 48 | 826 (253) | +0.90% | −0.87% to +3.83% | 0.01654027 → 0.01657887 | 0.1306 | 90% | refuted |
| literal step 4 | 314 | 31 | 598 (154) | +1.31% | −1.29% to +4.49% | 0.01657999 → 0.01663284 | 0.1000 | 100% | refuted |
| literal step 6 | 17 | 58 | 816 (243) | +1.09% | −0.77% to +4.17% | 0.01664302 → 0.01666571 | 0.1036 | 95% | refuted |
| both literal | 314 | 33 | 596 (152) | +1.40% | −1.21% to +4.54% | 0.01658871 → 0.01663623 | 0.0896 | 100% | refuted |

Under the literal step 4 reading, sw061b loses most of its cases. The
dominant tag for G5 then moves to 2015-03-26. Under every reading G1 passes
and G2 to G5 fail. The frozen rule returns "refuted" each time. We keep the
frozen implementation as the primary score because it was committed before
any tempo was computed (53ce0389).

## Result beside the comparison

**Units.** y and Δ are natural-log ratios of mean gaps. Every percentage on
this page is 100 × (e^x − 1) of such a log quantity x. That includes Δ, its
bootstrap bounds, per-group means, the planted effects (ln 1.05 is +5%) and
the detectable effects. For small values the two conventions agree to two
decimals: Δ = +0.008986 is +0.90% either way. For larger values they differ.
sw100b's cue mean is 0.1409, which is +15.13% here and would be +14.09% as
100 × log. *Earlier version:* the convention was not stated. A reader could
take Δ as 100 × log but the per-tag figures as e^x − 1.

| | Value |
| --- | --- |
| Δ = mean y (cue) − mean y (no annotated click) | +0.008986 (+0.90%) |
| date bootstrap 95% (frozen seed, 2,000 resamples) | −0.87% to +3.83% |
| *post hoc:* date bootstrap 95%, median over 200 seeds × 2,000 (range of the upper bound) | −0.88% to **+4.13%** (+3.79% to +4.53%) |
| *post hoc:* date bootstrap 95%, one run of 200,000 resamples | −0.89% to +4.15% |
| cue coefficient, all dates (M1) | +0.008986; positive in 14 of 14 folds (G1 pass) |
| held-out MSE, own tempo only (M0) | 0.01654027 |
| held-out MSE, + cue (M1) | 0.01657887 (gain −3.86 × 10⁻⁵, G2 fail) |
| dates with ≥ 3 cue cases improved | 7 of 11 |
| within-tag permutation p (10,000) | 0.1306 (G3 fail) |
| *post hoc:* within-tag permutation p (100,000) | 0.1309 |
| placebo only (Mp) vs placebo + cue (M2) | 0.01657470 vs 0.01662394 (gain −4.92 × 10⁻⁵, G4 fail) |
| without 2015-03-02 (dropped from training and testing) | gain −6.48 × 10⁻⁵, b +0.0159 (G5 fail) |
| power: +5% planted on within-tag shuffled tempo | 90% pass G1–G3 and G5 |
| reverse: −5% planted | 0% pass; "supported" 0 of 20 |

The frozen bootstrap used one seed. Its upper bound of +3.83% lies near
the low end of the spread across seeds ([@siriusfreak](https://github.com/siriusfreak)'s
review). The seed-stable upper bound is **+4.13%**. The post hoc rows do
not change any gate, and the frozen values stay as the scored result.

Per tag (mean tempo change, cue vs no annotated click, then Δ):
sw100b +15.13% vs +1.89%, Δ +12.99% (13 cue cases); sw085a +2.66% vs
+0.96%, Δ +1.69% (33); sw061b +0.91% vs +0.74%, Δ +0.17% (124); sw078a
−1.72% vs +1.50%, Δ −3.18% (18); sw106b −9.92% vs −1.33%, Δ −8.71% (7).
The full table by date and tag is printed by the scorer. Δ is a difference
of mean log ratios. Its percentage is therefore not the difference of the
two group percentages (sw100b: 15.13 − 1.89 = 13.24, but Δ = +12.99%). *Earlier version:*
"The scatter is large and the signs disagree." A post hoc heterogeneity
check ([below](#post-hoc-diagnostics-interior-clicks-baselines-and-tags))
finds no more sign disagreement between tags than chance, so we no longer
stress it.

## What size of effect this sample can detect

Post hoc, added after [@siriusfreak](https://github.com/siriusfreak)'s
review. The frozen power check planted only +5%.

- **Date level.** 13 dates have both cue and other cases. The per-date Δ
  has SD 0.0577, so the SE is 0.0160. 80% power needs **+4.06%**
  (one-sided α = 0.05) or **+4.59%** (two-sided). With the bootstrap SD of
  Δ (0.0121) instead, 80% power needs +3.06% or +3.45%.
- **Planted effects.** We planted a slowdown on cue cases in within-tag
  shuffled y, with 100 replicates each and 500 shuffles per replicate:

| planted slowdown | pass G1–G3 and G5 | permutation p ≤ 0.05 only |
| ---: | ---: | ---: |
| +1% | 0.11 | 0.34 |
| +2% | 0.36 | 0.69 |
| +3% | 0.70 | 0.91 |
| +5% | 0.99 | 1.00 |

The permutation treats codas within a tag as exchangeable. Its power is
therefore optimistic for clustered codas. The frozen 20-replicate check
gave 90% at +5%. This sample can rule out about 5% but not 1–3%.

## What this does and does not show

- In this annotation, starting next to another whale's clicks did not
  produce the planned 5% slowdown of the tag wearer's coda beyond its own
  recent tempo. The 5% effect lies outside the date interval. Effects of
  1–3% are inconclusive, not absent (see below).
- **Overlap annotation is the main limitation.** In 220 of the 253 cue
  cases another voice also has a click inside the target coda. A misplaced
  or missing click under an overlap changes exactly the gaps we measured.
  We could not check the audio. *Earlier version of this page:* "Because
  the outcome compares codas with the same count, a dropped or added click
  would move the case to another baseline or exclude it rather than
  stretch its tempo." **That was wrong.** Suppose a true six-click coda
  with 0.2 s gaps loses one interior mark. It becomes five annotated
  clicks over 1 s. It is then matched to a five-click 0.2 s baseline and
  reads as 25% slower, with no real tempo change. A lost click in the
  baseline biases y the other way. Same-count matching protects against
  neither. See the [post hoc sensitivity](#post-hoc-missed-click-sensitivity)
  below.
- The comparison group may contain unannotated clicks. That would dilute
  a real difference and cannot create one.
- A placebo comparison can only be *consistent with* shared context. It
  cannot identify why tempo varies. Nothing here shows that the wearer
  heard the other whale.
- The tags overlap S01 recordings and every earlier S19A study, so this
  is not an independent encounter sample. The result is exploratory.

## Post hoc diagnostics: interior clicks, baselines and tags

Suggested by [@siriusfreak](https://github.com/siriusfreak) in review of
#435 and recomputed by the scorer. These are **post hoc** splits of the
same 826 cases. They are descriptions, not tests, and do not change the
verdict.

| cue | other voice clicks inside the target coda | cases | mean y | tempo change |
| --- | --- | ---: | ---: | ---: |
| yes | yes | 220 | +0.019853 | +2.01% |
| yes | no | 33 | −0.008306 | −0.83% |
| no | yes | 212 | −0.000120 | −0.01% |
| no | no | 361 | +0.011489 | +1.16% |

- **The whole positive Δ sits in cue codas that the other voice keeps
  clicking through.** In 190 of the 220, the other voice also clicks in
  the first 0.3 s after t0. Their mean y is +0.025648 (+2.60%). The 97
  non-cue cases with such an early click average +0.40%. Cue codas without
  an interior click are slightly faster than their baseline.
- This is not obviously a measurement artefact, because non-cue codas
  with interior clicks are not slower. But it is where overlap marking
  matters most. It points to the same next test as the missed-click
  screens: audio-verified marks.
- **Baselines differ.** The baseline coda was itself cue-overlapped (an
  other-voice click in the 0.5 s before its own first click) in 128 of 253
  cue cases (50.6%). The figure for non-cue cases is 118 of 573 (20.6%).
  With an overlapped baseline, Δ is −0.76% (246 cases, 128 cue). With a
  clean baseline it is +1.53% (575 cases, 121 cue). The baseline's state is
  unknown in 5 cases. Counting them as clean gives +1.20% (580 cases).
- **Per-tag signs.** Take the 14 tags with at least 3 cases in each group.
  Cochran's Q of the per-tag Δ is 17.27 on 13 df. Shuffling the cue within
  tags 10,000 times gives P(Q ≥ observed) = 0.253. Five tags are negative,
  against 7.2 expected under shuffling. With at least 2 cases per group,
  17 tags give Q = 17.49 on 16 df, P = 0.473, and 5 negative against 9.0
  expected. Tag-to-tag disagreement is no larger than chance.

## Post hoc missed-click sensitivity

Added after the automated review of #435, once the frozen score was known.
It is **post hoc**. It uses the same recordings and does not change the
frozen verdict. Both screens use only the stored gaps of the target and of
its baseline. Neither is a validated click detector.

- **median screen:** a target gap is at least 1.5 times the baseline's
  median gap. A lost interior click merges two gaps into one long one.
  This screen also flags codas whose rhythm is naturally uneven.
- **pairwise screen:** at some position the target gap is at least 1.5
  times the baseline gap, or at most 1/1.5 of it. This catches a lost or
  extra click in either coda.

| | cue cases flagged | others flagged | retained (cue) | Δ | date bootstrap 95% | held-out MSE M0 → M1 | permutation p |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| primary (frozen) | — | — | 826 (253) | +0.90% | −0.87% to +3.83% | 0.01654027 → 0.01657887 | 0.1306 |
| drop median-screen cases | 60 of 253 (24%) | 73 of 573 (13%) | 693 (193) | −0.91% | −2.96% to +0.19% | 0.00622523 → 0.00623291 | 0.8782 |
| drop pairwise-screen cases | 21 of 253 (8%) | 34 of 573 (6%) | 771 (232) | −0.71% | −1.81% to −0.10% | 0.00302000 → 0.00302637 | 0.9355 |

In both screens the cue coefficient is negative in all 14 date folds, and
the cue still worsens held-out forecasts. Lost-click patterns are more
common in the cue cases. Those few cases carry most of the squared error
and all of the positive Δ. The published +0.90% and its upper bound of
+3.83% therefore cannot be read as a bound on biological slowdown. With
the screens applied the sign is a slight speed-up, which the plan counts
against the hypothesis. That speed-up is post hoc. It is not a new
finding, and one screen's interval only just excludes zero. **The verdict
stays failed.** Neither screen can tell a lost click from a true change in
rhythm. Only audio can.

## Post hoc recognition and gap-recovery checks

Proposed by [@vezmenov](https://github.com/vezmenov) in review of #435.
They reconstructed the selection independently. We implemented both
checks again in the scorer and in the checker, and both agree with
their numbers. These are **post hoc** diagnostics on the same
recordings, not replication.

**Recognition.** The frozen cue counts one annotated click as enough.
A listener may need more than one click to recognise another voice's
coda. The stricter cue `cue2` also requires that the qualifying series
has its **second click marked by t0**. That second click may fall before
t0 − 0.5 s. The 826 targets stay the same.

| group | cases | mean y |
| --- | ---: | ---: |
| cue, a qualifying series has its second click by t0 | 168 | +0.006722 |
| cue, only first clicks available on every qualifying series | 85 | +0.034874 |
| no annotated other-voice click (frozen controls) | 573 | +0.007194 |

`cue2` against all other targets (85 + 573): Δ **−0.004048** (−0.40%,
date bootstrap −1.84% to +2.72%). Held-out MSE is 0.01654027 for M0 and
0.01657547 for M1 (gain −3.52 × 10⁻⁵). b is positive in only 2 of 14
folds, and the within-tag permutation gives p = 0.6464. The positive
frozen Δ comes from the 85 cases where the other voice had only begun.
That pattern does not fit recognition of an ongoing train.

**Gap recovery** ([the rule used in #388](https://github.com/DenisSergeevitch/whales2human/pull/388)).
Some rows have a non-positive gap among their first n − 1 columns. Where
enough positive gaps exist, we take the first n − 1 positive gaps
anywhere in the 40 columns. Otherwise the frozen "unresolved" rule
stands. This recovers 11 rows and flags the same 457 duplicates. The
exclusions become 1 / 0 / 281 / 9 / 221 / 9 / 30 for the seven reasons,
with **872 retained**. No original case is lost or changed. Of the 46
added cases, 33 come from sw061b and 11 are cue cases. That gives 264
cue cases out of 872, with Δ **+0.009154** (+0.92%, −0.98% to +3.96%).
Held-out MSE is 0.01642181 for M0 and 0.01645384 for M1 (gain
−3.20 × 10⁻⁵), and p = 0.1094.

Neither check changes the verdict. **Still failed.**

## Independent check

A separate agent wrote [`overlap_tempo_check.py`](../../experiments/overlap_tempo_check.py)
from the plan alone, without reading the scorer. It has its own
`Decimal` parser and fits the same least-squares models in closed form:
group means for M1 and Mp, Cramer's rule for M2. Its 826-row case table
is byte-identical to the scorer's. Every reason count, Δ, the fold
coefficients, the four held-out MSEs, both gains and the G5 refit agree
to 15 decimals. The difference is below 1e-15. It omits the random parts
(permutation, bootstrap and power). Same analyst and same data, so this
checks the calculation, not the biology.
The post hoc missed-click screens were added to both scripts after review
by the same agent, so the checker reproduces their counts, Δ and held-out
MSE but is not independent for them. The same applies to the
recognition and gap-recovery checks. Those are also an independent
reconstruction by @vezmenov, which matched the 457 flags, 826 cases, 253
cues, Δ and held-out MSE at 414a9819.

## Reproduce

See [experiments/README.md](../../experiments/README.md#overlap-and-the-wearers-tempo).

## Next test

Use recordings with audio-verified click marks in overlaps, or multi-tag
deployments where the wearer's clicks can be separated by level and
direct path. Freeze the same outcome and require at least 100 cue cases
from five or more wearers so that no single tag supplies half.
