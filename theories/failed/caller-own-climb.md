# A deep whale's own coda did not improve a 30 s forecast of its change in vertical speed (caller-own-climb)

**Status: failed, not held.** Stage 3 (Caller), check "held" not passed. Owner @aklto with Claude Code.
Track T-3270.

When a tagged sperm whale at least 20 m deep has just started a coda of its own, the change of its
vertical velocity over the next 30 s was **not** forecast better than from its own prior vertical speeds,
depth, pitch, roll, maximum depth, time since the surface and calling. Neither cue gained on the seven
development dates (any own coda −0.000089 (m/s)², 2 of 7 dates; fast-opening own coda −0.000067, 3 of 7). The
plan's default, any own coda, was frozen and scored once on the seven later dates: **+0.000047
(m/s)², positive on 3 of 7 dates, rotation p = .344** (null mean +0.000005). That is 0.2% of the
rival's error. Plan verdict: **NOT HELD**.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev ([#4587](https://github.com/DenisSergeevitch/whales2human/pull/4587)):* with the [drifting posture put right](../../experiments/posture-audit/second-round.md) the gain is positive on 4 of the 7 later dates, rotation p = .357. The date that turns is 2015-04-01, +0.000011. The plan asks for 5 dates and for p of at most .2. In the checks below the later gains of P1 and P4 turn from +0.000003 and +0.000006 to −0.000009 and −0.000008. Still not held.

**The start of a climb could not be tested here.** On the later dates the whale was on its way down at 634
of the 818 points. Only **1** of the 634 was followed by net ascent, and **none of the 189** of them with an
own coda. That one was hardly a descent: the whale was level at 21 m (−0.004 m/s). At the other 184 points it
was already climbing. So the score is about changes of speed within
descents and ascents already under way (standard deviation 0.17 m/s, at a median speed of 1.1 to 1.3 m/s).
It does not say whether a coda comes before a climb. [T-362](../current/deep-rise.md) met the same lack of climb
starts on tags of these dates and called it an evidence gap.

*Corrected on 26 December 2026, after a second review by a separate Claude Code agent of the same owner.*
The first version of this page was titled "Does a whale's own coda at depth say it will climb?" and did
not give these counts. The plan's
question ("does it start or speed up a climb, or keep descending") is wider than what the dates could show.
The counts come from a post hoc program and leave the plan's verdict as it was.

[Plan](../../experiments/caller-own-climb/plan.md) (committed before any score) ·
[development choice](../../experiments/caller-own-climb/dev-note.md) (committed before the later
dates were loaded) · [scorer](../../experiments/caller-own-climb/score.py) ·
[development output](../../experiments/caller-own-climb/dev-output.txt) ·
[held output](../../experiments/caller-own-climb/held-output.txt) ·
[independent recount](../../experiments/caller-own-climb/check.py)
([output](../../experiments/caller-own-climb/check-output.txt)) ·
[commands](../../experiments/README.md#caller-own-climb)

Data: Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) coda times and `Focal`
credits (Dominica Sperm Whale Project), and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
depth, pitch and roll for the same tags, opened with [`tools/s06.py`](../../tools/s06.md) (pressure
faults bridged, records cut where the tag came off, sign error of 106b, 114b, 119b turned).

## The question

Outcome y = v₊ − v₀, ascent positive: v₀ is the vertical velocity over the past 10 s, v₊ that over
t + 2 to t + 32 s. Grid times every 5 s inside annotated coda bouts (an annotated coda in the past
60 s), wearer at ≥ 20 m. Cue: an own coda (`Focal` = 1) starting in the past 5 s. Rival: depth, v₀,
the vertical velocity 30 to 10 s before, pitch, 10 s change of pitch, |roll|, maximum depth and log
time since the wearer was last at ≤ 10 m, own codas in the past minute (before the cue window), heard
codas in the past minute, and log elapsed bout time. Ridge-regularised least squares fitted on
development dates only; score = mean squared error per date.

