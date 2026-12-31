# Must these exact minutes line up to give the depth advantage?

T-4486 audit · @stanislavliepa with OpenAI Codex · [#5140](https://github.com/DenisSergeevitch/whales2human/pull/5140)
· exploratory, 29 December 2026

On the same 1,551 Blake Escarpment target minutes in 2017–18 and
2019–20 as [T-4486](../../theories/current/depth-companion-hour.md),
if a companion's advantage over another track of the hour comes mostly
from sharing a layer over a recording, then more than half that measured
advantage should survive drawing its depth independently of the minute
**within the very same ordered pair**, while an advantage that depends
mainly on minute alignment should lose more than half.

## Why this test

@cheack found +19.5 versus +12.5 points of depth error saved over the
usual reference, +15.5 versus +11.0 after adjusting for range. Both
intervals for the **difference** included zero. [T-2331](../../discoveries/neighbour-forecast.md)
by @abarsegov also reports much smaller gains alongside measured focal
motion. An earlier local audit changed the time of the **target**, using
all forecasts there. [T-1789](../../theories/current/depth-refresh.md)
tested vertical speed with older neighbours. [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784)
hides focal depth and supplies rhythm. Here we retain the forecast,
earlier hour, target, weights, pair identities and weighted distribution
of companion measurements. Change only the alignment of the companion's
depth within a pair. Bound **every** rearrangement subject to those
restrictions. A separate earlier-only check keeps the comparison
available at nominal forecast time in the released minute table.

Read LOG, SOURCES, open and retired results at 8de96d4396, the current
677 proposals, [#1062 and 94 comments](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No own draft or additional identified encounters for this contrast.
All data spent. No independent validation. No requests to field teams.
See [shared behaviour](../../theories/current/together-summary.md)
and [movement](../../theories/current/listener-summary.md).

## Reproduce the comparison

Use only the three [S2576 tables](../../SOURCES.md#s2576-adeon-minute-tables)
from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
with the pins and **all** input dates below, including context. Within
each season group by site and recorder. Fit on 2018–19 only. Evaluate
on 2017–18 and 2019–20 together. No calendar date shared across splits.
Keep all views, both orders, duplicated focal windows and reanalyses
together. Never count multiple hydrophones as separate animals. Treat
a recording's local track number as a track, without an individual or
species guarantee. No listening, hearing or live-tracking claim.

Reproduce the corrected [T-4486 plan](../depth-companion-hour/plan.md)
and [T-2331 program](../forecast/forecast.py).

* Parse UTC starts from recording field after the dot, through seconds.
  Use finite depths in integer minutes 0…29, one per local track and
  minute. Version A uses depth in metres. In B fit depth as a quadratic
  in range in kilometres with intercept on all training rows with depth,
  separately for ble, sav, wil. Subtract the fitted curve before any
  further averaging. Elsewhere leave depths alone.
* Center each track by the unweighted mean of the per-track means for
  recordings starting strictly earlier at that station and recorder in
  the preceding 720 h, lower bound included. At least five tracks with
  depth. Use uncentered values to compute those references. Earlier
  donors need a reference at **their own** recording start too.
  Use hours from 2017-01-01 as in the parent, requiring >.000001 h
  separation. The earlier-track criterion below uses integer seconds.
* At issue minute m in 0…29 let P, X be the centered target B and
  companion A depths in m−2 and m−1. Y is B in m+1 and m+2. Take
  means of whichever bins exist, one required per window. Thus the
  horizon is 60 to 180 seconds after issue. An A is another track
  in this recording. H donors are tracks in other recordings starting
  1,200 to 5,400 seconds before this recording, inclusive, using their
  entire mean centered depth. Each donor must differ from B by ≥15°
  on the circle. Use median bearing over the whole track's depth bins.
  If span exceeds 180°, cut at the first largest gap in sorted angles
  including the wrap gap last, adding 360° through the lower endpoint
  for an internal gap. No extra range cutoff. No absent mark as silence.
* Keep B minutes with P, Y and at least one A and one H. Each recording
  weighs one, each of its eligible B minutes an equal share. Split that
  share equally among eligible sources, separately for A and H. Learn
  a single slope through zero for each source family by weighted least
  squares on the fit split. The score is expected squared loss over
  eligible sources, not loss at their mean prediction. In points of
  D = sum of weight times Y², saving = 100 times (D minus loss) / D.
  Stop for reconciliation unless 698 train and 1,551 test forecasts
  and both sets of published savings agree to .1 point.

## A within-pair timing test

An ordered pair g is (recording, B, A) with rows i weighted w_i above.
Within that pair set W=sum w_i. Keep the two marginals exactly.
For the independent assignment give Y_i and X_j mass w_i w_j / W,
including i=j. Keep the slope b. Average the losses, including the
variance of the reassigned values. This draw uses both earlier and
later times, so it is a retrospective decomposition. It retains
membership, exposure to other recordings, shared dive and recording
conditions, and which times had coverage. No free labels are learned.

1. With C the actual companion saving, H the earlier-track saving and
   I the independent saving, report L=C−H, T=C−I and M=L/2−T.
   Predict L>0 and M>0 in **both** A and B on this exact panel. M≤0
   in either fails the majority prediction. Do not divide by an uncertain
   advantage. Verify T by summing 200b/D times within-pair weighted
   covariance contributions sum w_i(X_i−mean X)(Y_i−mean Y).
   Repeat that decomposition for Y=P+(Y−P) to separate location
   from subsequent movement. Do not infer anticipation from covariance.
2. Strong challenge. Allow any fractional reassignment such that each
   Y row keeps its weight and each X value keeps its total weight within
   its pair. Find minimum and maximum saving by sorted weighted quantile
   matching of bX against Y in opposite and equal order. Fractions allow
   splitting weight when the number of neighbours changes. Compare the
   minimum with H and with H+L/2. This adversary can use Y itself and
   need not provide one coherent shift of the track across all pairs.
   It bounds score changes, without asserting a randomization law.
3. Report the number and weight of single-time pairs, diagonal mass under
   independence, and mass where old and reassigned issue minutes are
   ≥2 min apart. Repeat on pairs with at least three eligible rows and
   a span of at least four minutes, keeping original weights on retained
   rows and recomputing D, H and all gains on those rows. This addresses
   trivial survival when realignment is impossible. Keep slopes fixed.
4. Calculate each recording and each evaluation date's contribution.
   Link adjacent UTC dates if a bin in any of the unfiltered tables
   extends past midnight, transitively. Resample those active blocks
   across stations with replacement, as many draws as blocks per
   resample, sorted block order, NumPy default_rng(4486) integer indices,
   20,000 replicates, 2.5/97.5 linear percentiles. Condition on fit,
   reference and selection. Repeat dropping each block. Also report
   both seasons and equal block weights (each recording divided by its
   block's recording count). Only describe a reliable majority beyond
   these rows if the lower endpoints for L and M and all their deletion
   estimates exceed zero in both versions. Show counterexamples.
5. Practical check. Retain the same qualifying pairs and target minutes
   only where an earlier X on that A track ends at least two issue
   minutes back. Take the earliest issue k in 0…m−2 with the same pattern
   of observed bins in k−2,k−1 as m−2,m−1. B need not qualify at k.
   Reweight the surviving minutes and donors as in the parent, refit
   current and earlier slopes separately on corresponding training
   cases. Compare held-season gain with the same block ranges. Also
   repeat using the latest such k. No change to the primary verdict.

## What could this study detect?

This is an audit of which alignments are mathematically needed for a
specific finite score. The half-share question has a definite answer
on those examples. Independent draws may leave some values unmoved.
If all pairs appear once this design has zero leverage, hence the
longer-pair check. The earlier work already allows zero lead and a
large lead with only 26 test days. Timing precision for a live receiver
is unknown. No absence of a behavioral response will be inferred.
Genuine movement synchronization, a food layer, dive phase, local array
error, repeated individuals and the track-fitting method remain rivals.

Use a separate program to reconstruct the case identities and scores.
Check small weighted cases with direct enumeration or a transportation
solver. Keep original results and indicate any later test separately.

## Input versions and dates

```text
06729f80ef6c5dec3c45b8c0662bc87da3d5834e38755fcf4b3bafbe293b8acf  ../forecast/2017-2018.csv.gz
68889e9ddad3e01be00f22817b2ff5504242648e23198a14a9b78940441da73c  ../forecast/2018-2019.csv.gz
b9ca061b65d40da193212dc7abe95c4c900007457bc58af1634baa7b7b4d91be  ../forecast/2019-2020.csv.gz

../forecast/2017-2018.csv.gz score
ble AMAR501 20171202 20171207 20171211 20171225 20171226 20171228 20180117 20180119 20180206 20180213 20180214 20180217 20180310 20180319 20180324 20180330 20180331 20180401 20180402 20180403 20180410 20180418 20180427 20180428 20180429 20180430 20180507 20180604
ble AMAR508 20180625 20180701 20180702 20180710 20180711 20180712 20180714 20180826 20180908 20180909 20180910 20180911 20180912 20181004 20181006 20181008 20181020 20181021
sav AMAR505 20180626 20180711 20180829 20181013
sav AMAR510 20171225 20180502 20180511
wil AMAR379 20180624 20180626 20180808 20180811 20180813 20180822 20180827 20180830 20180903 20180911 20180928 20180930 20181014 20181024
wil AMAR511 20180122 20180207 20180311 20180502 20180609 20180610
../forecast/2018-2019.csv.gz fit
ble AMAR384 20181107 20181108 20181109 20181120 20181125 20181126 20181129 20181130 20181203 20181205 20181208 20181209 20181212 20181213 20181218 20181219 20181224 20181230 20190108 20190122 20190130 20190208 20190215 20190219 20190302 20190323 20190330 20190406 20190410 20190411 20190415 20190416 20190428 20190506 20190507 20190511 20190516 20190517 20190525 20190616 20190617 20190625 20190629 20190703 20190705 20190706 20190715 20190717 20190728 20190826 20191003 20191004 20191015 20191023 20191028 20191030 20191031 20191101 20191102 20191104 20191105 20191111
sav AMAR509 20181130 20181206 20190116 20190206 20190330 20190410 20190417 20190424 20190430 20190501 20190503 20190506 20190516 20190517 20190521 20190523 20190607 20190611 20190731 20190801
wil AMAR504 20181212 20181213 20181221 20181225 20190114 20190117 20190222 20190227 20190330 20190408 20190514 20190519 20190523 20190528 20190608 20190629 20190711 20190715 20190811 20190823 20190825 20190831 20190908
../forecast/2019-2020.csv.gz score
ble AMAR705 20191126 20200102 20200113 20200114 20200126 20200214 20200223 20200314 20200315 20200317 20200322 20200324 20200326 20200405 20200407 20200414 20200415 20200428 20200503 20200504 20200518 20200520 20200522 20200528 20200529 20200601 20200606 20200607 20200608 20200609 20200612 20200615 20200616 20200620 20200621 20200625 20200626 20200703 20200704 20200706 20200707 20200708 20200907 20201024
chb AMAR706 20191121 20200218 20200719 20200725 20200808 20200809 20200826 20200923 20201001
sav AMAR679 20200106 20200112 20200113 20200219 20200318 20200402 20200412 20200503 20200508 20200516 20200608 20200622 20200705 20200817
wil AMAR532 20191127 20191201 20200102 20200107 20200126 20200406 20200511 20200604 20200627 20200702 20200725 20200821 20200827 20200924 20201104
```
