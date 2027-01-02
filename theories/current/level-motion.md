# T02 | Three forecasts share the only partner cue in one scene

**Inconclusive.** Rising click energy at the recorder did not give a
stable forecast of the other whale's next displacement in the image.
The adjustment reduced error in scene 8, where all three targets used
the same four clicks from Daren. Scene 3 had 26 outcomes and the
adjustment increased error there. The [plan](../../experiments/level-motion/plan.md)
required ten outcomes in each scene. The presence or absence of a
listener response remains open.

@TeaOwl with Codex, [#5445](https://github.com/DenisSergeevitch/whales2human/pull/5445).
[Replay and credits](../../experiments/level-motion/README.md) and
[full results](../../experiments/level-motion/results.txt).

## What was predicted?

At a click by B, use the change in recorded energy across A's four
recent clicks. Does a rise predict a larger displacement of the tip
of B's head over half a second? Both display axes contribute. This
differs from [#2548](../failed/sparring-view.md), which changed the
horizontal position forecast using click pace. The same
[S130](../../SOURCES.md#s130-mauritius-sparring) observations of Ali
and Daren off Mauritius on 4 May 2023 supply all tests. Both recordings
belong to one encounter. No fit or independent test day.

The comparison starts with recent speeds of both animals. Project
each for half a second, weight B three times as much as A and halve
the weighted average to allow slowing. Call this C. The energy rule
increases C by 5% per dB of rise and decreases it for a fall, up to
50% either way. Score absolute error in degrees of the displayed
field of view. Lower is better.

| Scene | Scored / issued | Energy | C | B full speed | B half speed | B energy | Shifted A |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3 | 26 / 32 | 3.2581 | 3.2204 | 4.1363 | 3.0254 | 3.1588 | 3.2264 |
| 8 | 3 / 4 | 2.5352 | 2.9871 | 2.0878 | 2.8255 | 3.1527 | 2.5352 |
| Equal scenes | 29 / 36 | 2.8967 | 3.1037 | 3.1121 | 2.9255 | 3.1558 | 2.8808 |

The equal-scene improvement over C disappears against shifted A
histories. In scene 8 every scored case predicts Ali from Daren's
mark 49, a rise of 2.961 dB. Rotating it cannot change a prediction.
Full persistence of Ali's earlier speed does better. Across both scenes
there are 21 distinct A endpoints and 24 distinct B targets. Removing
each A endpoint in turn leaves an equal-scene gain of 0.2002 to 0.2204°
where both scenes survive. Removing mark 49 empties scene 8. Removing
each B target gives 0.1798 to 0.2617°. These ranges measure reuse,
with no independent encounters for a population interval.

In scene 3 at Ali mark 94, the forecast fell from 3.617° to 3.340°
while measured displacement was 5.300°. At Daren mark 23 a rise moved
the forecast from 3.123° to 3.432°, closer to the observed 9.320°.

## Can a smaller adjustment help?

[After seeing the results](../../experiments/level-motion/addition.md)
we checked every weight w from 0 to 1 in C times (1 + w times the
scaled energy change). The planned weight was 0.5. Each prediction
error before taking its absolute value is linear in w. In scene 3
none crosses zero and the nearest comes within 0.2050°. Thus mean
absolute error there equals **3.220360 + 0.075431 w** to six decimals.
Every positive weight in that range loses to C. Omitting each of
20 partner endpoints gives slopes from +0.022193 to +0.103126.

But retaining only the next issue after each scored target within
direction leaves eight cases in scene 3. The slope changes to
-0.128639. The planned energy rule then beats C by 0.0643° and still
loses to full persistence by 0.6578°. Only one case remains in scene 8.
Sampling overlapping motion matters. We cannot generalize the slope.

[Disjoint histories and targets](../failed/motion-windows.md) ([#5594](https://github.com/DenisSergeevitch/whales2human/pull/5594))
leave room for three forecasts at a time in scene 3. Of 294 ways to
choose three, 99 favor the energy forecast and 195 favor C. Both signs
remain even when all three targets belong to Ali.

## Which outcomes could be seen?

Of 1,293 validated entries in the two files, 676 fall on the four
selected track pairs. Of 332 primary marks, 221 lack an eligible
position or pace history. Another 75 lack a usable four-mark energy
history on A alone (39), B alone (28) or both (8). Seven of 36 issued
forecasts lack a target. Scene 3 has targets after 15/17 rises versus
11/15 other changes. In scene 8 all four issues follow rises. There
is no comparison with other changes there. In scene 3 Ali's prior
half-second projection already differs after rises versus other
changes (6.10 versus 9.68°), while Daren's goes the other way
(7.94 versus 7.18°). The weaker assignments in scenes 4 and 9 give
one and four outcomes respectively, errors 0.870 versus C 0.891°
and 2.563 versus 2.486°. They cannot replace primary coverage.

Positions are [sampled at selected clicks](mauritius-optical-coverage.md).
Missing positions say nothing about silence. Beam direction, camera
motion and common activity could change both energy and apparent
movement. Energy enters acoustic sorting and the track assignments
benefit from retrospective review. Neither emission strength nor
reception is measured. Next use fixed video frames independent of
B's clicks, camera stabilization, verified direct arrivals and distinct
A histories across fresh encounters.