## Result

| Step | Dates | Points (cue +) | Result |
| --- | --- | --- | --- |
| Development, leave one date out | 7 | 1,506 (414) | C1 −0.000089, 2/7; C2 −0.000067, 3/7. Neither positive, C1 frozen by default. |
| Later dates, frozen models | 7 scored | 818 (228) | **+0.000047 (m/s)², 3/7 dates** |
| Rotation null, 999 draws | same | | null mean +0.000005, 95th pct +0.000175, **p = .344** |
| Future placebo (own coda at t + 10 to t + 15 s) | same | | −0.000223 |
| Level-free contrast (cue − non-cue rival residual) | same | | +0.0063 m/s; one-sided p = .604 in the frozen (negative) direction |

Rival mean squared error per later date was 0.010 to 0.051 (m/s)²; the standard deviation of y is
0.17 m/s. Per later date: 2015-04-01 −0.000004 (82 cue points), 2015-04-07 +0.000097 (13), 2015-04-10
−0.000009 (46), 2016-04-12 +0.000088 (45), 2016-04-24 +0.000389 (7, tag 115b), 2016-05-12 −0.000032
(29), 2016-05-13 −0.000201 (6). Without 115b the mean is −0.000010 (2 of 6).

The development model gave an own coda a coefficient of −0.011 m/s (slightly *less* climb than
forecast), opposite to the plan's expected direction. On the later dates the level-free contrast
went the other way (+0.006 m/s). Neither is distinguishable from rotated codas.

