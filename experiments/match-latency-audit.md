# T-380 · Can the match be assigned before the return?

2026-12-31 · @linwetalion · [#380](https://github.com/DenisSergeevitch/whales2human/pull/380)
· Revision plan before the new calculations. **Exploratory.** I have read
the [original plan](match-latency-plan.md), code, report and [two reviews](https://github.com/DenisSergeevitch/whales2human/pull/380#pullrequestreview-6432841369), including the reviewer’s alternative scores and raw medians.
Inputs checked for format and version. No new encounters, reservations or
selection of settings on the six spent dates. Preserve the first result.

**Closest result.** [T-380 as submitted](https://github.com/linwetalion/whales2human/blob/c2dd5d9de8516deab4ec90b0ada58749d62cfa96/theories/failed/match-latency.md) worked backwards from the returning role X on exactly these S01 and S05 recordings; if matching B's previous rhythm helps predict a quicker return beyond B's own pace and a shared preference for regular five-click calls, it should still reduce error when we name B before X and account for that shape in each role separately.
[T-959](../theories/failed/matched-wearer.md) compared start rates after a close copy and [T-131](../theories/failed/matched-reply.md) asked about continuation on overlapping deployments. [T-4553](../theories/failed/match-response-latency.md) compares the two sides of the gap itself on overlapping S19A tags. Here neither shape comes from X. See the [pause guide](../theories/current/pause-summary.md) and [T-135](../theories/failed/type-switch.md) for prior pace and the shape rule.

## Data and scope

Use the [S01 dialogues](../SOURCES.md#s01-dominica-dialogues) and optional
[S05 CSV](../SOURCES.md#s05-birth-encounter) at the SHA-256 values in the
original plan. Check [S19A](../SOURCES.md#s19a-retagged-deployment)
`dswp-2014-2016-retagged-maor-2025.csv` at `aab40e2` (SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`)
only for a conversation-boundary check. Use [#3074](../tools/coda-pairs.md)
`tools/coda-pairs.csv` at Git blob `e53c56648399f475e24362a5442157bb6596e90f`
(LF). Do not read the authors’ prepared pairs, identities or motion.

Keep every [view of a date](../tools/encounters.csv) together, including
S19A reannotations, S06 motion and any excerpts. Use all listed rows of
the chosen tag, starting afresh in each `REC`. Date from tag, no uncertain
or partial dates admitted. No joining across clocks; a constant offset
on 133a cancels. Dates here can share whales. Coverage is limited to
listed marks. Never treat an unobserved return as silence.

| Split | Date and S01 views (first used, others for screening) |
| --- | --- |
| Leave each development date out in turn | 2014-04-16 106a/b; 04-24 114b/a; 04-29 119b/a; 2015-03-02 061b; 03-19 078a/b/c; 03-26 085a; 03-31 090b/a |
| Original later replay only, train on development | 2015-04-01 091a/b; 04-07 097a; 04-10 100a/b; 2016-04-24 115b; 05-12 133a/b; 05-13 134a. Choose the tag with most rows, larger suffix on ties. |
| Timing labels only | All 17 `Recording` groups in S05, one birth on 2023-07-08. No speaker interpretation ([#159](../theories/failed/third-click.md#a-reconstruction-with-the-label-column-hidden)). |

## Reproduce the implemented rule first

The [initial code](https://github.com/linwetalion/whales2human/blob/1754c605f14900d3c50dc281845ea6df7fa52b33/experiments/match_latency.py) settled details missing from the original text. This describes what ran, **not** a claim that every choice was fixed beforehand.

* Header is line 1. Within `REC`, sort S01 by `TsTo`, then line. End =
  start plus sum of `ICI1` through `ICI(nClicks−1)`, in seconds. For S05
  use `TfS`, `Recording`, `SegmentWhale`, positive `ICI1`–`ICI39` only,
  count = one plus number of retained gaps. Use Python floats. Usable =
  3–12 clicks, every gap 0.02–1.5 s inclusive. Type = click count and R
  if max gap ≤1.5 × median (average middle two if even), else position of
  first maximum, starting at 1. Secondary: count alone throughout.
* Process every X in order, stop at first failure. Require usable X, a
  previous same-role row P, usable P with X.start − P.start ≤30. Select
  other-role A with latest end ≤ X.start − 0.5 (larger row breaks ties;
  no fallback). Require usable A starting strictly after P ends, gap to X
  ≤10. Reject **any** start in [X.start − 0.5, X.start). Require immediately
  preceding row of A's role usable, ending ≤ A.start and starting ≤30 s
  before A. Finally reject any of those four rows flagged by the old
  cross-tag rule: both sides of equal-count pairs (≥2 clicks, even if
  unusable) from different tags on one date, all corresponding gaps within
  0.002 s inclusive. No S05 screen. The old alternate run swaps the first
  two tags on the five multi-tag development dates and keeps both singletons.
* Compute features per recording at `u = A.end` from rows ending by u.
  For Q immediately before P in B's start order, require usable Q and
  0 < P.start − Q.start ≤30. Use ln of that difference, missing flag and
  type-change indicator; on failure use ln 30, 1, 0.5. The original code
  does **not** check Q's end; check explicitly for leakage. Use ln(u − P.end).
  Prior delay = P.start minus latest non-B end ≤ P.start, even if unusable;
  if absent or >10 use 10 and flag 1, else flag 0. Take ln of delay.
  Floor delay, elapsed time, duration and mean gap at 0.001 before logging.
  Use ln(1 + count) of B in 30 s and all roles in 10 s (by end, including
  unusable); A's click count, ln duration, ln mean gap; shares for A's and
  P's types among usable rows in 120 s = (count + 0.5)/(total + 1).
  All windows include both ends and A where applicable. The redundant
  ordering flag was omitted. Full model adds the indicator of equal types.
* Standardize each predictor by training-row mean and population SD (1
  for zero SD), minimize summed squared residuals on ln(X.start − u) plus
  squared slopes, intercept unpenalized. Average squared errors within
  each nonempty held-out date then equally across dates. Gain = baseline
  minus full. Also pool held-out residuals and report in-sample fit separately.
  Enumerate all signs of date gains against the absolute sum (ties within
  1e−15 count). Original shifts roll the match indicator forward in lookup
  order by floor(j × date size / 1000), j = 1…999, in every date together
  (REC lexical then X order); refit, count gains ≥ observed − 1e−15.
  These are descriptive checks: dates share training, shifts can repeat.

## Challenges to the original estimate

1. Report matched/unmatched medians including later S01 and S05; show
   class support by date, mixed recordings, and the four cells of A and
   P each being 5R (five clicks with no large gap) or other. Show raw
   means of log gap in each cell. Refit after adding those two indicators
   to **both** models. Remove each date in turn and distinguish averaging
   existing scores from rebuilding the remaining folds. Repeat deletion
   of the largest date for count alone. Include an intercept-only prediction
   from the training mean. Report wins, ties and losses and row locators.
2. Following [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/380#pullrequestreview-6432924685), separately use the prior delay in raw seconds with the 10 s rule, and raw with no cap (missing only when no earlier end; use 10 then). Also try Q without the 30 s limit and missing switch = 0, each alone. No other feature changes. Contrast the written usable-only duplicate rule with the implementation. Repeat with both sides of all `dialogues` pairs in #3074 flagged instead of the 2 ms rule.
3. Implement the omitted wrong-listener control: for each of 999 draws,
   each sorted (date, REC) of size n>1 independently takes a uniform
   nonzero offset 1…n−1 with `random.Random(380)` continued across draws.
   Within that cell compare each A to P from the forward-shifted opportunity
   in X order. Keep singleton P and all baseline variables fixed. Refit
   each fold. Report median gain and fraction ≥ actual − 1e−15. This swaps
   histories; two P labels can still belong to one whale.
4. Rebuild S05 labels without reading them per #159. Round `TfS` and
   each gap individually to nanoseconds (nearest, ties even), sum all
   39 gaps, and in start/line order assign 1 + largest label still active
   (default 0, include touching ends). Check generated vs listed labels,
   retained row keys, matches and gains. Any disagreement requires tracing.

## Fix the decision before the return

Development only. This addresses selection using X, a different issue
from shifting the pause cutoff. The unit is now a cue and a role, even
when two cues point to the same future mark. Retain the original S01
clock, shape, features and fits except as specified below.

* For **every usable A** consider each other distinct `Whale` with a
  start strictly before `t = A.end + 0.5 s` in its REC. Use only starts
  before t and completions before t. Treat this as replay with supplied
  boundaries; detecting the last click live is unresolved. P is that
  role's latest start before t. Require P usable, P.end < A.start and
  t − P.start ≤30 s. Any intervening B start displaces P. Require the
  same preceding A history as above. Q must also have finished by u to
  count. No X-based exclusions when issuing, no replacement by a later cue.
  Compute the same history at u. Check every decision and feature after
  hiding starts ≥ t, masking marks still open at t, and inserting a B
  onset exactly at t. Any change invalidates this comparison.
* Use all roles as anonymous marks. For this replay stop 106a at
  30,625 s ([tag-off](tag-off/late-codas.md)): no later decision or
  start; a row straddling that point has only its start available. Omit
  lines 52, 129 and 3514 ([known faults](../tools/known-faults.md)).
  Combine gaps <1 ms into the preceding click by discarding that later
  mark, retaining the original clock of each subsequent click (compare
  each mark with the last retained one). Count clicks
  again. Use just one tag per date; no cross-tag information in decisions.
* Score the first same-role start ≥ t through u + 10 inclusive, even if
  its shape would be unusable or another role starts in between. No such
  mark: unresolved follow-up. Report this by cue class, distinct targets,
  and shared outcomes. Take ln(start − u). Include separate A and P 5R
  flags in both models. Also report a sensitivity retaining just the first
  issued prediction per target (earliest t then smallest A line).
* As a retrospective attribution check only, exclude scored rows if A, P,
  preceding A or X occurs on either side of a #3074 pair. Require for each
  of the four a unique S19A row with same tag, same numeric `Whale`, and
  `TsTo` within 0.002 s inclusive, with one common nonempty `Bout` for the
  four ([role restarts](../theories/current/one-name.md)). No nearest-bout
  imputation. Refit separately. This cannot validate identities, hearing,
  source separation, echoes or attachment. No animal-level forecast.
* Synthetic controls: same and differing A/P shapes at fixed histories;
  equal and unequal outcomes with constant controls across four mixed
  dates must give zero and positive gain respectively for a planted
  faster match. Check the 0.5 and 10 s boundaries. Run the older independent
  scorer and directly recount the new opportunity keys from source.

### What could this study detect?

The original decision requires ≥20 matches and ≥5 scorable dates,
positive mean gain, negative all-row standardized match slope and ≥5 of
seven planned dates improving. Apply that rule to the forward comparison
too, keeping low support inconclusive. Six dates can pass the numerical
rule, but only three originally mix classes: even unanimous signs there
give a minimum two-sided tail of 2/8. No estimate of power for a listener
effect is justified without verified sources and detection coverage.
This audit can resolve whether the **forecast** survives timing, coding
and source checks. It cannot exclude an effect on whales, pass a progress
check or confirm a rule on unseen recordings. No new threshold if it fails.

Run from the root with Python 3.11+ (standard library):

```sh
python3 -I experiments/match_latency.py "$S01" --birth "$S05" --rotations 999
python3 -I experiments/match_latency_check.py "$S01"
python3 -I experiments/match_latency_audit.py "$S01" "$S19A" "$S05"
```
