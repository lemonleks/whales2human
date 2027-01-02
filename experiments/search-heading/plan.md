# Do similar search clicks predict a turn to the same heading?

2026-12-21 · @Waland2 with OpenAI Codex · Exploratory.
[T-90](../../theories/failed/alignment.md) showed why measuring the
angle between two moving whales can credit the wrong animal. Here
only B can close the gap. We know those coda results,
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429)'s
pace and duplicate findings and
[#472](https://github.com/DenisSergeevitch/whales2human/pull/472)'s
vertical travel scores. Checked documentation, file hashes and fields.
No turns joined to search clicks yet. All dates have been studied.

**Idea.** When two searching whales space their clicks alike, they may
be searching together. If so, hearing A's pace relative to B's should
help predict B turning toward A's earlier heading. Shared dive phase,
motion already underway or similar prey could produce the same pattern.
We measure body heading. Bearing to A and distance remain unknown.

## Before scoring

- Use [Marques and field teams, S429C](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd#L65-L69)
  and [Jacobs et al., S06 v2](../../SOURCES.md#s06-depth-and-posture)
  with the [#472 file hashes](https://github.com/Waland2/whales2human/blob/b865b86c79375b5f7d1f0b622d445fb44a312d08/experiments/search-braking.sha256).
  Both directions of one overlapping pair per date. Add the
  [#429 offsets](https://github.com/lazarevtill/whales2human/blob/bf7fda791578f0b717482478ec27681b58f63890/experiments/next_click.py#L18-L26)
  to tag two. Development 119ab (+1870.17 s), 061bc (+3833.84),
  078ac (+2466.84), 090ab (+1449.72). Score 091ab (+2011.47, click
  clock) once separately after freezing code. It is [spent](../README.md#which-recordings-count).
  No selection on it. Keep both directions together. Check depth at
  clicks against S06 and investigate median absolute differences >2 m.
- At each multiple t of ten seconds on tag one, stop A and both click
  histories at u = t − 5 s. Allow for travel and clock error. No proof
  of arrival. Use the source tags as provisional callers. Drop repeated
  times. Veto runs of five clicks with starts ≤3 s apart and four gaps
  matching within 3 ms apiece if both finish by u and either ends in
  [u−50,u]. Echoes and missed shared clicks remain possible.
- In each of (u−20,u−10] and (u−10,u] require ≥6 gaps of 0.28–1.5 s
  per tag by right endpoint, with a qualifying gap ending in the last
  2 s of each block. A match M means the larger recent median is at most
  1.10 times the smaller. The earlier block supplies prior pace.
- Use trailing 1 s means at 10 Hz (circular for heading), floored to
  available samples, with [T-13 buffers](../recipient_turn.py).
  At A(u) and B(t) require depths ≥100 m, absolute pitches ≤45° and
  20–160° absolute wrapped heading gap. Count one outcome if B(t+10)
  is **closer to A(u)** than B(t) is, zero otherwise. No restrictions
  on later clicking or tilt. Count unavailable endpoints separately.
- Fit logistic regressions on the other development dates for p (closer)
  and q (match), minimizing mean log loss plus 0.01 times squared
  standardized slopes. Free intercept, equal date weights throughout,
  training scales only. Both use initial heading gap, both prior turns
  and speeds over 5 and 15 s, depths, depth difference, pitches,
  both earlier log median gaps and B's latest log median. Orient turns
  relative to the side A lies on in heading space. Include B's change
  in distance from A's fixed heading over the last 5 s. For 091 train
  on all development. Compare also to constant 0.5.
- Add just A's recent pace via `p + 0.4 p(1−p)(M−q)`. At p = 0.5 this
  gives a 10 percentage point difference between match and mismatch
  for the same context. Primary score is percent saved in mean Brier
  loss (mean squared probability error), averaging dates equally.
  Show all mistakes, date omissions with refits and the best possible
  saving for any multiplier from 0 to 1 replacing 0.4 on fixed forecasts.
- Require ≥3 development dates each with ≥50 forecasts including ≥10
  matches and ≥10 mismatches. Otherwise inconclusive. Retire the update
  for no overall saving or losses on a majority of development dates.
  A candidate must save ≥1%, beat 0.5, keep positive savings after each
  date omission, beat ≥95% of 999 cyclic rotations of A's recent
  medians within direction and 10-minute blocks, and save on 091.
  Otherwise inconclusive. Rotations keep q and p fixed. Challenge with
  a 10 s allowance, wider duplicate screen, ±10° heading error and
  cases where B had not already closed the gap in 5 s. Check sensitivity
  to an injected effect. No rescue by alternative settings.

Run `python -I experiments/search-heading/score.py D --rows dev.csv`
then add `--later` with a separate output path. Keep D (clall.txt and
S06/) and all outputs outside the project. Report every exclusion,
line locators, outcomes and paired losses. Rebuild the key result
independently. Record implementation decisions and failed attempts here.

## Implementation lock before any real scores

Round click times to nanoseconds. Use the last regular gap's ending
line per block for the pace check. Retain the recent line as locator.
Use the full common sensor grid through release minus 30 s where T-13
lists a release. Require finite inputs. Check each tag's depth at
covered click times. A's target heading is the mean over the second
through u. Use wrapped net turns, mean vertical speeds (positive down),
absolute depth difference and prior closure in degrees. A positive
prior means B was already closing in the 5 s up to issue. For q use
the same history as p. Fit by Newton iteration.

Use seed 480 for rotations including zero within the ordered pair's
eligible times, blocks anchored at tag one's origin. Rebuild and
refit the 10 s delay check and both rotations of the second instrument.
The wider duplicate audit doubles tolerance to 6 ms and rejects end
times from u−80 to u+30 s, using future information for diagnosis only.
The prior-closure subset keeps the original forecasts. To check
sensitivity replace the answer with M with probability 0.20, fitting
to the expected labels and reporting expected binary losses. This is
a scale check, not a power estimate.

## Development decision and challenges

[Locked scorer](https://github.com/Waland2/whales2human/commit/d78fafb2b9325f93bf6ab0a4050404afad407d2d).
All four dates cleared support. At 2,425 decisions the equal-date
loss rose from 0.250948425 to 0.252443005. It rose on three dates.
Retire the update. Removing 078 or rotating the second instrument
−10° reverses the sign. Even the history model lost to 0.5. Keep the
planned 091 comparison as written, regardless of the result.

On **development only**, after seeing those results, check three
potential weaknesses without amending the forecast.

1. Compare a simpler history (initial gap, prior closure, B's 5 s and
   15 s turns) and 0.5. Use the same q, then check the simple raw
   comparison with both probabilities set to 0.5. Refit the full
   model with both 078 and 090 withheld together since a wearer
   recurs ([T-210](../recipient-sex-plan.md)). Also check each tag
   direction and steep endpoints.
2. Mix −10°, 0° and +10° separately by date. Test all 81 combinations
   refitting p and q. These are illustrative sensitivities, not a
   distribution of actual errors.
3. A fixed B turn could partly precede the cue. In addition to the
   five-second check, test cases where B ended no closer to the fixed
   target at each 5 s step from t−15 to t. Keep full-model forecasts.

## Separate check and interpretation

The [unchanged rule](https://github.com/Waland2/whales2human/commit/2a7e7b82aa3b9f7be6bf156805413beacfc3bd45)
also lost on the 506 opportunities on 091 (0.246253841 → 0.249062754).
This comparison used all four earlier dates for training. No tuning on
091. After scoring, the simpler comparison beat 0.5 but the update
still lost. Four of 81 compass combinations helped, all below 1%.
See [challenges](challenge.py) and the [report](../../theories/failed/search-heading.md).

Post hoc we also let the strength vary by date, match status, their
combination or recipient tag and match, fitting directly to answers.
Check the apparent gain against simply correcting the day's average.
After [T-95](../../theories/failed/two-tags.md), count large simultaneous
depth differences as a check on the separate deployments. This does
not assign individual clicks. After scoring, only a comment and the
formatting of per-date output changed in the primary script.

## 2026-12-23 · Post hoc compass check

After seeing both scores we learned that one of the ten tags, 119b,
has a [sensor sign error](../../discoveries/compass-repair.md).
Use both proposed sign repairs and omit that entire pair as a third
check. Rebuild every affected angle, sample and fit with the original
thresholds. Keep all original scores. These reuse all five dates.
[Results](../../theories/failed/search-heading.md#does-the-compass-error-explain-the-loss).

## 2026-12-24 · Post hoc clock check

The [review](https://github.com/DenisSergeevitch/whales2human/pull/480#pullrequestreview-6487207889)
already gave approximate scores. On the same March 19 and April 1
pairs as [T-429](../../theories/failed/next-click.md#a-clock-that-is-11-seconds-off),
check whether the April loss survives aligning movement to the clicks
and whether the March clock changes the development decision. Keep
the original scores and rule. No new encounters or choices on April 1.

- Keep the grid and 091b click offset (+2011.47 s). From 6432.4 s on
  091a (largest pressure step), leave clicks alone and subtract 11.23 s
  for sensor reads after the hole. Test this change alone first.
- On 078c both clocks skip. Use [T-429's split](../next_click.py)
  at 16346.25 s local. First retain only forecasts with t+10 before
  the split on the common clock (+2466.84 s). Separately assume 9,
  11.23 (review example) or 17 s missing. Add that duration to later
  078c clicks and subtract it for later sensor reads relative to the
  original offset. These guesses span the reported range.
- In either gap abstain until a full sensor state (15 s history plus
  the trailing ten samples) fits after the gap. Rebuild the shared-run
  veto, both directions and both fits. Compare April alone and both
  changes under all four 119b treatments. Check the changed rows and
  the effect of dropping the largest development date. Use the original
  equal-date Brier loss and retirement rule. Recount the corrected
  forecasts independently from the pinned files.

Run `python -I experiments/search-heading/clocks.py D`. The existing
rotation and timing controls describe the original clocks.
