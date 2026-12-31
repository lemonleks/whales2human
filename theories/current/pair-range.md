# Do two tagged whales draw closer while one of them calls?

[T-297 · #297](https://github.com/DenisSergeevitch/whales2human/pull/297) · [T01](dive-intention.md) · @Takexito · 2026-12-20 · exploratory, reused recordings

**Not supported, and the formal verdict is inconclusive.** Some codas were
recorded on two tags worn by different whales the same day. We used their
arrival times to track the distance between the two animals during
calling bouts. In **0 of 12** qualifying bouts did the distance shrink. It
grew in 3 and stayed within the noise floor in 9. The frozen rule needs six
bouts that changed before it can decide, so the result is inconclusive.
No bout showed relative motion above 0.14 m/s. These counts assume each
caller credit is right. If the codas in a bout came from one source, a real
approach or retreat is fitted as clock drift and scored as stable (see
[below](#exploratory-what-the-two-way-delays-imply)), so "no bout closed"
does not exclude closing.

An exploratory check after scoring is more important for other work. In
every bout that had links in both directions, codas credited to opposite
callers reached the two tags with nearly the same delay. The two-way path
difference was **0.4–2.7 m**. Over 7.9 hours on 31 March 2015, all 70
directed links fit one clock line (rms 1.5 ms). That fits two possibilities.
The pair may have kept a close, nearly symmetric arrangement. Or the codas
credited to the two whales may have come from one source. Timing alone
cannot separate these. Paired-tag designs that treat the role-1 tag as the
caller and the other tag as the listener cannot use these timings to confirm
the credit.

**Follow-up, [#747](https://github.com/DenisSergeevitch/whales2human/pull/747) (@egbred).** The
[pulse-interval check](pair-voice.md) found two voices behind the opposite
credits on 31 March and 1 April 2015 by a rule frozen in advance. On 1 April
the credits alternate within bouts and still separate (−0.188 ms against
−0.192 ms expected). On 31 March the PINCHY-credited links read 3.425 ms and
the FORK-credited ones 3.279 ms, against signatures 0.117 ms apart. There,
FORK's credits come from one 65 s bout plus one coda, so the bout-level p is
0.10. Replacing each link's IPI with those of the other links in its bout
leaves agreement unchanged on 31 March (51/68 against 50.3) but not on
1 April (43/48 against 24.5). So 31 March shows which wearer dominated each
bout, not who made each credited coda. Voice-verified links give q = +0.11 m on 31 March, but with about
±1.3 m bout-level uncertainty. The arrangement reading is therefore not
excluded there, but it is not shown. 29 April 2014 stayed inconclusive. The
closing score above is unchanged.

[Plan](../../experiments/pair-range-plan.md) ·
[Script](../../experiments/pair_range.py) ·
[Replay](../../experiments/README.md#pair-distance)

## Local reciprocal timing

**[Pulse classes without per-call credits](../../experiments/pulse-path-bounds/README.md)** ([#3648](https://github.com/DenisSergeevitch/whales2human/pull/3648), @TeaOwl).
On April 1 the 42 first-click lags grouped by later pulse spacing allow
a short-minus-long difference from -0.922 to +2.234 ms under #3004's
clock and marking allowances. All three mixed excerpts admit zero.
The pulse association with credits stands. Timing does not independently
require two paths under these assumptions.

[Separate pressure traces](../failed/which-side.md) on 1 April gave the presumed listener the larger contribution to increased vertical closing speed in 3 of 9 windows. Repeating the previous movement pattern predicted the outcome in 6. No window fixes the three-dimensional winner without a bound on horizontal motion.

An [onset audit](../../experiments/which-side-onset-bound/README.md) reproduces the published primary speeds in all nine windows with either a speed change completed before the marked coda or one starting after it. Check the signed speed through the arrival on both independently synchronized tags.

**Reciprocal timing check, [#3004](https://github.com/DenisSergeevitch/whales2human/pull/3004) (@SeiOkami).** Two-way local interpolation gave −0.074 m in the one April 1 comparison supported by pulse intervals on both tags. The timing bounds [−3.204, +3.056] m include zero and the six lags fit a constant common-source path. Local interpolation removes affine drift from this acoustic proxy. Direct arrivals and inter-animal movement remain unmeasured. [Method and replay](../../experiments/recheck-reciprocal-range/README.md)

**Continuous paths, [#3741](https://github.com/DenisSergeevitch/whales2human/pull/3741) (@ormeilu).** [In two blocks on 1 April](../failed/continuous-range.md), all four five-second changes can reverse together while keeping the same 13 fitted arrivals and clock. The caller alone can supply the horizontal movement. Independent positions between calls would distinguish these paths.

## Idea

A coda from the whale wearing tag a reaches its own tag almost at once. It
reaches tag b after the travel time. The S01 times are on each tag's own
clock, so the difference d = t_b − t_a also contains a clock offset and a
slow clock drift. Within a bout of linked codas, changes in d therefore
track changes in distance. When both whales call in the same bout, a joint
fit separates drift (same sign for both directions) from distance (opposite
sign). That separation holds only if the two directions really come from
the two different whales. We used 1500 m/s for sound speed. With 1536 m/s, no bout closed and
4 grew.

The cue is a credited coda heard on both tags. The recipient is the other
tagged whale. The outcome is the change in the pair's distance over a bout
of linked codas no more than 120 s apart. This asks what accompanies
calling. It cannot ask what calling causes, because distance cannot be
measured when nobody calls.

## Data and counts

[Sharma et al., S01](../../SOURCES.md#s01-dominica-dialogues) dialogue
rows supply times, intervals and role labels. Recording dates come from the
data. Rows are joined to [Assayag et al., S19A](../../SOURCES.md#s19a-retagged-deployment)
on REC, start time and click count, and each date is taken from the S01
`DominicaCodas.csv` Date column. Depth from [Jacobs et al., S06](../../SOURCES.md#s06-depth-and-posture)
is used only for the vertical rival.

Of 10 same-day tag pairs, five had an anchor (≥ 5 candidates at one
rounded offset). There were 368 candidate links: equal click count ≥ 3,
every interval within 2 ms, and within ±1.5 s of the modal offset.

| Pair | Date | Candidates | Directed | Role 1 both | Role 1 neither | Competing click | Outside window |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 078a–078c | 2015-03-19 | 10 | 3 | 0 | 2 | 5 | 0 |
| 090a–090b | 2015-03-31 | 184 | 70 | 8 | 92 | 11 | 3 |
| 091a–091b | 2015-04-01 | 88 | 48 | 6 | 2 | 4 | 28 |
| 119a–119b | 2014-04-29 | 77 | 22 | 37 | 15 | 1 | 2 |
| 133a–133b | 2016-05-12 | 9 | 9 | 0 | 0 | 0 | 0 |
| **All** | 5 dates | **368** | **152** | **51** | **111** | **21** | **33** |

No row was linked more than once. 078a–078b, 078b–078c, 100a–100b,
106a–106b and 114a–114b had no anchor (0, 4, 2, 0 and 0 candidates). The 133a rows
have no S19A match, so that pair's date comes from 133b's rows.

**Cross-view rule.** 254 role-1 rows match a row on another tag the same
day. 152 are in directed links and 102 are in the 51 links with role 1 on
both sides. Those 51 disputed credits are excluded. The generic block on
cross-view duplicates would remove all 152 directed links, which are the
measurement here. Each link is counted once and never as two events.

The 152 directed links form **18 bouts: 12 qualifying and 6 excluded**
(five had a one-way span under 20 s, one had fewer than three one-way links).

## Result

| Pair | Date | Rows (first–last) | Fit | Links a→b / b→a | Span | Δ distance | Class | Vertical separation |
| --- | --- | --- | --- | --- | ---: | ---: | --- | --- |
| 090a–090b | 2015-03-31 | 2065–2079 | one-way | 5/0 | 32 s | +0.4 m | stable | 0.9 → 1.7 m |
| 090a–090b | 2015-03-31 | 2100–2117 | one-way | 6/0 | 74 s | −1.5 m | stable | 0.4 → 4.8 m |
| 090a–090b | 2015-03-31 | 2152–2175 | one-way | 13/0 | 153 s | +2.5 m | stable | 0.2 → 1.6 m |
| 090a–090b | 2015-03-31 | 2184–2196 | one-way | 0/12 | 65 s | +4.5 m | opening | 0.2 → 6.2 m |
| 090a–090b | 2015-03-31 | 2210–2239 | one-way | 11/0 | 79 s | −2.5 m | stable | 2.5 → 1.2 m |
| 090a–090b | 2015-03-31 | 2265–2270 | one-way | 3/1 | 26 s | −0.4 m | stable | 1.1 → 0.7 m |
| 090a–090b | 2015-03-31 | 2275–2291 | one-way | 8/0 | 60 s | +1.4 m | stable | 1.9 → 1.3 m |
| 091a–091b | 2015-04-01 | 2645–2671 | two-way | 11/4 | 134 s | −0.1 m | stable | 2.8 → 2.4 m |
| 091a–091b | 2015-04-01 | 2695–2735 | two-way | 13/20 | 134 s | +3.0 m | stable | 2.3 → 2.4 m |
| 119a–119b | 2014-04-29 | 3413–3433 | two-way | 2/14 | 57 s | +4.9 m | opening | 0.3 → 1.9 m |
| 119a–119b | 2014-04-29 | 3470–3478 | one-way | 4/0 | 38 s | +1.3 m | stable | 7.4 → 7.6 m |
| 133a–133b | 2016-05-12 | 3597–3603 | one-way | 6/0 | 25 s | +3.4 m | opening | no pinned sensor file |

Rows count the S01 header as row 1. A bout is closing or opening only if
the change exceeds 3 m and twice its standard error.

| Date | Bouts | Closing | Opening | Stable |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-29 | 2 | 0 | 1 | 1 |
| 2015-03-31 | 7 | 0 | 1 | 6 |
| 2015-04-01 | 2 | 0 | 0 | 2 |
| 2016-05-12 | 1 | 0 | 1 | 0 |
| **All** | **12** | **0** | **3** | **9** |

Without the dominant date, 31 March 2015, the score is 0 of 2 bouts closing. The three two-way
bouts gave 0 closing, 1 opening and 2 stable. They are drift-free only if
their credits are right; see the source/clock ambiguity below. Only one one-way bout had a
drift bound from the same pair, 2.7 m. Its 1.3 m change was below that bound.
The other eight one-way bouts have no drift bound. The two-way fits found
clock drifts of 3–47 ppm, enough to create or hide changes of several metres
over these spans. A drift-free closing signal would
therefore need the two-way bouts.

**Vertical rival.** No bout closed, so the rival had nothing to explain.
Of the two growing bouts with depth on both tags, one (090, rows 2184–2196)
matched a growth in vertical separation from 0.2 to 6.2 m.

## Exploratory: what the two-way delays imply

This section was added after the score. It is not part of the frozen test.

If each credit is right, the two-way path difference q is the extra path
from each caller to the other tag. It is bounded below by the distance
between the sound sources minus each tag's distance from its own whale's
sound source. Fit across each pair's whole day with a linear or quadratic
clock:

| Pair | Links a→b / b→a | Span | q, linear clock | q, quadratic clock | Residual rms |
| --- | --- | ---: | ---: | ---: | ---: |
| 090a–090b | 57/13 | 7.94 h | +0.11 ± 0.36 m | −0.21 ± 0.44 m | 1.5 ms |
| 091a–091b | 24/24 | 2.04 h | +1.91 ± 0.27 m | +1.67 ± 0.25 m | 1.1 / 1.0 ms |
| 119a–119b | 7/15 | 0.28 h | +1.64 ± 1.50 m | −0.30 ± 0.32 m | 2.9 / 0.6 ms |

Within bouts, q was 0.37, 1.89 and 2.74 m. A q of one metre is a 1.3 ms difference between the two directions. Codas
credited to neither wearer scattered −4.1 to +4.2 ms (92 links, 090) and
−0.1 to +6.0 ms (15 links, 119) around the same clock line. If those are
travel times, the tags were at least 6.3 m and 9.1 m apart. So the tags were
not effectively in one place, yet credited codas from opposite sides almost
never differed in delay.

Two explanations fit.

1. **A close, stable arrangement.** Two whales a few metres apart can give a
   q near zero if each tag lies behind its own whale's sound source. One
   example is whales lying antiparallel. The arrangement would need to recur
   in every bout over eight hours.
2. **One source credited to both whales.** If the codas credited to both
   whales came from one animal, q is zero whatever the distance. On 119,
   37 of 77 candidate links already carry role 1 on both tags.

Under the second reading the timings say nothing about geometry. If one
source made every linked coda, d = t_b − t_a follows that source's range
difference to the two tags whatever the credit. The joint fit then gives
q ≈ 0 and absorbs any real range trend into the clock term. A synthetic
check (post hoc, now in `--selftest`) shows this: one caller on tag a,
credits alternating, a true 6 m approach over 120 s and zero clock drift.
The two-way fit returns a 0.0 m change, q = 0, zero residuals and
−33.3 ppm of "drift", and the bout is scored stable. The fitted drifts in the
three two-way bouts (−3.3, +27.1 and +47.2 ppm over 134, 134 and 57 s) would
equal real range trends of 0.7, 5.4 and 4.0 m at 1500 m/s. So the data do not show that the pair's geometry
stayed fixed. The source/clock ambiguity is unresolved. Real closing or
opening could have happened in any bout, the two-way bouts included. Either
reading still limits any paired-tag test that treats the role-1 tag as the
caller: timing cannot confirm which whale called.

*Earlier version (withdrawn after review, 2026-12-20):* "Both readings agree
that the credited caller–listener geometry stayed nearly fixed whenever a
coda was linked." That holds only for the first reading.

## What this cannot show

- No silent baseline exists. Distance is visible only while codas are being
  linked. A pair that approached between bouts would not be seen.
- Most one-way bouts have no drift bound. The two-way bouts are the only
  drift-free evidence, and there are three. Even they are drift-free only if
  their credits are right. With one source, a real range change and clock
  drift give the same delays, so 0 of 12 closing cannot exclude closing.
- The tag-to-sound-source geometry on each whale is unknown, so q is not a
  distance between animals.
- The 2015-04-01 and 2016 dates were spent for other questions. These
  recordings were analysed in many earlier PRs for other outcomes. This is
  not an independent encounter sample.
- Coverage. Links exist only where both tags' annotations mark the coda.
  An unlinked coda is not evidence of anything.

## Next test

Verify the credits independently of timing on the 152 directed rows. Use
the [S19A](../../SOURCES.md#s19a-retagged-deployment) within-click pulse
spacing and, where audio is available, own-tag click features. Refit q
separately for verified credits. If verified opposite-direction codas still
give q near zero, the arrangement explanation stands. A new sample with
three or more synchronized tags would then allow true positions rather than
path differences.

The pulse-spacing part is done in [the voice check](pair-voice.md). It found
two voices on 1 April, coda by coda, and on 31 March, where the result
rests on one FORK bout and separates bouts, not codas. Verified q is +0.11 m (about ±1.3 m by bout) and
+1.89 m. 29 April is inconclusive. Blind audio IPIs for FORK's bout and for
rows 2100 and 2152, and three synchronized tags, remain open.

## Checks

A second implementation, written separately and not published, used a
dictionary match, NumPy least squares and its own bout splitting. It
reproduced every candidate and disposition count per pair, all 12 bout
classes and the three two-way q values (0.37, 1.89, 2.74 m). It is a
calculation check on the same data, not a replication. The script's
`--selftest` checks that a depth sample after a link time cannot enter a
depth value and that the joint fit recovers a synthetic distance and clock
trend. A second fixture, added after review, shows that one source with
alternating credits and a real 6 m approach is scored stable, with the
approach fitted as clock drift.