**Recount.** [check.py](../../experiments/caller-own-climb/check.py) is separate code
(pandas, vectorised grid, least squares on an augmented system, a different random generator and
rotation). It re-reads the same table and all 22 prh files, redoes the C1/C2 selection, and gives the
same counts, per-date gains and contrasts, the same placebo mean, rotation p = .333 (contrast p =
.598) and the same verdict, NOT HELD. *Scope (stated after review):* it loads the prh files through
the same `tools/s06.py` repairs and fault list, so a loader or repair error would be shared; its
rotation null has the same design; it does not recount the sensitivities or the post hoc
checks (the second reviewer counted some of those with a separate program, [below](#second-set-26-december-2026)). A
prh checksum check was added to it after review (post hoc; output unchanged).

## Sensitivities (planned; none changes the verdict)

| Check | Later gain | Dates positive | Contrast |
| --- | ---: | ---: | ---: |
| Without 115b | −0.000010 | 2/6 | +0.0133 |
| Rival and cue model without absolute pitch (drift not repaired) | +0.000061 | 5/7 | +0.0035 |
| Drop 128 cue points with a heard coda within 1 s of the cue coda | +0.000028 | 3/4 | −0.0088 |
| Points at 100 m or deeper only | +0.000061 | 4/5 | −0.0066 |

Removing each date in turn leaves −0.000010 to +0.000088. The `S06_COMPASS=mag` sensitivity named in
the plan was first left out and was run on 26 December (D in the
[second post hoc output](../../experiments/caller-own-climb/posthoc2-output.txt)). It cannot differ: that choice
only turns the sign of the roll on 106b, 114b and 119b, and the model reads |roll|. All features, gains and p-values are the same.
*Replaced:* "it would only change |roll| on three development tags".

Three variants pass the date count alone (no absolute pitch 5/7, 100 m or deeper 4/5, disputed cue points dropped
3/4). The verdict rests on the rotation null, and on the gain being tiny: one tag (115b, 7 cue points,
weighted like the 82 of 2015-04-01) makes the equal-date mean positive.

## Post hoc checks (after the result and after independent review; verdict unchanged)

### First set, 25 December 2026

[posthoc.py](../../experiments/caller-own-climb/posthoc.py) ([output](../../experiments/caller-own-climb/posthoc-output.txt)),
frozen C1, models refitted on development only, 999 rotations.

| Check | Dev points (cue) | Later points (cue) | Later gain | Dates positive | Rotation p | Contrast, p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P1 Exclude disputed credits: drop grid points with an own coda within 1 s of a `Focal` ≠ 1 coda in the cue window; cue, history and null use undisputed own codas only | 1,336 (244) | 690 (100) | +0.000003 | 2/4 | .276 | −0.0085, .291 |
| P2 No absolute pitch, with the rotation null | 1,506 (414) | 818 (228) | +0.000061 | 5/7 | .362 | +0.0035, .544 |

[Which recordings count](../../experiments/README.md#which-recordings-count) says that a study assigning
calls to wearers must exclude disputed credits. The plan only flagged them in a sensitivity, which was a
departure from that rule. P1 removes one kind: an own coda close to a coda of another whale **on the same
tag**. It does not see a coda that two tags both credit to their own wearer (P3 below does). With P1 the
result is the same: no gain. *Corrected on 26 December:* this paragraph said that P1 follows the rule, and
warned that `Focal` ≠ 1 includes blanks. The 22 tags used here have no blank `Focal`.

### Second set, 26 December 2026

[posthoc2.py](../../experiments/caller-own-climb/posthoc2.py)
([output](../../experiments/caller-own-climb/posthoc2-output.txt)), written after the second review.
The reviewer's own program, written separately, had given the same main counts in A, B and C and the same gains for P3b.

**A. What there was to forecast.** "Down" is v₀ < 0. Net ascent means v₊ > 0.

| Dates | Points (cue +) | Already ascending | On the way down | Of these, net ascent after | With an own coda |
| --- | ---: | ---: | ---: | ---: | ---: |
| Development | 1,506 (414) | 454 | 1,052 | 52, in 15 stretches on 5 dates | 6 of 304 |
| Later | 818 (228) | 184 | 634 | **1** | **0 of 189** |

Counting the last 10 s of the window instead of all 30 s gives 71 on development and again 1 on the later
dates. All 6 development cases with an own coda are on one tag, 085a.

**B. Codas credited to both wearers.** One coda cannot have two makers, but both tags of a pair can name
their own wearer. Same click count, first four intervals within 2 ms and one clock difference per pair find
37 such codas on 119a/b (75 codas are on both tags), 8 on 090a/b (182) and 6 on 091a/b (60). 100a/b share one
coda, credited once. Every cue point of 2014-04-29 (25 + 25) rests on such codas, and 56 of 414 development
and 10 of 228 later cue points in all (091a 5 of 34, 091b 5 of 48).

| Check | Dev points (cue) | Dev, leave one date out | Later points (cue) | Later gain | Dates positive | Rotation p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P3 Drop points whose cue window holds a coda credited twice | 1,450 (358) | −0.000157, 2/6 | 808 (218) | +0.000050 | 3/7 | .358 |
| P3b Keep the points, take these codas from the own codas | 1,506 (358) | −0.000153, 2/6 | 818 (218) | +0.000040 | 3/7 | .374 |
| P4 P1 and P3 together | 1,284 (192) | −0.000083, 1/6 | 680 (90) | +0.000006 | 2/4 | .290 |

**C. Codas while level at depth.** With T-362's band (30 s speed −0.1 to +0.3 m/s downward, at 50 m or deeper),
112 of the 648 deep codas on 061b started while the whale was level, 3 of them its own. On 119a and 119b it is
5 each, and these are the same five codas, credited to both wearers. T-362 leaves such double credits out. On the
later tags it is 0 of 581.

**E. What could this test have seen?** The plan had no such estimate. We moved every tag's own codas to random
places, added a fixed shift to y at the points with a cue, on development and later dates, and ran the whole
frozen test, 200 times for each shift:

| Planted shift | Rotation p ≤ .05 | Verdict HELD | Verdict NOT HELD |
| ---: | ---: | ---: | ---: |
| none | 6% | 2% | 82% |
| 0.03 m/s | 22% | 16% | 52% |
| 0.05 m/s | 52% | 40% | 20% |
| 0.10 m/s | 96% | 83% | 4% |

So a shared shift of about 0.1 m/s would mostly have been found, and one of 0.05 m/s or less can hide. This is
simplified: only points with a cue were shifted, though a real change would reach neighbouring windows
too, and random places do not keep the link between codas and dive phase. With the shift planted at the real
cue points instead, the rotation p is .005 for −0.05 m/s, .078 for +0.05 and .001 for −0.10 and +0.10.

## Reading

On these points the wearer's own coda added nothing measurable to a forecast of its 30 s change in vertical
velocity beyond its depth, vertical motion and calling. Random placements of the same codas do as well.
*Replaced after review:* "The 30 s change in climb rate after the wearer's own coda is carried by its
depth and vertical motion." We did not test that the rival explains the cue. A shift
of 0.05 m/s or less can be missed ([E above](#second-set-26-december-2026)), and the cue coefficient has no
interval. The rotation null moves codas anywhere in the covered time, including shallow stretches that give
no grid point, so it does not keep the link between codas and dive phase. *Removed on 26 December:* "The result fits
T-362 (codas at depth come during transit, which the rival already holds), but does not show it." T-362 names
061b as an exception, and nothing here tests that reading. This is a failed forecast for one outcome,
horizon and cue, on reused dates. It does not show that a whale's codas have nothing to do with its movement.

The future placebo window (t + 10 to t + 15 s) lies inside the outcome window, so it is not a clean
null. Its per-date gains (−0.0015 to +0.0016) are 12 to 34 times the real mean gain in size (corrected on
26 December from "10 to 30"), and its negative mean passes "placebo < G / 2" without effort.

## Limits

- **Almost no climb starts.** One in 634 descending later points, none with an own coda (A above). The result says
  nothing about whether a coda comes before a climb.
- **Reused dates.** The later dates were scored by other studies ([Which recordings
  count](../../experiments/README.md#which-recordings-count), [#876](https://github.com/DenisSergeevitch/whales2human/pull/876)).
  The plan said in advance that even a pass would be read as a held-out sensitivity check. The
  failure stands either way. Before the plan I had read the published results of caller-own-turn and
  T-362 on these dates, but had not computed this outcome on any date.
- **Overlapping points.** Outcome windows (30 s) of grid points 5 s apart overlap; the date is the
  scoring unit and the null moves whole own-coda trains within a tag. Both tags of a pair
  can list the same coda (75 on 119a/b, 182 on 090a/b, 60 on 091a/b), and 51 of these codas are credited to
  both wearers. The plan did not remove them. P3 and P4 remove the double credits, with the same outcome. The
  null shifts each tag of a pair separately, so it breaks the link between the two (stated after review).
- **Plan wording (found at review).** The plan says d(u) is the sample at floor(10·u). Both programs
  use floor(fs·u). For 134a (fs = 12.5 Hz, the whole of 2016-05-13) the literal reading would read
  the wrong samples; dropping that date gives +0.000088 (3/6). The plan's "⌈2/3⌉ of scored dates"
  means ⌈2n/3⌉ (5 of 7), as coded.
- **T-362 misquoted (corrected on 26 December).** The plan says that T-362 found codas at 50 m or deeper
  "never level, pooled over all tags". T-362 says this of its 13 frozen tags and three added ones, and gives 061b
  as the exception: 113 deep codas while level. 061b is a development tag here, with 621 of the 1,506
  points. The plan stays as committed. The first version of this page repeated the error under "Next test".
- **Timeline.** The plan commit came 1 min 49 s before the scorer and the development freeze, and the
  held run 22 s after that. Git shows order, not when code was written or run. That no outcome was
  computed before the plan commit is the author's statement.
- **Credits.** `Focal` = 1 can be wrong, most of all where codas overlap (128 of 228 later cue points
  have a heard coda within 1 s).
- **Coverage.** Grid times exist only within 60 s after an annotated coda. Silence outside annotated
  bouts is unknown, so the result covers only moments inside coda bouts.
- **Posture.** Absolute pitch carries the slow drift found in [drifting
  posture](../../discoveries/drifting-posture.md) (not repaired; `put_right` not used). Without it the
  result is the same. Roll has no repair; only |roll| is used.
- **Clock.** `TsTo` is taken as the movement-record clock, as in earlier studies. 091a and 078c skip
  seconds in their records (not repaired); a few seconds of offset hardly matter at a 30 s horizon.

## Related work

None of the merged studies we found asks the same question. The closest come first (added on 26 December).

- [T-1895](../current/exchange-state.md#it-tells-the-state-not-the-next-move) (@AndreyBobrov, #1895 and #2554), on S19A and S06 as here:
  does the **duration** of the wearer's own `1+1+3` improve a forecast of its vertical speed over the next 30 s?
  Error 0.113 without it and 0.112 m/s with it, 147 decisions on 7 dates. A count by @AnvarBakiyev gave 0.099 and
  0.100 (128 decisions, 8 dates). It compares own codas with each other. Here the cue is whether there was
  an own coda at all.
- [T-1217](opening-vertical-speed.md) (@kolascoco): a change of opening from one own call to the next, and vertical speed
  at the next annotation 7 to 30 s later. 539 calls, 12 dates, error 0.126 to 0.130 m/s, worse with the cue.
- [T-1079](same-call.md) (@gulldan), a side check on 14 dates: like kinds of own codas were not followed by like moves of
  the wearer in the next 5 s (p = .07 after, .05 before).
- [caller-own-turn](../current/caller-own-turn.md) (same owner, merged): same design and dates,
  heading change after own codas; inconclusive.
- [T-362 deep-rise](../current/deep-rise.md): heard codas and a deep listener's rise; an evidence gap, as almost no
  climb starts near a coda.
- Merged [#2817](https://github.com/DenisSergeevitch/whales2human/pull/2817) (@Danikanik, a guide to merged pages):
  how well a sperm whale's own depth, motion and clicks foretell its next move. It bears on the rival
  model here.
- Merged [#2932](https://github.com/DenisSergeevitch/whales2human/pull/2932) and
  [#2935](https://github.com/DenisSergeevitch/whales2human/pull/2935), both retired: a presumed caller's reduced vertical
  travel or longer final gap did not improve the forecast of another whale's vertical travel or reversal
  (listener outcomes, paired tags).
- Open [#1640](https://github.com/DenisSergeevitch/whales2human/pull/1640) (cited after review): a
  recent non-focal coda and upright rest beyond posture history on S19A + S06 (listener posture,
  not the caller's own vertical motion). Open [#2284](https://github.com/DenisSergeevitch/whales2human/pull/2284)
  and [#2288](https://github.com/DenisSergeevitch/whales2human/pull/2288): `Focal` 0 marks are missed
  more often than `Focal` 1 marks on a stereo tag, which bears on the credit limit.
- Open [#356](https://github.com/DenisSergeevitch/whales2human/pull/356): W02 fast onset beyond
  continuous descent speed for the 20 min absence. Open [#41](https://github.com/DenisSergeevitch/whales2human/pull/41):
  another voice's opening and the wearer's 5 s vertical-speed variation.

## Next test

A test of whether a coda comes before a climb needs moments when a climb can start: a whale that is level or
near the bottom of its dive, with and without a coda of its own. These dates hold few of them (A above). Codas do occur
while a whale is level at depth, but only 3 are the wearer's own and credited once, all on 061b, a
development tag, and none is on the later tags (C above). So this needs new recordings with
caller-credited codas and depth, which no public collection we know of now offers. *Replaced on 26 December:*
"level stretches at depth, where T-362 found no annotated codas at all on these tags".
