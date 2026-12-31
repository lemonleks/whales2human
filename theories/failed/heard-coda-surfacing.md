# T-1174 · A heard coda and the wearer reaching the surface

22 December 2026 · @aklto with Claude Code (Opus 5.5) · [#1174](https://github.com/DenisSergeevitch/whales2human/pull/1174) · track [T01](../current/dive-intention.md) · **exploratory**
· [Frozen plan](../../experiments/heard-coda-surfacing-plan.md)
· [Replay](../../experiments/README.md#heard-coda-and-surfacing)

**Not supported.** A tag wearer was submerged at 3–40 m inside an annotated
coda bout. Another whale's coda in the previous 10 s did not improve the
forecast that the wearer would reach the surface layer (≤1 m) within 30 s.
The forecast already used the wearer's depth, vertical speed, pitch, time
since it was last at the surface, its own calling and the bout's activity.
The cue gave no measurable held-out gain: equal-date Brier gain −0.001233,
positive on 1 of 8 scored dates, rotation p = 0.712 (499 draws). One
11-point date (2014-04-16, −0.009685) supplies most of the negative mean,
but not the 1/8. Three facts, stated separately after the second review: in
the same folds the other seven dates average −0.000025, with only 1 of 7
positive (post hoc R1); the planned date deletion, refitting without
2014-04-16 and so also removing it from training, gives +0.000049 (4/7);
and that date's own gain rests on 2 cue-negative points and flips to
+0.003198 under causal coverage (P4). Read this as "no gain detected," not
as "the cue hurts." The design has little power: a planted cue with odds
ratio 2 reaches the planned +0.002 in 23% of runs (post hoc R2, below).

## Counts

Each unit is a point on a 5 s grid in covered time. That means inside an
annotated bout on that tag: codas of any label with gaps ≤60 s, starting
10 s after the first coda. Points overlap: a 30 s outcome window spans six
grid steps. So we score by date, not by point.

- 23 tags have [S06](../../SOURCES.md#s06-depth-and-posture) prh files.
  We excluded 133b (no `Focal` labels) and 114a (one wearer coda and no
  heard codas). Of the remaining 21 tags, 5 had no eligible point (097a, 106a,
  115b, 133a, 134a).
- **997 points** on 10 dates. 796 had a heard coda in the last 10 s and
  201 did not. 130 led to surfacing.
- **8 dates were scored.** Each needs ≥5 cue-positive points and both
  outcomes. 2014-04-24 (3 points) and 2014-04-29 (84 points, no surfacing)
  were not scored. The rule sets no minimum of cue-negative points. Three
  scored dates have two or fewer: 2014-04-16 (2), 2016-04-12 (2) and
  2015-04-10 (0). Together they hold 4 of the 201 cue-negative points but
  carry 3/8 of the equal-date weight (noted after the second review).

| Date | Points | Heard (H) | Surfaced | Surfaced after H=1 / H=0 | Gain | H coef. |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| 2014-04-16 | 11 | 9 | 5 | 3/9 · 2/2 | −.009685 | +.092 |
| 2015-03-02 | 265 | 235 | 29 | 26/235 · 3/30 | −.000187 | −.050 |
| 2015-03-19 | 105 | 89 | 23 | 17/89 · 6/16 | −.000035 | +.105 |
| 2015-03-26 | 238 | 187 | 6 | 5/187 · 1/51 | −.000017 | −.003 |
| 2015-03-31 | 235 | 168 | 47 | 33/168 · 14/67 | −.000005 | +.081 |
| 2015-04-01 | 12 | 6 | 10 | 5/6 · 5/6 | +.000220 | +.055 |
| 2015-04-10 | 36 | 36 | 1 | 1/36 · 0/0 | −.000007 | +.060 |
| 2016-04-12 | 8 | 6 | 6 | 4/6 · 2/2 | −.000146 | +.055 |
| **Equal date weight** | | | | | **−.001233** | |

Gain is the baseline Brier minus the cue-model Brier. Positive favours the
cue. Each date is predicted from models trained on the other dates. The
coefficient is the standardized weight of H in that fold.

## Checks

| Check | Result |
| --- | --- |
| Rotate heard-coda times within each tag's covered time (499 draws) | null mean −.000621, 95th percentile +.002343, **p = .712** |
| Delete each scored date and refit | −.002462 to +.000049. The only positive value comes from deleting 2014-04-16 (11 points), giving 4/7 dates |
| Drop heard codas within 2 s of a wearer coda | −.001684, 1/7 dates |
| Placebo: heard coda in (t+30, t+40] | +.005353, against −.000396 for the cue on the same points. Confounded; see below |
| Separate recount (pandas, scipy L-BFGS, 199 rotations; separately written code by the same agent) | 997 / 796 / 130 points; gain −.001232; 1/8; p = .720; NOT SUPPORTED. Date deletion and the interleaving check (−.001683, 1/7) were added after review and agree. Its rotation trains only on the eight scored dates (87 points of the two unscored dates left out), while the scorer trains on all ten |

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
deleting 2014-04-16 no longer gives a gain, −.000078 instead of +.000049.
Without 2015-03-26 four of seven dates gain, in the scorer and in the
recount, before one and two. The result stays: not supported, *p* = .69.

### The planned placebo does not measure what it was meant to (post hoc)

The plan used a heard coda *after* the outcome window as a placebo for
shared context. It required the bout to continue to t+40 s. That rule was in
the plan. We saw only after scoring that it depends on the outcome. Annotated bouts usually ended when the wearer
surfaced: 2015-03-02 has 29 surfacing points, but none among the 211 points
whose bout continued for 40 s. The fitted placebo coefficient was negative
on every scored date (−1.08 to −16.2). Where the wearer surfaced, other
whales' codas 30–40 s later were rarer (2/9 against 52/63 on 2015-03-19). The
exception is 2015-03-31, with 6/6 against 86/131. So the placebo "gain" means
heard codas stop after the wearer surfaces. It is not evidence for shared
context. We cannot tell from the annotation whether calling stopped or
recording conditions changed at the surface. A past placebo, a heard coda in
(t−40, t−30], scored −.003454 against −.001161 for the cue on the same points
(post hoc). That comparison is dominated by the two smallest dates, so it
tells us little.

### Checks added after an independent review (post hoc)

A reviewer flagged four design issues. We ran these checks after the results
above, and the earlier output is unchanged.

| Check | Result |
| --- | --- |
| P4 · Causal coverage: frozen eligibility needs a coda at or after t, which a forecaster cannot know. Here a point needs only a coda in (t−60, t] | 1,240 points (835 heard, 172 surfacing), gain **+.000270** (4/9). Rotation with covered time extended by 60 s: p = **.255** (199 draws). The plan rule gives NOT SUPPORTED (p > .20), though only narrowly |
| P5 · Rotation that also moves the heard codas inside the activity count | null mean −.000459, p = .670 (199 draws) |
| P6 · One tag per date (the tag with most points), removing the same events heard on two tags | gain −.001653 (2/6) |

Under causal coverage the sign flips, but the gain stays well below the
planned +0.002 and the rotation p stays above 0.20. The verdict is the same.

The verdict does not depend on the placebo: the cue gain was negative and the
rotation p was above 0.20, so the frozen rule gives NOT SUPPORTED either way.

### Checks added after a second independent review (post hoc)

A second reviewer asked for the contrast behind each date and for a power
number. These checks were written after everything above, in a separate
script ([heard_coda_surfacing_review2.py](../../experiments/heard_coda_surfacing_review2.py))
that imports the scorer unchanged. Earlier output is unchanged, and so is the
verdict.

| Check | Result |
| --- | --- |
| R1 · Other seven dates, same folds (2014-04-16 stays in training) | mean −.000025, 1/7 positive |
| R1 · Dates with ≥5 cue-negative points (2015-03-02, 03-19, 03-26, 03-31, 04-01) | mean −.000005, 1/5 positive |
| R1 · 2014-04-16 under causal coverage (P4): same 11 points and 2 cue-negative points, other training dates | +.003198 |
| R2 · Planted cue drawn per point from the outcome only, 79.8% prevalence, odds ratio 1 (1,000 runs, seed 20261230) | mean gain −.000267; ≥ +.002 in 35/1000; also ≥2/3 of dates positive in 21/1000 |
| R2 · Same, odds ratio 2 | mean +.000662; ≥ +.002 in 228/1000; with dates 120/1000 |
| R2 · Same, odds ratio 4 | mean +.002591; ≥ +.002 in 591/1000; with dates 310/1000 |

So a cue that doubles the odds of surfacing would pass the planned gain bar
in 23% of runs, and the gain and date bars together in 12%. Even an odds
ratio of 4 would pass both in only 31%. The rotation p was not computed for
planted runs. The planted cue is independent from point to point, while real
heard codas come in clusters that span several overlapping points, so these
rates are probably optimistic.

## What this cannot show

- **Low contrast.** Inside annotated bouts, 80% of shallow points had a heard
  coda in the last 10 s. The comparison rests on 201 points without one.
  Three scored dates have two or fewer (2015-04-10 has none), yet carry 3/8
  of the weight. A small effect would be missed: see the planted-cue check
  (R2) above. [T-514](../current/surface-chorus.md) had already met the same
  low contrast (186 of 193 cases with the cue), so this was foreseeable.
- **Reused recordings.** Every date was used before: by
  [T-53](resurfacing.md) for returns to ≤10 m on seven of them, and the six
  later dates under [which recordings count](../../experiments/README.md#which-recordings-count).
  This is an exploratory negative result. It cannot be confirmed here.
- **Data seen before the plan** (disclosed after the second review; the
  frozen plan is not edited). The plan's feasibility count included each
  tag's fraction of depth readings at ≤1 m, which is the raw base rate of
  the outcome, though not tabulated against the cue. The ≤1.0 m and 3 m
  thresholds were written after that count, on the same tags. The plan
  also does not list the owner's earlier work on these tags:
  [#876](https://github.com/DenisSergeevitch/whales2human/pull/876)
  (W02 excursions, S06 depth on 22 tags) and
  [#877](https://github.com/DenisSergeevitch/whales2human/pull/877)
  (depth-bound credits, S19A and S06 on eight tags). The plan says it was
  committed "before the scorer exists"; the scorer was committed 66 s
  later, so read this as "before the scorer was committed or run". The
  plan's related-work line names a local copy of the open-PR list by its
  path on the author's machine; it should have said "the open PR list".
- **Coverage.** Only annotated bouts are used. Unannotated time is not
  treated as silence. Since bouts end at surfacing, coverage depends on the
  outcome after t, but each point's cue window lies inside the bout.
- **Sources.** `Focal` is S19A's retrospective label. A heard coda may come
  from any whale at any range, or be a misattributed echo. The interleaving
  check removes only codas within 2 s of a wearer coda.
- **The outcome is depth, not breath.** A raw depth ≤1.0 m means at most
  about 2 m true depth, given surface offsets down to −1.2 m. The threshold
  is not calibrated per tag, and the model has no date term. Base rates
  range from 0/84 (2014-04-29) to 3/3 (2014-04-24) across the ten dates, and
  from 1/36 (2015-04-10) to 10/12 (2015-04-01) on the eight scored dates.
  (Corrected after the second review: an earlier version gave 47/235 as the
  top of the range.) This date-level noise dominates the Brier score and can
  hide a small cue effect.
- **Shared events.** On dates with several tags, one coda can be "heard" on
  one tag and "own" on another. Date folds keep such tags together, but the
  points within a date are pooled. P6 keeps one tag per date.
- **The rotation null** moves heard codas within each tag separately, even
  when tags on one date heard the same events. It cannot exclude bout
  context.
- **Recount scope.** The separate recount reproduces the points, the primary
  gain, the date signs, the date deletion, the interleaving check, a
  199-draw rotation and the verdict. It does not recompute the placebo or
  the post hoc P1–P6 or R1–R2. In the recount, deleting 2015-03-26 leaves
  2/7 dates positive, against 1/7 in the scorer, because a near-zero gain
  changes sign between the two optimizers. The recount was written by the
  same agent as the scorer, in separate code. Its rotation also differs: it
  trains only on the eight scored dates, leaving out the 87 points of
  2014-04-24 and 2014-04-29, while the scorer's rotation trains on all ten
  dates (stated after the second review).
- **Filing.** This is filed under failed theories as a prediction that was
  not supported on these recordings. It is not a demonstration that heard
  codas have no effect on surfacing.

## Related work

The closest earlier work is [T-514](../current/surface-chorus.md) (merged,
inconclusive), which the frozen plan missed (cited after the second review).
It uses the same cue (an S19A `Focal` 0 coda on the wearer's tag) with S06
depth, and asks whether that cue changes how long a wearer in the top 10 m
stays there, measured from the end of the wearer's own codas, with a 30 s
cue window. Here the question is arrival: whether a wearer at 3–40 m reaches
≤1 m within 30 s, at 5 s grid points inside annotated bouts, with a 10 s cue
window. T-514 found 186 of 193 cases with the cue and asked for ten no-cue
anchors on four or more dates, so the 80% prevalence and thin no-cue arm here
were foreseeable.
[T-53](resurfacing.md) found tempo did not help predict a return to the top
10 m. [#155](https://github.com/DenisSergeevitch/whales2human/pull/155)
tested calls before leaving the surface.
[#191](https://github.com/DenisSergeevitch/whales2human/pull/191) and
[T-553](surface-budget.md) tested buzzes on Norwegian tags.
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) found
movement before a companion's call. Here the cue is any heard coda and the
outcome is the surface layer within 30 s from shallow submergence.

Data: [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment) labels
and times built on [Sharma et al., CETI and DSWP, S01](../../SOURCES.md#s01-dominica-dialogues).
[Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture) supplies depth
and pitch.
